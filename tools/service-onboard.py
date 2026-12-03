#!/usr/bin/env python3
"""Validate the role and mount set before the Linux container can start."""

import argparse
import json
import sys
from pathlib import Path


def fail(message):
    raise ValueError(message)


def validate(
    role,
    channel,
    digest,
    pin,
    bundle=Path("/bundle"),
    workspace_file=Path("/workspace.json"),
):
    workspace = json.loads(workspace_file.read_bytes())
    config = json.loads((bundle / "config/config.json").read_bytes())
    publisher = role == "publisher-node"
    kind = "publisher" if publisher else "consumer"
    org = config.get(kind + "_id")
    if (
        not org
        or workspace.get("format") != "opencheque-workspace-v1"
        or workspace.get("role") != kind
        or workspace.get("organisation_id") != org
        or workspace.get("environment") != channel
        or workspace.get("release_signing_key_sha256") != pin
    ):
        fail(
            "Select the workspace and service configuration issued for the same organisation, role, environment and release key."
        )
    if (
        config.get("role") != role
        or config.get("environment") != channel
        or config.get("release_manifest_digest") != digest
    ):
        fail(
            "The service configuration must name this role, environment and signed runtime manifest digest."
        )
    if config.get("network", {}).get("bind") != "0.0.0.0:8443":
        fail("Set the container listener in the issued ServiceConfig to 0.0.0.0:8443.")
    if config.get("deployment") != "kubernetes":
        fail(
            "Use an operator-issued enrolled service configuration for networked deployment."
        )
    if publisher and not config.get("registration"):
        fail(
            "The publisher needs its custodian-signed Node registration before startup. Complete the Node enrolment handoff."
        )
    allowed = (
        {
            "config",
            "tls",
            "material",
            "public",
            "source-credentials",
            "canaries",
            "delivery",
            "enrolment",
        }
        if publisher
        else {
            "config",
            "tls",
            "material",
            "public",
            "oauth",
            "vault",
            "trust",
            "identity",
            "credentials",
        }
    )
    dirs = []
    for d in sorted(allowed):
        if (bundle / d).is_dir():
            if (bundle / d).is_symlink():
                fail("Use ordinary private directories in the Linux service bundle.")
            for entry in (bundle / d).rglob("*"):
                if entry.is_symlink() or not (entry.is_file() or entry.is_dir()):
                    fail(f"Unexpected link or special file in the {d} directory.")
            dirs.append(d)
    # Report missing mounted inputs before starting a long-lived service.
    seen = set()

    def check_paths(value):
        if isinstance(value, dict):
            for item in value.values():
                check_paths(item)
        elif isinstance(value, list):
            for item in value:
                check_paths(item)
        elif isinstance(value, str):
            path = value.removeprefix("file://")
            if not path.startswith("/run/"):
                return
            relative = Path(path).relative_to("/run")
            if (
                ".." in relative.parts
                or not relative.parts
                or relative.parts[0] not in dirs
            ):
                fail(f"The service references an unconfigured mount at {path}.")
            source = bundle / relative
            if not source.is_file():
                fail(f"Missing service input at {path}.")
            if source.suffix == ".json" and source not in seen:
                seen.add(source)
                if source.stat().st_size > 4 * 1024 * 1024:
                    fail("A service configuration document is too large.")
                check_paths(json.loads(source.read_bytes()))

    check_paths(config)
    print("\n".join(dirs))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=["publisher-node", "subscriber-gateway"])
    parser.add_argument("channel", choices=["sandbox", "production"])
    parser.add_argument("manifest")
    parser.add_argument("fingerprint")
    args = parser.parse_args()
    try:
        validate(args.role, args.channel, args.manifest, args.fingerprint)
    except (ValueError, OSError, TypeError, KeyError) as error:
        sys.exit("Could not start this service: " + str(error))
