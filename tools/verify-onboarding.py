#!/usr/bin/env python3
"""Verify the signed onboarding helpers for an independently trusted customer release."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify(args):
    release = args.release
    manifest = release / "onboarding.json"
    command = [
        "cosign",
        "verify-blob",
        "--key",
        str(args.key),
        "--bundle",
        str(release / "onboarding.json.sigstore.json"),
    ]
    if args.channel == "sandbox":
        command.append("--insecure-ignore-tlog=true")
    subprocess.run([*command, str(manifest)], check=True)
    info = json.loads(manifest.read_bytes())
    if (
        info.get("format") != "opencheque-onboarding-tools-v1"
        or info.get("channel") != args.channel
        or info.get("runtime_manifest_sha256")
        != digest((release / "release.json").read_bytes())
    ):
        raise ValueError(
            "The helpers do not belong to this runtime release and channel."
        )
    files = info["files"]
    if (
        not isinstance(files, dict)
        or not {
            "opencheque",
            "tools/verify-release.py",
            "tools/verify-onboarding.py",
            "onboard/publisher",
            "onboard/consumer",
        }
        <= files.keys()
    ):
        raise ValueError("The signed onboarding inventory is incomplete.")
    output = args.output
    if output is not None:
        output.mkdir(mode=0o700, exist_ok=True)
        if output.is_symlink() or any(output.iterdir()):
            raise ValueError("Choose an empty private directory for the verified copy.")
    kit = args.kit.resolve(strict=True)
    for name, expected in files.items():
        rel = PurePosixPath(name)
        if (
            rel.is_absolute()
            or ".." in rel.parts
            or rel.as_posix() != name
            or not rel.parts
            or not re.fullmatch("[0-9a-f]{64}", expected)
        ):
            raise ValueError("Invalid path or digest in inventory.")
        source = kit / name
        if source.resolve(strict=True) != source or not source.is_file():
            raise ValueError(f"Missing or redirected onboarding file: {name}")
        contents = source.read_bytes()
        if digest(contents) != expected:
            raise ValueError(f"Onboarding file differs from the signed copy: {name}")
        if output is not None:
            target = output / name
            target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(contents)
            target.chmod(0o700 if name == "opencheque" else 0o600)
    print(
        f"Verified {len(files)} onboarding files for {args.channel}.", file=sys.stderr
    )


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, required=True)
    parser.add_argument("--release", type=Path, required=True)
    parser.add_argument("--key", type=Path, required=True)
    parser.add_argument("--channel", choices=["sandbox", "production"], required=True)
    parser.add_argument("--output", type=Path)
    try:
        verify(parser.parse_args())
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        subprocess.CalledProcessError,
    ) as error:
        parser.exit(1, f"Onboarding verification failed: {error}\n")
