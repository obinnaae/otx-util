#!/usr/bin/env python3
"""Install the last Studio-accepted revision onto an enrolled Publisher Node."""

import base64
from contextlib import ExitStack, contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature

LIMIT = 1024 * 1024


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path, limit=LIMIT):
    require(
        path.is_file() and not path.is_symlink(), f"Missing regular file: {path.name}"
    )
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    require(len(data) <= limit, f"Input too large: {path.name}")
    return data


def unb64(value):
    require(
        isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_-]+", value),
        "Invalid signature encoding.",
    )
    raw = base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))
    require(
        base64.urlsafe_b64encode(raw).decode().rstrip("=") == value,
        "Invalid signature encoding.",
    )
    return raw


def verify(compact, typ, key):
    require(
        isinstance(compact, str) and len(compact) <= 65536, "Invalid signed document."
    )
    header, payload, signature = compact.split(".")
    require(
        json.loads(unb64(header)) == {"alg": "EdDSA", "typ": typ},
        "Unexpected signed document type.",
    )
    Ed25519PublicKey.from_public_bytes(unb64(key)).verify(
        unb64(signature), (header + "." + payload).encode()
    )
    return json.loads(unb64(payload))


def pinned_path(value, directories):
    path = Path(value)
    require(
        ".." not in path.parts and any(path.is_relative_to(d) for d in directories),
        "The catalogue or synthetic fixture must be under the prepared public, config or canaries mount.",
    )
    require(
        path.resolve() == path, "Use an ordinary file in the prepared service bundle."
    )
    return path


def durable(path, data):
    with path.open("xb") as stream:
        os.chmod(path, 0o600)
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def sync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def run(*args):
    result = subprocess.run(
        ["oc", *map(str, args)], stdout=subprocess.PIPE, check=True, timeout=120
    )
    return result.stdout


def import_config(config):
    # oc claim import only needs trust roots and catalogue. The runtime config
    # may refer to private DB state or optional provider mounts unavailable here.
    fields = (
        "role",
        "environment",
        "deployment",
        "network",
        "catalog",
        "signing_key",
        "public",
        "settings",
        "publisher_id",
    )
    return {**{key: config[key] for key in fields}, "peers": {}, "tokens": {}}


def activate(profile, state, run_root, expected_release, get_signer, confirm):
    import cbor2

    def digest(value):
        return (
            base64.urlsafe_b64encode(
                hashlib.sha256(cbor2.dumps(value, canonical=True)).digest()
            )
            .decode()
            .rstrip("=")
        )

    folder = run_root / "config"
    config_file = folder / "config.json"
    old_bytes = read(config_file)
    config = json.loads(old_bytes)
    publisher = profile["publisher"]
    require(
        config.get("role") == "publisher-node"
        and config.get("publisher_id") == publisher
        and config.get("environment") == profile["environment"]
        and config.get("release_manifest_digest") == expected_release,
        "Select the enrolled Node bundle for this publisher, environment and verified release.",
    )
    require(
        config.get("registration"),
        "First Node enrolment is required. Have your deployment owner prepare the Node identity, source and delivery bindings and obtain a custodian-signed initial registration. See Publisher admin guide, Node enrolment.",
    )
    key = json.loads(read(state / "public/opencheque-keys.json"))["keys"][0]["x"]
    require(
        config["public"]["organisations"].get(publisher) == key,
        "The Node trust root differs from the workspace organisation key.",
    )
    old = verify(config["registration"], "oc-node-config+jwt", key)
    catalog_path = pinned_path(config["catalog"], (run_root / "public", folder))
    catalog_bytes = read(catalog_path, 4 * LIMIT)
    catalog = json.loads(catalog_bytes)
    identity = next((p for p in catalog["publishers"] if p["id"] == publisher), {})
    require(
        old.get("publisher_id") == publisher
        and old.get("environment") == profile["environment"]
        and old.get("release_manifest_digest") == expected_release
        and old.get("node_id") == (config.get("node_id") or identity.get("node_id"))
        and old.get("source_binding_digest")
        and config.get("source_binding")
        and config.get("source_canaries"),
        "The signed serving identity, release or source binding is incomplete. Ask your deployment owner to verify enrolment.",
    )
    now = int(time.time())
    require(
        old["iat"] <= now < old["exp"],
        "The enrolled registration has expired or is not yet valid. Obtain a current registration from your deployment owner.",
    )
    expected = {
        o["id"]: o for o in catalog["offerings"] if o["publisher_id"] == publisher
    }
    require(
        set(expected) == set(old["offering_digests"]) == set(old["manifests"]),
        "The current catalogue differs from the signed Node registration.",
    )
    for oid, entry in expected.items():
        require(
            verify(old["manifests"][oid], "oc-offering+jwt", key) == entry
            and digest(entry) == old["offering_digests"][oid],
            "The active catalogue contains an unverified revision.",
        )
    result = json.loads(read(state / "last-publication.json", 16384))
    oid, revision = result["id"], result["digest"]
    require(
        isinstance(oid, str)
        and re.fullmatch(r"[A-Za-z0-9_.:@-]{1,128}", oid)
        and isinstance(revision, str)
        and re.fullmatch(r"[A-Za-z0-9_-]{43}", revision)
        and result.get("state") == "PENDING_CANARIES",
        "Missing the accepted Studio publication. Sign and submit the approved revision first.",
    )
    manifest = state / "approved" / (revision + ".jws")
    require(
        manifest.is_file(),
        "This workspace does not have the approved signed revision. Activate it from the workspace used to sign.",
    )
    compact = read(manifest, 65536).decode().strip()
    entry = verify(compact, "oc-offering+jwt", key)
    require(
        entry.get("publisher_id") == publisher
        and entry.get("id") == oid
        and digest(entry) == revision,
        "The signed offering differs from the accepted publication.",
    )
    fixtures = config.get("offering_canaries", {}).get(
        oid, str(run_root / "canaries" / (oid + ".json"))
    )
    fixture_file = pinned_path(fixtures, (run_root / "canaries",))
    require(
        fixture_file.is_file(),
        f"Have the source owner install synthetic test cases for {oid} at {fixtures}, then retry.",
    )
    cases = json.loads(read(fixture_file))
    require(
        cases.get("offering_id") == oid
        and cases.get("synthetic") is True
        and cases.get("version") == 1
        and isinstance(cases.get("cases"), list)
        and cases["cases"],
        "The canary file must contain synthetic source cases for this specific offering.",
    )

    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        # Project the validated catalogue bytes into a private file before oc reads them.
        (scratch / "prior.json").write_bytes(catalog_bytes)
        projection = dict(import_config(config), catalog=str(scratch / "prior.json"))
        (scratch / "import.json").write_text(json.dumps(projection))
        (scratch / "candidate.jws").write_text(compact)
        args = [
            "claim",
            "import",
            scratch / "import.json",
            scratch / "candidate.jws",
            scratch / "catalog.json",
        ]
        prior_digest = old["offering_digests"].get(oid)
        if prior_digest != revision:
            require(
                "prior_digest" in result and result["prior_digest"] == prior_digest,
                "The installed offering differs from the prior revision approved by Studio. Reconcile the Node with the deployment owner before retrying.",
            )
        if prior_digest and prior_digest != revision:
            args += ["--replaces", prior_digest]
        imported = json.loads(run(*args))
        require(
            imported.get("digest") == revision
            and imported.get("offering_id") == oid
            and imported.get("status") == "IMPORTED",
            "The native catalogue import differs from the approved offering.",
        )
        if (
            prior_digest == revision
            and config.get("offering_canaries", {}).get(oid) == fixtures
        ):
            print(
                "This approved revision is already installed. Check Node status and the Studio canary gate."
            )
            return
        print(
            f"Install {oid} ({revision}) on {old['node_id']} for {publisher} in {profile['environment']}?"
        )
        require(confirm(), "Activation cancelled.")
        now = int(time.time())
        require(
            old["iat"] <= now < old["exp"],
            "The previous registration expired during review. Request a current registration.",
        )
        new = dict(
            old,
            iat=now,
            exp=now + 3600,
            manifests={**old["manifests"], oid: compact},
            offering_digests={**old["offering_digests"], oid: revision},
        )
        payload = scratch / "registration.json"
        payload.write_text(json.dumps(new, separators=(",", ":")))
        target = scratch / "registration.jws"
        run("admin", "sign", get_signer(), "oc-node-config+jwt", payload, target)
        registration = read(target, 65536).decode().strip()
        require(
            verify(registration, "oc-node-config+jwt", key) == new,
            "The signer returned an unexpected Node registration.",
        )
        archive = folder / "turnkey-revisions"
        archive.mkdir(mode=0o700, exist_ok=True)
        require(
            archive.is_dir() and not archive.is_symlink(), "Invalid activation archive."
        )
        revision_dir = Path(tempfile.mkdtemp(prefix="revision-", dir=archive))
        durable(revision_dir / "previous-config.json", old_bytes)
        durable(
            revision_dir / "catalog.json", read(scratch / "catalog.json", 4 * LIMIT)
        )
        sync_dir(revision_dir)
        sync_dir(archive)
        next_config = dict(
            config,
            registration=registration,
            catalog=str(revision_dir / "catalog.json"),
            offering_canaries={**config.get("offering_canaries", {}), oid: fixtures},
        )
        candidate = revision_dir / "next-config.json"
        durable(candidate, json.dumps(next_config, indent=2).encode() + b"\n")
        require(
            read(config_file) == old_bytes
            and read(catalog_path, 4 * LIMIT) == catalog_bytes,
            "The service bundle changed during activation. Review the current revision and retry.",
        )
        os.replace(candidate, config_file)
        sync_dir(folder)
        print(
            f"Installed the signed revision. Previous configuration is in config/turnkey-revisions/{revision_dir.name}/previous-config.json."
        )
        print(
            "For a Linux deployment, run ./opencheque publisher node restart. For Kubernetes, roll out the updated configuration through your release process. Then request the real Node canary in Studio and check admission."
        )


@contextmanager
def approval_locks(state, config_dir):
    # Use the same workspace lock as setup and Studio publication, then the
    # service lock so separate administrator profiles cannot race a bundle edit.
    with ExitStack() as held:
        for path in (state / ".lock", config_dir / ".turnkey-activation.lock"):
            fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
            stream = held.enter_context(os.fdopen(fd, "rb"))
            try:
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as error:
                raise ValueError(
                    "A publisher approval or service update is in progress. Retry after it completes."
                ) from error
        yield


def main():
    sys.path.insert(0, "/kit/onboard")
    import publisher

    os.umask(0o077)
    config_dir = Path("/run/config")
    with approval_locks(publisher.STATE, config_dir):
        profile = publisher.load(publisher.PROFILE)
        require(
            profile.get("environment") == publisher.CHANNEL,
            "Select the matching publisher environment.",
        )
        activate(
            profile,
            publisher.STATE,
            Path("/run"),
            sys.argv[1],
            lambda: publisher.setup(profile),
            lambda: (
                input("Type ACTIVATE to approve this Node registration: ").strip()
                == "ACTIVATE"
            ),
        )


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        OSError,
        KeyError,
        IndexError,
        TypeError,
        InvalidSignature,
        subprocess.SubprocessError,
    ) as exc:
        sys.exit(
            "Publisher activation stopped. "
            + (str(exc) or "The document signature is invalid.")
        )
