"""Run in the onboarding tools image with empty /workspace and /private and verified oc on PATH."""

import hashlib
import json
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

import cbor2
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

sys.path.insert(0, "/kit/onboard")
import publisher as app


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def handle_action(self, reply):
        if (
            self.path != "/v1/publisher-actions/current"
            or self.headers.get("Authorization")
            != "Bearer " + self.server.ticket["token"]
        ):
            self.send_error(403)
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(reply).encode())

    def do_GET(self):
        reply = {
            **self.server.ticket,
            "signing_type": "oc-offering+jwt",
            "offering": self.server.offering,
        }
        reply.pop("token")
        if self.server.result:
            reply.update(state="SUBMITTED", result=self.server.result)
        else:
            reply["state"] = "READY"
        self.handle_action(reply)

    def do_POST(self):
        compact = json.loads(self.rfile.read(int(self.headers["Content-Length"])))[
            "manifest"
        ]
        h, p, s = compact.split(".")
        key = json.loads(Path("/workspace/public/opencheque-keys.json").read_bytes())[
            "keys"
        ][0]
        Ed25519PublicKey.from_public_bytes(app.decode(key["x"])).verify(
            app.decode(s), (h + "." + p).encode()
        )
        assert json.loads(app.decode(p)) == self.server.offering
        result = dict(
            id=self.server.ticket["offering_id"],
            digest=self.server.ticket["offering_digest"],
            state="PENDING_CANARIES",
        )
        self.server.posts += 1
        self.server.result = result
        self.handle_action(result)


class Workflow(unittest.TestCase):
    def test_real_key_and_https_action(self):
        self.assertFalse(app.PROFILE.exists(), "use a fresh, disposable test workspace")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            crt, key = folder / "ca.pem", folder / "ca.key"
            subprocess.run(
                [
                    "openssl",
                    "req",
                    "-x509",
                    "-newkey",
                    "rsa:2048",
                    "-nodes",
                    "-days",
                    "1",
                    "-subj",
                    "/CN=localhost",
                    "-addext",
                    "subjectAltName=DNS:localhost",
                    "-keyout",
                    str(key),
                    "-out",
                    str(crt),
                ],
                check=True,
                capture_output=True,
            )
            with ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as server:
                ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
                ctx.load_cert_chain(crt, key)
                server.socket = ctx.wrap_socket(server.socket, server_side=True)
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    self.exercise(folder, crt, server)
                finally:
                    server.shutdown()
                    thread.join()

    def exercise(self, folder, crt, server):
        profile = dict(
            environment="sandbox",
            publisher="example-publisher",
            domain="example.invalid",
            provider="local",
            console="https://localhost:" + str(server.server_port),
        )
        app.save(app.PROFILE, profile)
        ca = app.STATE / "console-ca.pem"
        with patch.object(app, "CONSOLE_CA_INPUT", crt), patch.object(sys, "argv", ["publisher", "setup"]):
            with patch("builtins.input", return_value=""), self.assertRaisesRegex(app.CustomerError, "cancelled"):
                app.main()
            self.assertFalse(ca.exists())
            with patch("builtins.input", return_value="TRUST CA"):
                app.main()
            self.assertEqual(ca.read_bytes(), crt.read_bytes())
            unchanged_key = app.KEYSET.read_bytes()
            with patch("builtins.input", side_effect=AssertionError("identical trust must resume without a prompt")):
                app.main()
            with patch.object(app, "CONSOLE_CA_INPUT", Path("/etc/ssl/certs/ca-certificates.crt")):
                with patch("builtins.input", return_value=""), self.assertRaisesRegex(app.CustomerError, "cancelled"):
                    app.main()
                self.assertEqual(ca.read_bytes(), crt.read_bytes())
                with patch("builtins.input", return_value="TRUST CA"):
                    app.main()
                self.assertNotEqual(ca.read_bytes(), crt.read_bytes())
            with patch("builtins.input", return_value="TRUST CA"):
                app.main()
            self.assertEqual(ca.read_bytes(), crt.read_bytes())
            self.assertEqual(app.KEYSET.read_bytes(), unchanged_key)
        app.setup(profile)
        public = app.KEYSET.read_bytes()
        app.setup(profile)
        self.assertEqual(
            public, app.KEYSET.read_bytes(), "resuming must preserve the public key"
        )
        self.assertEqual((app.PRIVATE / "user.pin").stat().st_mode & 0o077, 0)
        draft = json.loads(
            Path("/kit/examples/publisher/occupancy/draft.json").read_text()
        )["offering"]
        digest = app.b64(hashlib.sha256(cbor2.dumps(draft, canonical=True)).digest())
        server.offering = draft
        ticket = dict(
            format="opencheque-publisher-action-v1",
            environment="sandbox",
            publisher_id=profile["publisher"],
            offering_id=draft["id"],
            approval_revision=4,
            offering_digest=digest,
            token="test-token-0123456789abcd",
            expires_at=int(time.time()) + 600,
        )
        server.ticket = ticket
        server.result = None
        server.posts = 0
        real_load = app.load

        def with_ticket(path):
            if path == Path("/action.json"):
                return ticket.copy()
            return real_load(path)

        with patch.object(app, "load", side_effect=with_ticket):
            with self.assertRaisesRegex(app.CustomerError, "does not match"):
                app.check_action({**ticket, "environment": "production"}, profile)
            with self.assertRaisesRegex(app.CustomerError, "expired"):
                app.check_action({**ticket, "expires_at": 0}, profile)
            server.offering = {**draft, "price_minor": 12345}
            with self.assertRaisesRegex(app.CustomerError, "approved digest"):
                app.publish(profile)
            self.assertEqual(server.posts, 0)
            server.offering = draft
            with patch("builtins.input", return_value=""):
                app.publish(profile)
            self.assertEqual(server.posts, 0)
            with patch("builtins.input", return_value="PUBLISH"):
                app.publish(profile)
            self.assertEqual(server.posts, 1)
            app.publish(profile)
            self.assertEqual(server.posts, 1)
            self.assertEqual(
                app.load(app.STATE / "last-publication.json")["state"],
                "PENDING_CANARIES",
            )


if __name__ == "__main__":
    unittest.main()
