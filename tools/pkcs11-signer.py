#!/usr/bin/env python3
"""OpenCheque signer v1 for a pre-provisioned, non-exportable PKCS#11 Ed25519 key."""

import base64
import json
import os
import re
import stat
import sys
from pathlib import Path

import pkcs11
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from pkcs11 import Attribute as A

MAX_REQUEST = 65536
# RFC 8410 Ed25519 OID and the PKCS#11 Edwards curveName encoding.
ED25519_PARAMS = {bytes.fromhex("06032b6570"), b"\x13\x0cedwards25519"}


class SignerError(Exception):
    """Diagnostic safe to display to the custodian."""


def parse_request(stream):
    raw = stream.read(MAX_REQUEST + 1)
    if len(raw) > MAX_REQUEST:
        raise SignerError("signer request exceeds the size limit")
    request = json.loads(raw)
    if (
        not isinstance(request, dict)
        or type(request.get("v")) is not int
        or request["v"] != 1
    ):
        raise SignerError("expected signer protocol v1")
    operation = request.get("operation")
    if operation in ("create", "public") and set(request) == {"v", "operation"}:
        return operation, None
    if operation != "sign" or set(request) != {"v", "operation", "input"}:
        raise SignerError("invalid signer operation or fields")
    value = request["input"]
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise SignerError("invalid base64url signing input")
    data = base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))
    if encode(data) != value:
        raise SignerError("non-canonical base64url signing input")
    return operation, data


def encode(raw):
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def load_config(path):
    cfg = json.loads(Path(path).read_bytes())
    if not isinstance(cfg, dict) or set(cfg) != {
        "module",
        "token_serial",
        "key_id",
        "pin_file",
    }:
        raise SignerError("expected module, token_serial, key_id, and pin_file")
    if not all(isinstance(value, str) and value for value in cfg.values()):
        raise SignerError("empty or invalid signer setting")
    if not all(Path(cfg[k]).is_absolute() for k in ("module", "pin_file")):
        raise SignerError("module and pin_file must be absolute paths")
    if not re.fullmatch(r"[ -~]{1,16}", cfg["token_serial"]):
        raise SignerError("invalid token serial")
    if not re.fullmatch(r"(?:[0-9a-fA-F]{2})+", cfg["key_id"]):
        raise SignerError("key_id must be non-empty hexadecimal byte pairs")
    return cfg


def user_pin(path):
    # Check the opened descriptor, including when a secret mount uses symlinks.
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NONBLOCK), "rb") as f:
        permissions = os.fstat(f.fileno()).st_mode
        if not stat.S_ISREG(permissions) or permissions & 0o077:
            raise SignerError("pin_file must be an owner-only regular file")
        raw = f.read(1025)
    pin = raw.removesuffix(b"\n").removesuffix(b"\r")
    if len(raw) > 1024 or not pin or any(c in pin for c in (b"\n", b"\r", b"\0")):
        raise SignerError("invalid PIN file format")
    return pin.decode("utf-8")


def one_key(session, object_class, key_id):
    matches = list(
        session.get_objects({A.CLASS: object_class, A.ID: key_id, A.TOKEN: True})
    )
    if len(matches) != 1:
        raise SignerError(
            "expected exactly one token object of each key class with this ID"
        )
    key = matches[0]
    if key[A.KEY_TYPE] != pkcs11.KeyType.EC_EDWARDS:
        raise SignerError("key is not an Edwards key")
    return key


def respond(cfg, operation, data):
    module = pkcs11.lib(cfg["module"])
    token = module.get_token(token_serial=cfg["token_serial"].encode("ascii"))
    with token.open(rw=False, user_pin=user_pin(cfg["pin_file"])) as session:
        key_id = bytes.fromhex(cfg["key_id"])
        public = one_key(session, pkcs11.ObjectClass.PUBLIC_KEY, key_id)
        private = one_key(session, pkcs11.ObjectClass.PRIVATE_KEY, key_id)
        if public[A.EC_PARAMS] not in ED25519_PARAMS:
            raise SignerError("expected Ed25519 curve parameters")
        if private[A.EXTRACTABLE] or not all(
            private[attr]
            for attr in (
                A.LOCAL,
                A.PRIVATE,
                A.SIGN,
                A.SENSITIVE,
                A.ALWAYS_SENSITIVE,
                A.NEVER_EXTRACTABLE,
            )
        ):
            raise SignerError(
                "private key fails token generation, signing or non-exportability policy"
            )
        point = public[A.EC_POINT]
        # Modules supply either raw Edwards bytes or a DER OCTET STRING.
        if len(point) == 34 and point[:2] == b"\x04\x20":
            point = point[2:]
        if len(point) != 32:
            raise SignerError("invalid Ed25519 public point")
        result = {"v": 1, "public_key": encode(point)}
        if operation != "public":
            # Confirm the pair matches before publishing a key or returning a signature.
            message = (
                b"OpenCheque PKCS#11 organisation key possession v1"
                if operation == "create"
                else data
            )
            signature = private.sign(message, mechanism=pkcs11.Mechanism.EDDSA)
            Ed25519PublicKey.from_public_bytes(point).verify(signature, message)
            if operation == "sign":
                result["signature"] = encode(signature)
        return result


def main():
    if len(sys.argv) != 2:
        raise SignerError("usage: pkcs11-signer.py /absolute/path/to/config.json")
    operation, data = parse_request(sys.stdin.buffer)
    print(json.dumps(respond(load_config(sys.argv[1]), operation, data)))


if __name__ == "__main__":
    try:
        main()
    except SignerError as exc:
        sys.exit(f"Signer request failed: {exc}")
    except pkcs11.PKCS11Error as exc:
        sys.exit(f"PKCS#11 request failed: {type(exc).__name__}")
    except InvalidSignature:
        sys.exit(
            "Signer request failed: public and private keys do not match or signature is invalid"
        )
    except (OSError, ValueError, RuntimeError):
        sys.exit(
            "Signer request failed: check configuration, file access and provider module"
        )
