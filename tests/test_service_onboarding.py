"""Exercise the service handoff before the launcher mounts a private workload identity."""

import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "service_onboard", Path(__file__).resolve().parents[1] / "tools/service-onboard.py"
)
service = importlib.util.module_from_spec(spec)
spec.loader.exec_module(service)


class ServiceHandoff(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.bundle = Path(self.scratch.name) / "bundle"
        self.workspace = Path(self.scratch.name) / "workspace.json"
        for folder in ["config", "tls", "oauth", "signer"]:
            (self.bundle / folder).mkdir(parents=True)
        self.doc = dict(
            format="opencheque-workspace-v1",
            role="consumer",
            organisation_id="Practice",
            environment="sandbox",
            release_signing_key_sha256="a" * 64,
        )
        self.config = dict(
            role="subscriber-gateway",
            consumer_id="Practice",
            environment="sandbox",
            deployment="kubernetes",
            network={"bind": "0.0.0.0:8443"},
            release_manifest_digest="sha256:" + "b" * 64,
        )

    def check(self):
        self.workspace.write_text(json.dumps(self.doc))
        (self.bundle / "config/config.json").write_text(json.dumps(self.config))
        result = io.StringIO()
        with redirect_stdout(result):
            service.validate(
                "subscriber-gateway",
                "sandbox",
                "sha256:" + "b" * 64,
                "a" * 64,
                self.bundle,
                self.workspace,
            )
        return set(result.getvalue().splitlines())

    def test_only_scoped_mounts(self):
        self.assertEqual(self.check(), {"config", "tls", "oauth"})

    def test_mismatched_identity_is_rejected(self):
        for field, wrong in [
            ("environment", "production"),
            ("role", "publisher"),
            ("organisation_id", "Another"),
            ("release_signing_key_sha256", "c" * 64),
        ]:
            with self.subTest(field=field):
                original = self.doc[field]
                self.doc[field] = wrong
                with self.assertRaises(ValueError):
                    self.check()
                self.doc[field] = original

    def test_nested_reference_cannot_reach_signer_directory(self):
        self.config["vault"] = "/run/config/connection.json"
        (self.bundle / "config/connection.json").write_text(
            json.dumps({"bearer_file": "/run/signer/key"})
        )
        with self.assertRaises(ValueError):
            self.check()

    def test_symlink_inside_mount_is_rejected(self):
        (self.bundle / "oauth/secret").symlink_to(self.workspace)
        with self.assertRaises(ValueError):
            self.check()


if __name__ == "__main__":
    unittest.main()
