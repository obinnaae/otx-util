"""Cloud signer contract and optional real CLI tests with synthetic provider responses."""
import base64
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock

import boto3
from botocore.stub import Stubber
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from google.cloud import kms_v1
from google_crc32c import value as crc32c

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("cloud_signer", ROOT / "tools/cloud-signer.py")
signer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(signer)
AWS = "arn:aws:kms:us-east-1:111122223333:key/12345678-1234-1234-1234-123456789abc"
GCP = "projects/example/locations/us-east1/keyRings/org/cryptoKeys/publisher/cryptoKeyVersions/3"


def aws_metadata(private):
    public = private.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    return dict(KeyId=AWS, KeySpec="ECC_NIST_EDWARDS25519", KeyUsage="SIGN_VERIFY",
                SigningAlgorithms=[signer.AWS_ALGORITHM], PublicKey=public)


def google_metadata(private):
    pem = private.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
    return kms_v1.PublicKey(name=GCP, pem=pem.decode(), pem_crc32c=crc32c(pem), algorithm="EC_SIGN_ED25519")


def google_signed(private, data):
    signature = private.sign(data)
    return kms_v1.AsymmetricSignResponse(name=GCP, signature=signature, verified_data_crc32c=True,
                                         signature_crc32c=crc32c(signature))


class CloudSignerTests(unittest.TestCase):
    def setUp(self):
        self.key = Ed25519PrivateKey.generate()
        self.data = b"eyJ0eXAiOiJvYy1vZmZlcmluZytqd3QifQ.eyJpZCI6ImV4YW1wbGUifQ"

    def test_aws_sdk_contract_and_data_limit(self):
        client = boto3.client("kms", region_name="us-east-1", aws_access_key_id="fixture",
                              aws_secret_access_key="fixture")
        message = b"A" * 4096
        with Stubber(client) as stub:
            stub.add_response("get_public_key", aws_metadata(self.key), {"KeyId": AWS})
            stub.add_response("sign", dict(KeyId=AWS, SigningAlgorithm=signer.AWS_ALGORITHM, Signature=self.key.sign(message)),
                              dict(KeyId=AWS, Message=message, MessageType="RAW", SigningAlgorithm=signer.AWS_ALGORITHM))
            output = signer.aws(AWS, message, client)
            self.assertEqual(output["signature"], signer.encode(self.key.sign(message)))
            stub.assert_no_pending_responses()
            with self.assertRaisesRegex(signer.SignerError, "4096"):
                signer.aws(AWS, message + b"x", client)

    def test_rejects_unpinned_references(self):
        for provider, key in [(signer.aws, "alias/org"), (signer.aws, AWS.replace(":key/", ":alias/")),
                              (signer.google, GCP.replace("/3", "/latest"))]:
            with self.subTest(key=key), self.assertRaises(signer.SignerError):
                provider(key, self.data, Mock())


    def test_google_sdk_contract_binds_version_and_integrity(self):
        client = Mock()
        client.get_public_key.return_value = google_metadata(self.key)
        client.asymmetric_sign.return_value = google_signed(self.key, self.data)
        reply = signer.google(GCP, self.data, client)
        self.assertEqual(reply["version"], 3)
        self.assertEqual(reply["signature"], signer.encode(self.key.sign(self.data)))
        client.get_public_key.assert_called_once_with(request={"name": GCP}, retry=None, timeout=5)
        client.asymmetric_sign.assert_called_once_with(
            request={"name": GCP, "data": self.data, "data_crc32c": crc32c(self.data)}, retry=None, timeout=5)
        for field, invalid in [("name", "another-version"), ("verified_data_crc32c", False), ("signature_crc32c", 1)]:
            broken = google_signed(self.key, self.data)
            setattr(broken, field, invalid)
            client.asymmetric_sign.return_value = broken
            with self.subTest(field=field), self.assertRaises(signer.SignerError):
                signer.google(GCP, self.data, client)
        client.get_public_key.return_value.pem_crc32c = 1
        with self.assertRaises(signer.SignerError):
            signer.google(GCP, None, client)

    def test_rejects_unrelated_signature_or_algorithm(self):
        client = Mock()
        client.get_public_key.return_value = aws_metadata(self.key)
        client.sign.return_value = dict(KeyId=AWS, SigningAlgorithm=signer.AWS_ALGORITHM,
                                        Signature=Ed25519PrivateKey.generate().sign(self.data))
        with self.assertRaisesRegex(signer.SignerError, "did not verify"):
            signer.aws(AWS, self.data, client)
        client.get_public_key.return_value["SigningAlgorithms"] = ["ED25519_PH_SHA_512"]
        with self.assertRaisesRegex(signer.SignerError, "raw Ed25519"):
            signer.aws(AWS, self.data, client)
        client.get_public_key.return_value = aws_metadata(self.key)
        client.get_public_key.return_value["KeyId"] = "different"
        with self.assertRaises(signer.SignerError):
            signer.aws(AWS, self.data, client)

    def test_rejects_oversized_or_noncanonical_requests(self):
        for data in [b'{"v":true,"operation":"public"}',
                     b'{"v":1,"operation":"public","key":"surprise"}',
                     b'{"v":1,"operation":"sign","input":"AB"}',
                     b'{"v":1,"operation":"sign","input":"AA=="}', b"a" * 65537]:
            with self.subTest(data=data[:60]), self.assertRaises(signer.SignerError):
                signer.signing_input(io.BytesIO(data))
        for operation in ["public", "create"]:
            self.assertIsNone(signer.signing_input(io.BytesIO(json.dumps({"v": 1, "operation": operation}).encode())))

    @unittest.skipUnless(shutil.which("oc"), "Install the verified OpenCheque CLI for the end-to-end check.")
    def test_cli_exports_org_jwk_and_signs_offering(self):
        for provider, key in [("aws-kms", AWS), ("google-cloud-kms", GCP)]:
            with self.subTest(provider=provider), tempfile.TemporaryDirectory() as directory:
                temp = Path(directory)
                # The CLI launches a separate signer process. Isolate the SDK fixture in this test directory.
                (temp / "key").write_bytes(self.key.private_bytes_raw())
                (temp / "sitecustomize.py").write_text(
                    "import sys\nsys.path.insert(0, " + repr(str(Path(__file__).parent.resolve())) +
                    ")\nfrom test_cloud_signer import install_fixture\ninstall_fixture()\n")
                config = temp / "provider.json"
                config.write_text(json.dumps({"provider": provider, "key": key}))
                cfg = temp / "signer.json"
                subprocess.run([sys.executable, str(ROOT / "tools/configure-signer.py"), "cloud",
                                str(config), str(cfg), "--python", sys.executable], check=True)
                env = {**os.environ, "PYTHONPATH": str(temp), "CLOUD_SIGNER_TEST_KEY": str(temp / "key")}
                subprocess.run(["oc", "admin", "init-org-key", str(cfg), "publisher.example.invalid", str(temp / "public")],
                               env=env, check=True, capture_output=True)
                jwk = json.loads((temp / "public/opencheque-keys.json").read_text())["keys"][0]
                self.assertEqual(jwk["x"], signer.encode(self.key.public_key().public_bytes_raw()))
                payload = temp / "offering.json"
                example = json.loads((ROOT / "examples/publisher/occupancy/draft.json").read_text())["offering"]
                payload.write_text(json.dumps(example))
                output = temp / "offering.jws"
                subprocess.run(["oc", "admin", "sign", str(cfg), "oc-offering+jwt", str(payload), str(output)],
                               env=env, check=True, capture_output=True)
                header, body, signature = output.read_text().strip().split(".")
                self.key.public_key().verify(base64.urlsafe_b64decode(signature + "=="), (header+"."+body).encode())
                self.assertEqual(json.loads(base64.urlsafe_b64decode(body+"==")), example)


def install_fixture():
    key = Ed25519PrivateKey.from_private_bytes(Path(os.environ["CLOUD_SIGNER_TEST_KEY"]).read_bytes())
    def aws_sign(**request):
        assert (request["KeyId"], request["MessageType"], request["SigningAlgorithm"]) == (AWS, "RAW", signer.AWS_ALGORITHM)
        return {"KeyId": AWS, "SigningAlgorithm": signer.AWS_ALGORITHM, "Signature": key.sign(request["Message"])}
    def google_sign(request, **kwargs):
        # Convert via the SDK so unexpected or invalid API fields fail the test.
        message = kms_v1.AsymmetricSignRequest(**request)
        assert message.name == GCP and message.data_crc32c == crc32c(message.data)
        return google_signed(key, message.data)
    aws_client = Mock()
    aws_client.get_public_key.return_value = aws_metadata(key)
    aws_client.sign.side_effect = aws_sign
    google_client = Mock()
    google_client.get_public_key.return_value = google_metadata(key)
    google_client.asymmetric_sign.side_effect = google_sign
    boto3.client = Mock(return_value=aws_client)
    kms_v1.KeyManagementServiceClient = Mock(return_value=google_client)


if __name__ == "__main__":
    unittest.main()
