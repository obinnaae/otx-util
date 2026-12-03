#!/usr/bin/env python3
"""Two-container first Node registration, restricted to an empty catalogue."""

import base64
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.exceptions import InvalidSignature

spec = importlib.util.spec_from_file_location(
    "activation", Path(__file__).with_name("publisher-activation.py")
)
act = importlib.util.module_from_spec(spec)
spec.loader.exec_module(act)
require = act.require
TYPE = "oc-node-config+jwt"


def encode(raw):
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def ephemeral(key_file):
    # This key exists only inside the network-disabled derivation process.
    # Restrict even the transient callback to an empty Node registration.
    key = Ed25519PrivateKey.from_private_bytes(act.read(key_file, 32))
    req = json.loads(sys.stdin.buffer.read(65537))
    require(req.get("v") == 1, "Unexpected derivation request.")
    result = {"public_key": encode(key.public_key().public_bytes_raw())}
    if req.get("operation") == "sign":
        msg = act.unb64(req["input"])
        header, body = msg.decode().split(".")
        payload = json.loads(act.unb64(body))
        require(
            json.loads(act.unb64(header)) == {"alg": "EdDSA", "typ": TYPE}
            and payload.get("offering_digests") == {}
            and payload.get("manifests") == {},
            "First enrolment requires an empty catalogue.",
        )
        result["signature"] = encode(key.sign(msg))
    else:
        require(req.get("operation") == "public", "Unexpected derivation operation.")
    print(json.dumps(result))


def inputs(run_root, channel, release):
    raw = act.read(run_root / "config/config.json")
    config = json.loads(raw)
    require(
        not config.get("registration"),
        "This Node already has a registration. Use publisher activate for an accepted offering.",
    )
    require(
        config.get("role") == "publisher-node"
        and config.get("publisher_id")
        and config.get("environment") == channel
        and config.get("release_manifest_digest") == release,
        "Choose the correct environment, publisher Node and verified release.",
    )
    catalog = act.pinned_path(
        config["catalog"], (run_root / "config", run_root / "public")
    )
    pack_bytes = act.read(catalog)
    pack = json.loads(pack_bytes)
    require(
        pack.get("offerings") == []
        and len(pack.get("publishers", [])) == 1
        and pack["publishers"][0]["id"] == config["publisher_id"]
        and pack.get("environment") == channel,
        "First enrolment requires the publisher's empty catalogue in this environment.",
    )
    node = config.get("node_id") or pack["publishers"][0]["node_id"]
    require(
        node == pack["publishers"][0]["node_id"] and node,
        "The Node identity must match the deployment owner's catalogue.",
    )
    return raw, config, pack_bytes, node


def prepare(run_root, channel, release):
    raw, config, pack, node = inputs(run_root, channel, release)
    projection = act.import_config(config)
    projection.update(
        {
            k: config.get(k)
            for k in (
                "hpke_key",
                "node_id",
                "source_binding",
                "delivery_binding",
                "delivery_key",
                "release_manifest_digest",
            )
        }
    )
    for k in (
        "signing_key",
        "hpke_key",
        "source_binding",
        "delivery_binding",
        "delivery_key",
    ):
        require(
            isinstance(projection.get(k), str),
            f"Have the deployment owner supply {k} in the service configuration.",
        )
        act.pinned_path(
            projection[k],
            tuple(
                run_root / d
                for d in (
                    "config",
                    "public",
                    "material",
                    "delivery",
                    "source-credentials",
                )
            ),
        )
    delivery = json.loads(act.read(Path(projection["delivery_binding"])))
    require(
        delivery.get("publisher_id") == config["publisher_id"]
        and delivery.get("environment") == channel,
        "Select the delivery binding for this publisher and environment.",
    )
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        key = Ed25519PrivateKey.generate()
        act.durable(folder / "temp-key", key.private_bytes_raw())
        provider = {
            "command": sys.executable,
            "args": [
                str(Path(__file__).resolve()),
                "ephemeral",
                str(folder / "temp-key"),
            ],
        }
        (folder / "provider").write_text(json.dumps(provider))
        (folder / "empty.json").write_bytes(pack)
        projection["catalog"] = str(folder / "empty.json")
        (folder / "projection").write_text(json.dumps(projection))
        act.run(
            "admin",
            "node-config",
            folder / "provider",
            folder / "projection",
            folder / "derived",
        )
        payload = act.verify(
            act.read(folder / "derived", 16384).decode(),
            TYPE,
            encode(key.public_key().public_bytes_raw()),
        )
    validate(payload, config, channel, release, node)
    return {
        "config_sha256": hashlib.sha256(raw).hexdigest(),
        "catalog_sha256": hashlib.sha256(pack).hexdigest(),
        "registration": payload,
    }


def validate(value, config, channel, release, node):
    require(
        set(value)
        == {
            "environment",
            "publisher_id",
            "node_id",
            "signing_key",
            "key_config",
            "source_binding_digest",
            "delivery",
            "offering_digests",
            "manifests",
            "iat",
            "exp",
            "release_manifest_digest",
        },
        "The Node proposal contains unexpected fields.",
    )
    require(
        (
            value["publisher_id"],
            value["environment"],
            value["node_id"],
            value["release_manifest_digest"],
        )
        == (config["publisher_id"], channel, node, release)
        and value["offering_digests"] == {}
        and value["manifests"] == {},
        "The proposed initial registration differs from the service identity or includes an offering.",
    )
    require(
        len(act.unb64(value["signing_key"])) == 32
        and len(act.unb64(value["source_binding_digest"])) == 32,
        "Invalid Node signing identity or source fingerprint.",
    )
    delivery = value["delivery"]
    require(
        isinstance(delivery, dict)
        and set(delivery)
        == {"config_digest", "binding_digest", "key_config", "daily_cap"}
        and len(act.unb64(delivery["config_digest"]))
        == len(act.unb64(delivery["binding_digest"]))
        == 32
        and type(delivery["daily_cap"]) is int
        and 0 < delivery["daily_cap"] <= 2**32 - 1,
        "Invalid public delivery registration.",
    )
    for identifier, encoded in ((1, value["key_config"]), (2, delivery["key_config"])):
        data = act.unb64(encoded)
        require(
            len(data) == 41
            and data[:3] == bytes((identifier, 0, 32))
            and data[-6:] == bytes((0, 4, 0, 1, 0, 3)),
            "Invalid public encryption key.",
        )
    require(
        type(value["iat"]) is int
        and type(value["exp"]) is int
        and value["exp"] == value["iat"] + 3600
        and 0 <= int(time.time()) - value["iat"] < 900,
        "The proposal is stale. Run publisher enrol again.",
    )


def approve(proposal, run_root, profile, state, channel, release, get_signer, confirm):
    raw, config, pack, node = inputs(run_root, channel, release)
    require(
        profile.get("publisher") == config["publisher_id"]
        and profile.get("environment") == channel,
        "The Node bundle belongs to a different publisher workspace or environment.",
    )
    key = json.loads(act.read(state / "public/opencheque-keys.json"))["keys"][0]["x"]
    require(
        config["public"]["organisations"].get(profile["publisher"]) == key,
        "The deployment bundle has a different organisation verification key.",
    )
    require(
        set(proposal) == {"config_sha256", "catalog_sha256", "registration"}
        and proposal["config_sha256"] == hashlib.sha256(raw).hexdigest()
        and proposal["catalog_sha256"] == hashlib.sha256(pack).hexdigest(),
        "The deployment bundle changed. Run publisher enrol again.",
    )
    registration = proposal["registration"]
    validate(registration, config, channel, release, node)
    print(
        f"Register {node} for {profile['publisher']} in {channel} with an empty catalogue?"
    )
    print("Node signing public key:", registration["signing_key"])
    print("Source binding fingerprint:", registration["source_binding_digest"])
    print("Delivery binding fingerprint:", registration["delivery"]["binding_digest"])
    require(confirm(), "Enrolment cancelled.")
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "payload").write_text(json.dumps(registration))
        validate(registration, config, channel, release, node)
        act.run(
            "admin",
            "sign",
            get_signer(),
            TYPE,
            folder / "payload",
            folder / "registration",
        )
        compact = act.read(folder / "registration", 16384).decode()
        require(
            act.verify(compact, TYPE, key) == registration,
            "The signer returned an unexpected registration.",
        )
    config_dir = run_root / "config"
    archive = config_dir / "turnkey-revisions"
    archive.mkdir(mode=0o700, exist_ok=True)
    require(
        archive.is_dir() and not archive.is_symlink(), "Invalid registration archive."
    )
    revision = Path(tempfile.mkdtemp(prefix="initial-", dir=archive))
    act.durable(revision / "previous-config.json", raw)
    act.durable(
        revision / "next-config.json",
        json.dumps(dict(config, registration=compact), indent=2).encode() + b"\n",
    )
    act.sync_dir(revision)
    act.sync_dir(archive)
    current, _, current_pack, _ = inputs(run_root, channel, release)
    require(
        current == raw and current_pack == pack,
        "The service bundle changed. Run publisher enrol again.",
    )
    os.replace(revision / "next-config.json", config_dir / "config.json")
    act.sync_dir(config_dir)
    print(
        "Initial registration saved. Finish domain and service enrolment with your operator, then use ./opencheque publisher node start."
    )


def main():
    os.umask(0o077)
    mode = sys.argv[1]
    if mode == "ephemeral":
        ephemeral(Path(sys.argv[2]))
        return
    _, _, channel, release = sys.argv
    run_root = Path("/run")
    if mode == "prepare":
        print(json.dumps(prepare(run_root, channel, release)))
        return
    require(mode == "approve", "Unknown enrolment operation.")
    sys.path.insert(0, "/kit/onboard")
    import publisher

    require(publisher.CHANNEL == channel, "Select the matching environment.")
    profile = publisher.load(publisher.PROFILE)
    fd = os.open(
        run_root / "config" / ".turnkey-activation.lock",
        os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW,
        0o600,
    )
    with os.fdopen(fd, "rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        approve(
            json.loads(act.read(Path("/node-proposal.json"), 16384)),
            run_root,
            profile,
            publisher.STATE,
            channel,
            release,
            lambda: publisher.setup(profile),
            lambda: input("Type ENROL to approve: ").strip() == "ENROL",
        )


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        OSError,
        KeyError,
        TypeError,
        IndexError,
        InvalidSignature,
        subprocess.SubprocessError,
    ) as exc:
        sys.exit("Publisher enrolment stopped. " + (str(exc) or "Invalid signature."))
