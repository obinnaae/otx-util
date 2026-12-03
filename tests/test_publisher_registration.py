"""Exercises real signed oc in an isolated directory with generated test identities."""

import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

import cbor2
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

KIT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "enrol", KIT / "tools/publisher-enrolment.py"
)
enrol = importlib.util.module_from_spec(spec)
spec.loader.exec_module(enrol)
act = enrol.act


def save(path, value):
    path.write_text(json.dumps(value))
    return path


def signer(key_path):
    key = Ed25519PrivateKey.from_private_bytes(key_path.read_bytes())
    request = json.load(sys.stdin)
    result = {"public_key": enrol.encode(key.public_key().public_bytes_raw())}
    if request["operation"] == "sign":
        result["signature"] = enrol.encode(key.sign(act.unb64(request["input"])))
    print(json.dumps(result))


class Registration(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for d in (
            "config",
            "canaries",
            "public",
            "material",
            "delivery",
            "workspace",
            "workspace/public",
            "workspace/approved",
        ):
            (self.root / d).mkdir()
        self.state = self.root / "workspace"
        self.profile = {"publisher": "example-publisher", "environment": "sandbox"}
        self.release = "sha256:" + "1" * 64
        self.org = Ed25519PrivateKey.generate()
        self.key = enrol.encode(self.org.public_key().public_bytes_raw())
        (self.root / "org-key").write_bytes(self.org.private_bytes_raw())
        self.signer = save(
            self.root / "fixture-signer.json",
            {
                "command": sys.executable,
                "args": [
                    str(Path(__file__).resolve()),
                    "sign",
                    str(self.root / "org-key"),
                ],
            },
        )
        for name in ("ed", "hpke", "delivery"):
            (self.root / "material" / name).write_bytes(os.urandom(32))
        self.catalog = save(
            self.root / "public/catalog.json",
            {
                "version": 1,
                "country": "NG",
                "environment": "sandbox",
                "region": None,
                "consumers": [],
                "offerings": [],
                "publishers": [
                    {
                        "id": "example-publisher",
                        "name": "Example",
                        "node_id": "node-01",
                        "telco": False,
                    }
                ],
            },
        )
        save(self.state / "public/opencheque-keys.json", {"keys": [{"x": self.key}]})
        self.source = self.root / "config/source.json"
        act.run(
            "connect",
            "init",
            "--http",
            "--claims",
            "UtilityOccupancyV1",
            "--out",
            self.root / "scaffold",
        )
        src = json.loads((self.root / "scaffold/SourceBinding.json").read_bytes())
        src["metadata"]["publisher"] = "example-publisher"
        save(self.source, src)
        (self.root / "delivery/token").write_text("synthetic-test-token")
        route = {
            "kind": "http",
            "endpoint": "https://delivery.example.test/send",
            "ca_certificate": str(self.root / "delivery/ca.crt"),
            "token_file": str(self.root / "delivery/token"),
            "token_header": "Authorization",
            "token_prefix": "Bearer ",
            "encoding": "json",
            "fields": {
                k: {"source": v}
                for k, v in (
                    ("destination", "destination"),
                    ("body", "text"),
                    ("sender", "sender"),
                    ("id", "idempotency_id"),
                )
            },
            "success_status": 202,
        }
        binding = save(
            self.root / "delivery/binding.json",
            {
                "version": 1,
                "publisher_id": "example-publisher",
                "environment": "sandbox",
                "sender": "Example",
                "daily_cap": 20,
                "console_origins": [],
                "route": route,
            },
        )
        self.config_file = self.root / "config/config.json"
        self.config = {
            "role": "publisher-node",
            "publisher_id": "example-publisher",
            "environment": "sandbox",
            "release_manifest_digest": self.release,
            "deployment": "kubernetes",
            "node_id": "node-01",
            "catalog": str(self.catalog),
            "public": {
                "organisations": {"example-publisher": self.key},
                "switchboard": self.key,
                "gateways": {},
                "consent": self.key,
                "consent_hpke": self.key,
            },
            "network": {
                "bind": "0.0.0.0:8443",
                "certificate": "server.crt",
                "private_key": "server.key",
                "ca_certificate": "ca.crt",
            },
            "tokens": {},
            "peers": {},
            "signing_key": str(self.root / "material/ed"),
            "hpke_key": str(self.root / "material/hpke"),
            "source_binding": str(self.source),
            "source_canaries": str(self.root / "canaries/source.json"),
            "delivery_key": str(self.root / "material/delivery"),
            "delivery_binding": str(binding),
            "settings": {
                "royalty_bps": 0,
                "organisation_daily_cap_minor": 1000,
                "agent_daily_cap_minor": 1000,
                "maximum_inflight_minor": 1000,
                "minimum_node_response_ms": 40,
                "agent_sponsor": "example-sponsor",
            },
        }
        save(self.config_file, self.config)

    def propose(self):
        return enrol.prepare(self.root, "sandbox", self.release)

    def approve(self, proposal, get_signer=None):
        enrol.approve(
            proposal,
            self.root,
            self.profile,
            self.state,
            "sandbox",
            self.release,
            get_signer or (lambda: self.signer),
            lambda: True,
        )

    def candidate(self, price=25, prior=None):
        offering = json.loads(
            (KIT / "examples/publisher/occupancy/draft.json").read_bytes()
        )["offering"]
        offering["reachable_outputs"] = [
            offering["negative"],
            offering["rules"][0]["emit"],
        ]
        offering["price_minor"] = price
        revision = enrol.encode(
            hashlib.sha256(cbor2.dumps(offering, canonical=True)).digest()
        )
        target = self.state / "approved" / (revision + ".jws")
        act.run(
            "admin",
            "sign",
            self.signer,
            "oc-offering+jwt",
            save(self.root / "candidate.json", offering),
            target,
        )
        save(
            self.state / "last-publication.json",
            {
                "id": offering["id"],
                "digest": revision,
                "state": "PENDING_CANARIES",
                "prior_digest": prior,
            },
        )
        return offering, revision

    def activate(self, signer=None, confirm=lambda: True):
        act.activate(
            self.profile,
            self.state,
            self.root,
            self.release,
            signer or (lambda: self.signer),
            confirm,
        )

    def test_empty_enrol_then_import_signed_revisions(self):
        proposal = self.propose()
        self.approve(proposal)
        first = self.config_file.read_bytes()
        self.assertEqual(
            act.verify(json.loads(first)["registration"], enrol.TYPE, self.key),
            proposal["registration"],
        )
        with self.assertRaisesRegex(ValueError, "already has a registration"):
            self.propose()
        offering, digest = self.candidate()
        with self.assertRaisesRegex(ValueError, "install synthetic test cases"):
            self.activate()
        self.assertEqual(self.config_file.read_bytes(), first)
        save(
            self.root / "canaries" / (offering["id"] + ".json"),
            {
                "version": 1,
                "synthetic": True,
                "offering_id": offering["id"],
                "cases": [{"subject": "synthetic"}],
            },
        )
        with self.assertRaisesRegex(ValueError, "cancelled"):
            self.activate(
                signer=lambda: self.fail("Unexpected signing"), confirm=lambda: False
            )
        self.activate()
        current = self.config_file.read_bytes()
        saved = json.loads(current)
        self.assertEqual(
            act.verify(saved["registration"], enrol.TYPE, self.key)["offering_digests"],
            {offering["id"]: digest},
        )
        self.assertEqual(
            (Path(saved["catalog"]).parent / "previous-config.json").read_bytes(), first
        )
        self.assertEqual(
            json.loads(Path(saved["catalog"]).read_bytes())["offerings"], [offering]
        )
        self.activate(signer=lambda: self.fail("Replay requested signing"))
        self.assertEqual(self.config_file.read_bytes(), current)
        updated, digest2 = self.candidate(26, digest)
        receipt = self.state / "last-publication.json"
        expected = json.loads(receipt.read_bytes())
        save(receipt, dict(expected, prior_digest="unexpected-prior"))
        with self.assertRaisesRegex(ValueError, "prior revision approved"):
            self.activate(signer=lambda: self.fail("Unexpected signing"))
        self.assertEqual(self.config_file.read_bytes(), current)
        save(receipt, expected)
        self.activate()
        final = json.loads(self.config_file.read_bytes())
        self.assertEqual(
            (Path(final["catalog"]).parent / "previous-config.json").read_bytes(),
            current,
        )
        self.assertEqual(
            json.loads(Path(final["catalog"]).read_bytes())["offerings"], [updated]
        )
        self.assertEqual(
            act.verify(final["registration"], enrol.TYPE, self.key)["offering_digests"],
            {updated["id"]: digest2},
        )

    def test_rejects_altered_proposal_and_foreign_workspace(self):
        proposal = self.propose()
        before = self.config_file.read_bytes()
        altered = copy.deepcopy(proposal)
        altered["registration"]["manifests"]["incidental"] = "unsigned"
        with self.assertRaisesRegex(ValueError, "includes an offering"):
            self.approve(altered, lambda: self.fail("Unexpected signing"))
        self.profile["publisher"] = "another-publisher"
        with self.assertRaisesRegex(ValueError, "different publisher"):
            self.approve(proposal, lambda: self.fail("Unexpected signing"))
        self.assertEqual(self.config_file.read_bytes(), before)

    def test_shared_approval_and_bundle_lock(self):
        other_state = self.root / "alternate-profile"
        other_state.mkdir()
        with act.approval_locks(self.state, self.root / "config"):
            for state in (self.state, other_state):
                with (
                    self.assertRaisesRegex(ValueError, "in progress"),
                    act.approval_locks(state, self.root / "config"),
                ):
                    self.fail("Concurrent approval entered the critical section")
        with act.approval_locks(other_state, self.root / "config"):
            pass

    def test_rejects_inventory_at_first_enrolment(self):
        pack = json.loads(self.catalog.read_bytes())
        pack["offerings"] = [{"id": "unapproved"}]
        save(self.catalog, pack)
        with self.assertRaisesRegex(ValueError, "empty catalogue"):
            self.propose()


if __name__ == "__main__":
    if sys.argv[1:2] == ["sign"]:
        signer(Path(sys.argv[2]))
    else:
        unittest.main()
