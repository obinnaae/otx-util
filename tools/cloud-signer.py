#!/usr/bin/env python3
"""Connect the OpenCheque organisation signer protocol to an existing cloud KMS key."""
import base64
import json
import re
import sys
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

AWS_KEY = re.compile(
    r"arn:(?:aws|aws-us-gov|aws-cn):kms:(?P<region>[a-z0-9-]+):[0-9]{12}:key/"
    r"(?:[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}|mrk-[a-f0-9]{32})"
)
GOOGLE_KEY = re.compile(
    r"projects/[A-Za-z0-9.:-]+/locations/[A-Za-z0-9-]+/keyRings/[A-Za-z0-9_-]+/"
    r"cryptoKeys/[A-Za-z0-9_-]+/cryptoKeyVersions/(?P<version>[1-9][0-9]{0,18})"
)
AWS_ALGORITHM = "ED25519_SHA_512"
MAX_REQUEST = 65536
MAX_SIGNING_INPUT = 32768


class SignerError(Exception):
    """An operator-facing message that can be shown without exposing signing material."""


def encode(data):
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


def signing_input(stream):
    raw = stream.read(MAX_REQUEST + 1)
    if len(raw) > MAX_REQUEST:
        raise SignerError("The signer request exceeds its size limit.")
    request = json.loads(raw)
    if not isinstance(request, dict) or type(request.get("v")) is not int or request["v"] != 1:
        raise SignerError("Use OpenCheque signer protocol version 1.")
    operation = request.get("operation")
    if operation in ("create", "public") and set(request) == {"operation", "v"}:
        return None
    if operation != "sign" or set(request) != {"operation", "v", "input"}:
        raise SignerError("Unknown signer operation or request fields.")
    value = request["input"]
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise SignerError("The signing input must be unpadded base64url.")
    data = base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))
    if len(data) > MAX_SIGNING_INPUT or encode(data) != value:
        raise SignerError("The signing input exceeds its limit or has invalid encoding.")
    return data


def result(public, version, data, signature=None):
    if not isinstance(public, Ed25519PublicKey):
        raise SignerError("The selected key must be an Ed25519 signing key.")
    reply = {"v": 1, "version": version, "public_key": encode(public.public_bytes_raw())}
    if data is not None:
        try:
            public.verify(signature, data)
        except InvalidSignature:
            raise SignerError("The signature did not verify against the selected public key.") from None
        reply["signature"] = encode(signature)
    return reply


def aws(key, data, client=None):
    match = AWS_KEY.fullmatch(key)
    if not match:
        raise SignerError("Choose a full immutable AWS KMS key ARN.")
    if data is not None and len(data) > 4096:
        raise SignerError("AWS KMS accepts at most 4096 bytes per raw Ed25519 signature. Choose another signer for this document.")
    if client is None:
        import boto3
        from botocore.config import Config
        client = boto3.client("kms", region_name=match["region"], config=Config(
            connect_timeout=3, read_timeout=5, retries={"total_max_attempts": 1},
            ignore_configured_endpoint_urls=True,
        ))
    metadata = client.get_public_key(KeyId=key)
    if (metadata.get("KeyId") != key or metadata.get("KeyUsage") != "SIGN_VERIFY"
            or metadata.get("KeySpec") != "ECC_NIST_EDWARDS25519"
            or AWS_ALGORITHM not in metadata.get("SigningAlgorithms", [])):
        raise SignerError("Select an AWS KMS Ed25519 key with SIGN_VERIFY usage and raw Ed25519 support.")
    public = serialization.load_der_public_key(metadata["PublicKey"])
    signature = None
    if data is not None:
        signed = client.sign(KeyId=key, Message=data, MessageType="RAW", SigningAlgorithm=AWS_ALGORITHM)
        if signed.get("KeyId") != key or signed.get("SigningAlgorithm") != AWS_ALGORITHM:
            raise SignerError("AWS returned a different key or signing algorithm.")
        signature = signed["Signature"]
    return result(public, 1, data, signature)


def google(key, data, client=None):
    from google.cloud import kms_v1
    from google_crc32c import value as crc32c
    match = GOOGLE_KEY.fullmatch(key)
    if not match:
        raise SignerError("Choose a Google Cloud KMS signing key version by its full resource name.")
    if client is None:
        client = kms_v1.KeyManagementServiceClient()
    metadata = client.get_public_key(request={"name": key}, retry=None, timeout=5)
    pem = metadata.pem.encode("ascii")
    if (metadata.name != key or metadata.algorithm != kms_v1.CryptoKeyVersion.CryptoKeyVersionAlgorithm.EC_SIGN_ED25519
            or crc32c(pem) != metadata.pem_crc32c):
        raise SignerError("Google returned a different key version, algorithm or public-key checksum.")
    public = serialization.load_pem_public_key(pem)
    signature = None
    if data is not None:
        signed = client.asymmetric_sign(request={"name": key, "data": data, "data_crc32c": crc32c(data)},
                                        retry=None, timeout=5)
        if (signed.name != key or not signed.verified_data_crc32c
                or crc32c(signed.signature) != signed.signature_crc32c):
            raise SignerError("Google did not confirm the requested key version or signing checksums.")
        signature = signed.signature
    return result(public, int(match["version"]), data, signature)


def main():
    if len(sys.argv) != 2:
        raise SignerError("Pass the path to the cloud signer configuration.")
    config = json.loads(Path(sys.argv[1]).read_text())
    if not isinstance(config, dict) or set(config) != {"provider", "key"} or not isinstance(config["key"], str):
        raise SignerError("Set provider and key in the signer configuration.")
    providers = {"aws-kms": aws, "google-cloud-kms": google}
    if not isinstance(config["provider"], str) or config["provider"] not in providers:
        raise SignerError("Select aws-kms or google-cloud-kms.")
    data = signing_input(sys.stdin.buffer)
    print(json.dumps(providers[config["provider"]](config["key"], data)))


if __name__ == "__main__":
    try:
        main()
    except SignerError as error:
        sys.exit(str(error))
    except Exception:
        sys.exit("Cloud signing failed. Check the adapter dependencies, workload identity, key permissions and provider availability.")
