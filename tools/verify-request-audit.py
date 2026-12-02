#!/usr/bin/env python3
"""Verify publisher request inclusion against a witnessed checkpoint and a separately pinned public key."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile


def decode(value):
    return base64.b64decode(value + "=" * (-len(value) % 4), altchars=b"-_", validate=True)


def digest(value):
    return base64.urlsafe_b64encode(hashlib.sha256(value.encode()).digest()).decode().rstrip("=")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(row, witnessed, public, publisher, environment):
    signed = row["checkpoint"]
    require(isinstance(signed, str) and signed == witnessed, "published checkpoint differs or is pending")
    header, payload, sig = signed.split(".")
    require(json.loads(decode(header)) == {"alg":"EdDSA","typ":"oc-audit-checkpoint+jwt"}, "checkpoint type")
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "public").write_bytes(bytes.fromhex("302a300506032b6570032100") + decode(public))
        (root / "input").write_bytes((header + "." + payload).encode())
        (root / "signature").write_bytes(decode(sig))
        subprocess.run(["openssl","pkeyutl","-verify","-pubin","-keyform","DER","-inkey",root/"public",
                        "-rawin","-in",root/"input","-sigfile",root/"signature"],check=True,capture_output=True)
    checkpoint = json.loads(decode(payload))
    event = json.loads(row["canonical_event"])
    document = json.loads(row["document"])
    require(checkpoint["environment"] == environment == document["environment"], "environment differs")
    require(event["action"] == "EXCHANGE_REQUEST" and event["organisation_id"] == publisher == document["publisher_id"], "publisher differs")
    require(event["sequence"] == row["sequence"] <= row["checkpoint_sequence"] == checkpoint["sequence"], "sequence differs")
    require(digest(row["document"]) == event["after_digest"], "document was changed")
    event_hash = digest(row["previous_hash"] + "\n" + row["canonical_event"])
    current = digest("oc-demand-leaf/v1\n" + event_hash)
    for step in row["path"]:
        require(step["side"] in ("left","right"), "invalid path")
        left, right = (step["hash"],current) if step["side"] == "left" else (current,step["hash"])
        current = digest("oc-demand-branch/v1\n" + left + "\n" + right)
    require(current == checkpoint["request_root"], "inclusion proof does not match checkpoint")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("row","checkpoint","public","publisher","environment"):
        parser.add_argument(name)
    args = parser.parse_args()
    try:
        verify(json.loads(Path(args.row).read_text()), Path(args.checkpoint).read_text().strip(),
               Path(args.public).read_text().strip(), args.publisher, args.environment)
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        raise SystemExit("Request audit verification failed") from error
    print("Verified publisher request against the published checkpoint")
