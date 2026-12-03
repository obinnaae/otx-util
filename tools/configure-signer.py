#!/usr/bin/env python3
"""Write an oc signer configuration for the OpenBao, PKCS#11 or cloud KMS adapter in this kit."""
import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path


def configure(adapter, provider, output, python, softhsm_config):
    # Preserve the virtual environment's interpreter path, including its final symlink.
    interpreter = python.absolute()
    if not interpreter.is_file() or not os.access(interpreter, os.X_OK):
        raise ValueError("Choose an executable Python interpreter. Use the signer environment with your adapter dependencies.")
    provider = provider.absolute()
    if not provider.is_file():
        raise ValueError("Choose the provider configuration JSON file.")
    script = Path(__file__).resolve().with_name(adapter + "-signer.py")
    if not script.is_file():
        raise ValueError("Keep the configuration tool and signer adapters together in the customer kit.")
    document = {"command": str(interpreter), "args": [str(script), str(provider)]}
    if softhsm_config is not None:
        env = shutil.which("env")
        if adapter != "pkcs11" or not softhsm_config.is_file() or not env:
            raise ValueError("SoftHSM2 requires the pkcs11 adapter, a readable token configuration and env on PATH.")
        document = {"command": str(Path(env).absolute()),
                    "args": ["SOFTHSM2_CONF=" + str(softhsm_config.absolute()), str(interpreter), *document["args"]]}
    with tempfile.NamedTemporaryFile(dir=output.parent, mode="w", encoding="utf-8", delete=False) as tmp:
        try:
            json.dump(document, tmp, indent=2)
            tmp.write("\n")
            tmp.flush()
            os.fsync(tmp.fileno())
            os.link(tmp.name, output)
        finally:
            Path(tmp.name).unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("adapter", choices=("bao", "pkcs11", "cloud"))
    parser.add_argument("provider", type=Path, help="provider configuration readable by your signer")
    parser.add_argument("output", type=Path, help="new private output file")
    parser.add_argument("--python", type=Path, default=Path(sys.executable),
                        help="interpreter with the adapter dependencies installed")
    parser.add_argument("--softhsm-config", type=Path, help="SoftHSM2 token-store configuration to use on each invocation")
    args = parser.parse_args()
    try:
        configure(args.adapter, args.provider, args.output, args.python, args.softhsm_config)
    except FileExistsError:
        parser.exit(1, "Output already exists. Choose a new file.\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Could not configure the signer: {error}\n")
