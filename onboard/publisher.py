"""Customer publisher workspace. Only the short-lived setup container sees its signer."""

import base64
import ctypes
import fcntl
import hashlib
import http.client
import json
import os
import re
import secrets
import ssl
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import urlsplit

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATE = Path("/workspace")
PRIVATE = Path("/private")
PROFILE = STATE / "profile.json"
KEYSET = STATE / "public/opencheque-keys.json"
PROVIDER = Path("/provider/provider.json")
CONSOLE_CA_INPUT = Path("/input-ca.pem")
CHANNEL = os.environ["OC_CHANNEL"]


class CustomerError(Exception):
    pass


def stop(message):
    raise CustomerError(message)


def write_file(path, raw):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
        file.write(raw)
        file.flush()
        os.fsync(file.fileno())
    os.replace(file.name, path)


def save(path, value):
    write_file(path, (json.dumps(value, ensure_ascii=True, indent=2) + "\n").encode())


def install_console_ca(console, *, initial):
    if not CONSOLE_CA_INPUT.is_file():
        return
    with CONSOLE_CA_INPUT.open("rb") as source:
        pem = source.read(1024 * 1024 + 1)
    if len(pem) > 1024 * 1024:
        stop("Choose a PEM CA bundle smaller than one MiB.")
    try:
        ssl.create_default_context(cadata=pem.decode("ascii"))
    except (UnicodeError, ssl.SSLError, ValueError):
        stop("Choose the PEM certificate bundle for your Console.")
    destination = STATE / "console-ca.pem"
    previous = destination.read_bytes() if destination.exists() else None
    if previous == pem:
        return
    print("Console:", console)
    print("New CA file SHA-256:", hashlib.sha256(pem).hexdigest())
    if not initial:
        print("Current CA:", hashlib.sha256(previous).hexdigest() if previous else "system trust store")
        print("Compare the new SHA-256 file fingerprint with your installation operator.")
        if ask("Type TRUST CA to use this CA bundle for this Console") != "TRUST CA":
            stop("CA change cancelled. The workspace retains its current trust settings.")
    write_file(destination, pem)


def load(path):
    return json.loads(path.read_bytes())


def ask(prompt):
    try:
        return input(prompt + ": ").strip()
    except EOFError:
        stop("Resume in a terminal to finish these questions.")


def identifier(value):
    return (
        isinstance(value, str)
        and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}", value) is not None
    )


def origin(value):
    parsed = urlsplit(value)
    try:
        if parsed.port == 0:
            stop("Use a valid HTTPS port.")
    except ValueError:
        stop("Enter the HTTPS address your installation operator supplied.")
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.path not in ("", "/", "/console", "/console/")
        or parsed.query
        or parsed.fragment
        or "\\" in value
        or any(ord(x) < 33 for x in value)
    ):
        stop(
            "Use the HTTPS address of your known Console, for example https://console.example.org/console."
        )
    return "https://" + parsed.netloc


def key_provider():
    if not PROVIDER.exists():
        return "local"
    config = load(PROVIDER)
    if config.get("provider") in ("aws-kms", "google-cloud-kms"):
        return config["provider"]
    if "module" in config:
        return "pkcs11"
    if (
        "key" in config
        and "role" in config
        and "jwt_file" in config
        and "jwt_command" not in config
    ):
        return "openbao"
    stop(
        "The selected provider configuration must describe AWS KMS, Google Cloud KMS, PKCS#11, or OpenBao with a mounted JWT."
    )


def handoff():
    if not Path("/handoff.json").is_file():
        return None
    value = load(Path("/handoff.json"))
    expected_pin = os.environ.get("OC_WORKSPACE_RELEASE_PIN")
    required = {
        "format",
        "role",
        "environment",
        "organisation_id",
        "release_signing_key_sha256",
    }
    if (
        set(value) != required
        or value.get("format") != "opencheque-workspace-v1"
        or value.get("role") != "publisher"
        or value.get("environment") != CHANNEL
        or not identifier(value.get("organisation_id"))
        or not expected_pin
        or value.get("release_signing_key_sha256") != expected_pin
    ):
        stop(
            "This workspace file has the wrong role, environment or release-signing fingerprint. Download it from the correct Console."
        )
    return value["organisation_id"]


def profile(practice):
    organisation = handoff()
    if PROFILE.exists():
        value = load(PROFILE)
        if value["environment"] != CHANNEL or (
            organisation and organisation != value["publisher"]
        ):
            stop("This workspace belongs to another environment.")
        return value
    if KEYSET.exists() or (STATE / "tokens").exists():
        stop(
            "An existing identity has lost its profile. Restore its protected workspace backup."
        )
    if practice:
        value = dict(
            environment="sandbox",
            publisher="example-publisher",
            domain="publisher.example.invalid",
            console=None,
            provider="local",
        )
    else:
        print(
            "Set up a publisher. Your Console shows the organisation ID and registered domain under Settings."
        )
        publisher = organisation or ask("Publisher organisation ID")
        if organisation:
            print("Publisher workspace:", organisation)
        if not identifier(publisher):
            stop("Copy the exact organisation ID from your Console.")
        domain = ask("Registered organisation domain (without https://)").lower()
        labels = domain.split(".")
        if (
            len(labels) < 2
            or len(domain) > 253
            or any(
                not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", x)
                for x in labels
            )
        ):
            stop("Enter the registered DNS domain from your workspace.")
        console = origin(ask("Trusted Console URL from your installation operator"))
        provider = key_provider()
        print(
            "Signer:",
            "local SoftHSM2 software token" if provider == "local" else provider,
        )
        if provider == "local":
            print(
                "Back up the token store and its access credentials separately using encrypted storage."
            )
            if (
                CHANNEL == "production"
                and ask(
                    "Type APPROVED only if your custodian authorises software key custody for production"
                )
                != "APPROVED"
            ):
                stop(
                    "Setup paused. Use an approved external signer or obtain custody approval."
                )
        value = dict(
            environment=CHANNEL,
            publisher=publisher,
            domain=domain,
            console=console,
            provider=provider,
        )
    save(PROFILE, value)
    return value


def new_secret(path):
    if not path.exists():
        with tempfile.NamedTemporaryFile(mode="w", dir=path.parent) as staged:
            staged.write(secrets.token_urlsafe(32))
            staged.flush()
            os.fsync(staged.fileno())
            try:
                os.link(staged.name, path)
            except FileExistsError:
                pass
    secret = path.read_text()
    if not secret or path.stat().st_mode & 0o077:
        stop("Restore the owner-only signing credential from your protected backup.")
    return secret


def local_provider():
    import pkcs11
    from pkcs11 import Attribute as A

    module = "/usr/lib/softhsm/libsofthsm2.so"
    store = STATE / "tokens"
    store.mkdir(mode=0o700, exist_ok=True)
    for filename in ("officer.pin", "user.pin"):
        if any(store.iterdir()) and not (PRIVATE / filename).is_file():
            stop(
                "This token already exists. Restore its original PIN files before continuing."
            )
    officer = new_secret(PRIVATE / "officer.pin")
    user = new_secret(PRIVATE / "user.pin")
    config = STATE / "softhsm2.conf"
    config.write_text(
        "directories.tokendir = /workspace/tokens\nobjectstore.backend = file\nlog.level = ERROR\n"
    )
    os.environ["SOFTHSM2_CONF"] = str(config)
    lib = pkcs11.lib(module)
    tokens = [
        t for t in lib.get_tokens() if t.flags & pkcs11.TokenFlag.TOKEN_INITIALIZED
    ]
    if len(tokens) > 1 or (tokens and tokens[0].label != "opencheque-org"):
        stop(
            "Unexpected token in this publisher workspace. Check its backup and custody record."
        )
    if not tokens:
        if KEYSET.exists():
            stop("The published token is missing. Restore the original token store.")
        (slot,) = lib.get_slots(token_present=True)
        api = ctypes.CDLL(module)
        init = api.C_InitToken
        init.argtypes = [
            ctypes.c_ulong,
            ctypes.c_char_p,
            ctypes.c_ulong,
            ctypes.c_char_p,
        ]
        init.restype = ctypes.c_ulong
        pin = officer.encode()
        if init(slot.slot_id, pin, len(pin), b"opencheque-org".ljust(32)):
            stop("SoftHSM2 could not initialise the publisher token.")
    token = lib.get_token(token_label="opencheque-org")
    if not token.flags & pkcs11.TokenFlag.USER_PIN_INITIALIZED:
        with token.open(rw=True, so_pin=officer) as session:
            session.init_pin(user)
    key_id = b"organisation-ed25519"
    with token.open(rw=True, user_pin=user) as session:
        objects = list(session.get_objects({A.ID: key_id, A.TOKEN: True}))
        if not objects:
            if KEYSET.exists():
                stop(
                    "The organisation key is missing. Restore the original token and PIN files."
                )
            session.generate_keypair(
                pkcs11.KeyType.EC_EDWARDS,
                mechanism=pkcs11.Mechanism.EC_EDWARDS_KEY_PAIR_GEN,
                id=key_id,
                label="organisation-signing",
                store=True,
                capabilities=pkcs11.MechanismFlag.SIGN | pkcs11.MechanismFlag.VERIFY,
                public_template={A.EC_PARAMS: bytes.fromhex("06032b6570")},
                private_template={A.SENSITIVE: True, A.EXTRACTABLE: False},
            )
        elif len(objects) != 2:
            stop("The organisation key pair is incomplete. Restore the original token.")
    path = STATE / "local-provider.json"
    save(
        path,
        dict(
            module=module,
            token_serial=token.serial.decode(),
            key_id=key_id.hex(),
            pin_file=str(PRIVATE / "user.pin"),
        ),
    )
    return path


def setup(value):
    provider = value["provider"]
    if provider != "local" and (not PROVIDER.is_file() or key_provider() != provider):
        stop("Mount the original custodian provider directory using OC_SIGNER_DIR.")
    source = local_provider() if provider == "local" else PROVIDER
    kind = {
        "local": "pkcs11",
        "pkcs11": "pkcs11",
        "aws-kms": "cloud",
        "google-cloud-kms": "cloud",
        "openbao": "bao",
    }[provider]
    signer = STATE / "signer.json"
    save(
        signer,
        dict(
            command=sys.executable,
            args=["/kit/tools/" + kind + "-signer.py", str(source)],
        ),
    )
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "public"
        subprocess.run(
            ["oc", "admin", "init-org-key", str(signer), value["domain"], str(folder)],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        if KEYSET.exists() and load(KEYSET) != load(folder / "opencheque-keys.json"):
            stop(
                "The signer no longer matches the published organisation key. Check custody before continuing."
            )
        KEYSET.parent.mkdir(mode=0o700, exist_ok=True)
        save(KEYSET, load(folder / "opencheque-keys.json"))
        save(KEYSET.parent / "publication.json", load(folder / "publication.json"))
    return signer


def request(console, token, body=None):
    parsed = urlsplit(console)
    ca = STATE / "console-ca.pem"
    ctx = ssl.create_default_context(cafile=str(ca) if ca.is_file() else None)
    connection = http.client.HTTPSConnection(
        parsed.hostname, parsed.port or 443, context=ctx, timeout=20
    )
    try:
        payload = None if body is None else json.dumps(body).encode()
        connection.request(
            "GET" if body is None else "POST",
            "/v1/publisher-actions/current",
            payload,
            {
                "Authorization": "Bearer " + token,
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        response = connection.getresponse()
        if response.status != 200 and response.status != 201:
            reasons = {
                401: "The action expired, was replaced, or your Console session ended. Download a fresh action in Studio.",
                403: "Your account cannot publish this offering. Check your Console publisher role.",
                409: "The approval or publication changed. Refresh Studio and download the current action.",
            }
            stop(
                reasons.get(
                    response.status,
                    "The Console declined this action (HTTP "
                    + str(response.status)
                    + "). Confirm your installation and retry.",
                )
            )
        data = response.read(262145)
        if len(data) > 262144:
            stop("The Console response exceeded the action size limit.")
        return json.loads(data)
    finally:
        connection.close()


def check_action(ticket, profile):
    required = {
        "format",
        "environment",
        "publisher_id",
        "offering_id",
        "approval_revision",
        "offering_digest",
        "token",
        "expires_at",
    }
    if set(ticket) != required or ticket["format"] != "opencheque-publisher-action-v1":
        stop("Choose the action file downloaded from Claim Studio.")
    if (
        ticket["environment"] != CHANNEL
        or ticket["publisher_id"] != profile["publisher"]
        or not identifier(ticket["offering_id"])
        or type(ticket["approval_revision"]) is not int
        or ticket["approval_revision"] <= 0
        or not isinstance(ticket["offering_digest"], str)
        or not re.fullmatch("[A-Za-z0-9_-]{43}", ticket["offering_digest"])
        or not isinstance(ticket["token"], str)
        or not re.fullmatch("[A-Za-z0-9._~-]{16,2048}", ticket["token"])
        or type(ticket["expires_at"]) is not int
    ):
        stop("Action does not match this publisher, environment or supported format.")
    if ticket["expires_at"] <= time.time():
        stop("This action expired. Return to Studio and download a current action.")


def b64(raw):
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def decode(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def verified_jws(signer, offering, target):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        save(folder / "offering.json", offering)
        if target.is_file():
            compact = target.read_text().strip()
        else:
            subprocess.run(
                [
                    "oc",
                    "admin",
                    "sign",
                    str(signer),
                    "oc-offering+jwt",
                    str(folder / "offering.json"),
                    str(folder / "signed"),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            compact = (folder / "signed").read_text().strip()
        header, body, signature = compact.split(".")
        if (
            json.loads(decode(header)) != {"alg": "EdDSA", "typ": "oc-offering+jwt"}
            or json.loads(decode(body)) != offering
        ):
            stop("The signed content differs from the approved offering.")
        key = load(KEYSET)["keys"][0]
        Ed25519PublicKey.from_public_bytes(decode(key["x"])).verify(
            decode(signature), (header + "." + body).encode()
        )
        if not target.is_file():
            with tempfile.NamedTemporaryFile(
                dir=target.parent, mode="w", delete=False
            ) as out:
                out.write(compact + "\n")
                out.flush()
                os.fsync(out.fileno())
            os.replace(out.name, target)
        return compact


def summary(result, ticket):
    if (
        not isinstance(result, dict)
        or result.get("id") != ticket["offering_id"]
        or result.get("digest") != ticket["offering_digest"]
    ):
        stop(
            "The Console returned an unexpected publication result. Refresh Studio before retrying."
        )
    save(STATE / "last-publication.json", result)
    print("Console publication result:", json.dumps(result.get("state", "ACCEPTED")))
    print(
        "Open this offering in Studio to check Node registration and canary readiness before a consumer opens a case."
    )


def publish(profile):
    if not KEYSET.is_file():
        stop("Run publisher setup to prepare the signing identity first.")
    ticket = load(Path("/action.json"))
    check_action(ticket, profile)
    current = request(profile["console"], ticket["token"])
    for key in (
        "environment",
        "publisher_id",
        "offering_id",
        "approval_revision",
        "offering_digest",
    ):
        if current.get(key) != ticket[key]:
            stop(
                "The current Console approval differs from the downloaded action. Download a fresh action."
            )
    if current.get("state") == "SUBMITTED":
        summary(current["result"], ticket)
        return
    if (
        current.get("state") != "READY"
        or current.get("signing_type") != "oc-offering+jwt"
    ):
        stop("This offering is not ready for signing. Refresh Claim Studio.")
    import cbor2

    offering = current["offering"]
    if (
        offering.get("publisher_id") != profile["publisher"]
        or offering.get("id") != ticket["offering_id"]
        or b64(hashlib.sha256(cbor2.dumps(offering, canonical=True)).digest())
        != ticket["offering_digest"]
    ):
        stop("The returned offering does not match the approved digest and publisher.")
    print("Review the approved offering from", profile["console"])
    print(
        json.dumps(
            {
                k: offering.get(k)
                for k in (
                    "id",
                    "publisher_id",
                    "claim",
                    "price_minor",
                    "currency",
                    "purposes",
                    "outputs",
                )
            },
            indent=2,
        )
    )
    print("Approval revision:", ticket["approval_revision"], " Environment:", CHANNEL)
    print("Approved digest:", ticket["offering_digest"])
    answer = ask(
        "Type PUBLISH to sign exactly this revision, DETAILS to review all terms, or Enter to cancel"
    )
    if answer == "DETAILS":
        print(json.dumps(offering, indent=2))
        answer = ask("Type PUBLISH to sign this revision")
    if answer != "PUBLISH":
        print("Cancelled. You can resume with a current Studio action.")
        return
    approved = STATE / "approved"
    approved.mkdir(exist_ok=True)
    compact = verified_jws(
        setup(profile), offering, approved / (ticket["offering_digest"] + ".jws")
    )
    result = request(profile["console"], ticket["token"], {"manifest": compact})
    summary(result, ticket)


def main():
    command = sys.argv[1]
    os.umask(0o077)
    with (STATE / ".lock").open("a+b") as lock:
        try:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            stop(
                "This workspace is already running a setup or signature. Retry when it completes."
            )
        if command in ("status", "sign") and not PROFILE.is_file():
            stop("Run ./opencheque publisher first to create this workspace.")
        initial = not PROFILE.exists()
        value = profile(command == "practice")
        if command == "setup":
            install_console_ca(value["console"], initial=initial)
        if command == "sign":
            publish(value)
        elif command == "status":
            print(json.dumps(value, indent=2))
            print("Public key ready:", KEYSET.exists())
            if (STATE / "last-publication.json").exists():
                print(
                    "Last saved response:",
                    json.dumps(load(STATE / "last-publication.json")),
                )
        else:
            signer = setup(value)
            publication = load(KEYSET.parent / "publication.json")
            if command == "practice":
                sample = Path("/kit/examples/publisher/occupancy")
                lint = subprocess.run(
                    ["oc", "claim", "lint", "--draft", str(sample / "draft.json")],
                    check=True,
                    stdout=subprocess.PIPE,
                    text=True,
                )
                simulation = subprocess.run(
                    [
                        "oc",
                        "claim",
                        "simulate",
                        str(sample / "draft.json"),
                        str(sample / "vectors.json"),
                    ],
                    check=True,
                    stdout=subprocess.PIPE,
                    text=True,
                )
                if (
                    not json.loads(lint.stdout)["valid"]
                    or not json.loads(simulation.stdout)["passed"]
                ):
                    stop("The example offering failed its claim or simulation checks.")
                example = load(sample / "draft.json")["offering"]
                verified_jws(signer, example, STATE / "practice-offering.jws")
                print(
                    "Practice complete: your local token signed the sample offering and its public key verified the signature."
                )
                print(
                    "This rehearsal uses its own workspace. Run ./opencheque publisher to connect to your organisation."
                )
            else:
                print(
                    "Send the public key file and the following public records to your domain administrator:"
                )
                print(
                    json.dumps({k: publication[k] for k in ("https", "dns")}, indent=2)
                )
                print(
                    "In Settings → Onboarding verify the organisation key. In Claim Studio approve the offering and download its action file."
                )
                print(
                    "Run ./opencheque publisher sign /path/to/the-downloaded-action.json to publish."
                )


if __name__ == "__main__":
    try:
        main()
    except CustomerError as error:
        print("OpenCheque:", str(error), file=sys.stderr)
        sys.exit(1)
    except (ValueError, KeyError, TypeError):
        print(
            "OpenCheque: invalid workspace, provider configuration or approval file. Check the input and try again.",
            file=sys.stderr,
        )
        sys.exit(1)
    except ssl.SSLCertVerificationError:
        print(
            "OpenCheque: the Console TLS certificate could not be verified. Confirm its hostname and issuing CA with your operator.",
            file=sys.stderr,
        )
        sys.exit(1)
    except InvalidSignature:
        print(
            "OpenCheque: the returned signature does not match your organisation key.",
            file=sys.stderr,
        )
        sys.exit(1)
    except subprocess.CalledProcessError:
        print(
            "OpenCheque: the signing operation failed. Check the provider configuration and credential mounts.",
            file=sys.stderr,
        )
        sys.exit(1)
    except (OSError, http.client.HTTPException):
        print(
            "OpenCheque: the requested file or Console service could not be reached. Check the path, permissions and network route; retry the same action.",
            file=sys.stderr,
        )
        sys.exit(1)
    except Exception:
        print(
            "OpenCheque: the signing provider or cryptographic verification refused this operation. Check the token and provider configuration.",
            file=sys.stderr,
        )
        sys.exit(1)
