#!/usr/bin/env python3
"""Verify a customer release and optionally install its Linux CLI or bundled Z3 analyzer."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

FILES = ("image.oci.tar", "sbom.spdx.json")
ROLES = {"oc", "publisher-node", "subscriber-gateway"}

def sha(stream):
    return hashlib.file_digest(stream, "sha256").hexdigest()

def verify(directory, key, channel, output, *, analyzer=False):
    def file(name):
        path = directory / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"missing regular file: {name}")
        return path

    for name in ("release.json", *FILES):
        args = ["cosign", "verify-blob", "--key", str(key), "--bundle", str(file(name + ".sigstore.json"))]
        if channel == "sandbox":
            args.append("--insecure-ignore-tlog=true")
        subprocess.run([*args, str(file(name))], check=True)
    manifest = json.loads(file("release.json").read_bytes())
    if manifest["v"] != 1 or manifest["channel"] != channel or set(manifest["artifacts"]) != set(FILES):
        raise ValueError("release channel or artifact contract mismatch")
    executables = manifest["customer_executables"]
    if set(executables) != ROLES:
        raise ValueError("unexpected customer executable set")
    for name in FILES:
        with file(name).open("rb") as stream:
            if sha(stream) != manifest["artifacts"][name]:
                raise ValueError(f"digest mismatch: {name}")
    inventory = json.loads(file("sbom.spdx.json").read_bytes())
    if inventory.get("spdxVersion") != "SPDX-2.3" or not inventory.get("packages"):
        raise ValueError("missing SPDX package inventory")

    with tarfile.open(file("image.oci.tar"), "r:") as archive:
        members = {}
        for member in archive:
            if member.name in members or not (member.isfile() or member.isdir()):
                raise ValueError("ambiguous OCI archive member")
            members[member.name] = member
        def stream(name):
            return archive.extractfile(members[name])
        def blob(ref):
            digest = ref["digest"]
            algo, value = digest.split(":", 1)
            name = "blobs/sha256/" + value
            if algo != "sha256" or members[name].size != ref["size"] or sha(stream(name)) != value:
                raise ValueError("OCI content address mismatch")
            return stream(name)
        index = json.load(stream("index.json"))
        ref, = index["manifests"]
        image = json.load(blob(ref))
        config = json.load(blob(image["config"]))
        if (ref["digest"] != manifest["image_manifest_digest"] or
                image["config"]["digest"] != manifest["image_config_digest"] or
                config["os"] != "linux" or config["architecture"] != "amd64" or
                config["config"]["Labels"].get("io.opencheque.source-sha256") != manifest["source_tree_sha256"]):
            raise ValueError("image identity differs from signed manifest")
        found = {}
        # Defer installation until every layer and every customer binary has been checked.
        target = "usr/local/libexec/opencheque/z3" if analyzer else "usr/local/bin/oc"
        captured = False
        with tempfile.TemporaryFile() as executable:
            for layer in image["layers"]:
                with tarfile.open(fileobj=blob(layer), mode="r|*") as files:
                    for entry in files:
                        path = entry.name.removeprefix("./").rstrip("/")
                        role = path.removeprefix("usr/local/bin/") if path.startswith("usr/local/bin/") else None
                        if role is not None and (role not in ROLES or role in found or not entry.isfile()):
                            raise ValueError("unexpected runtime executable")
                        if path == target and output is not None:
                            if captured or not entry.isfile() or not entry.mode & 0o111 or not entry.size:
                                raise ValueError("ambiguous or invalid install target in image")
                            shutil.copyfileobj(files.extractfile(entry), executable)
                            captured = True
                            if role is not None:
                                executable.seek(0)
                                found[role] = sha(executable)
                        elif role is not None:
                            found[role] = sha(files.extractfile(entry))
            if found != executables:
                raise ValueError("customer executable digest mismatch")
            if output is not None:
                if not captured:
                    raise ValueError(f"verified image is missing {target}")
                executable.seek(0)
                with tempfile.NamedTemporaryFile(dir=output.parent, delete=False) as temp:
                    name = Path(temp.name)
                    try:
                        shutil.copyfileobj(executable, temp)
                        temp.flush()
                        os.fsync(temp.fileno())
                        os.fchmod(temp.fileno(), 0o755)
                        os.link(name, output)
                    finally:
                        name.unlink(missing_ok=True)
    with file("release.json").open("rb") as stream:
        print(json.dumps({"release_manifest_digest": "sha256:" + sha(stream),
                          "image_manifest_digest": ref["digest"], "channel": channel}))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--key", required=True, type=Path, help="independently trusted release verification key")
    parser.add_argument("--channel", required=True, choices=("sandbox", "production"))
    install = parser.add_mutually_exclusive_group()
    install.add_argument("--install-z3", type=Path, help="new destination for the Z3 executable from the signed image")
    install.add_argument("--install-oc", type=Path, help="new destination for the verified CLI")
    args = parser.parse_args()
    try:
        verify(args.directory, args.key, args.channel, args.install_z3 or args.install_oc, analyzer=args.install_z3 is not None)
    except (OSError, ValueError, KeyError, TypeError, tarfile.TarError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Release verification failed: {error}\n")
