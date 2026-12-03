#!/usr/bin/env python3
"""Request a consented answer and verify its receipt on the consumer backend."""

import argparse
import base64
import fcntl
import getpass
import json
import os
import re
import sys
import tempfile
import uuid
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit

from opencheque import GatewayClient, models, verify_receipt
from opencheque.errors import GatewayError

KIT = Path(__file__).resolve().parents[1]
STATE = Path("/state")
ACCESS = Path("/access")


class Stop(Exception):
    """Display an actionable message without leaking request details."""


def load(path):
    with path.open("rb") as stream:
        data = stream.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024:
        raise Stop("The file is too large. Ask for your original handoff.")
    return json.loads(data)


def save(path, value):
    fd, tmp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w") as stream:
            json.dump(value, stream, separators=(",", ":"), allow_nan=False)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
        directory = os.open(path.parent, os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        Path(tmp).unlink(missing_ok=True)


def ask(label):
    value = input(label + " ").strip()
    if not value:
        raise Stop("Nothing selected. Your previous progress is saved.")
    return value


def root(value):
    if not isinstance(value, str) or not re.fullmatch("[A-Za-z0-9_-]{43}", value):
        raise Stop(
            "The receipt policy needs an Ed25519 public root from your administrator."
        )
    if (
        base64.urlsafe_b64encode(base64.urlsafe_b64decode(value + "="))
        .decode()
        .rstrip("=")
        != value
    ):
        raise Stop("Check the encoding of the public root.")
    return value


def connection(data, channel):
    if (
        data["format"] != "opencheque-consumer-access-v1"
        or data["environment"] != channel
    ):
        raise Stop(
            "Select the access file for the same environment as your Consumer workspace."
        )
    url = urlsplit(data["gateway_origin"])
    if (
        url.scheme != "https"
        or not url.hostname
        or url.username
        or url.password
        or url.path not in ("", "/")
        or url.query
        or url.fragment
    ):
        raise Stop("The access file must specify your private Gateway HTTPS origin.")
    root(data["log_root"])
    if not data["publishers"]:
        raise Stop(
            "Ask your Gateway administrator to approve a publisher for receipt verification."
        )
    for item in data["publishers"].values():
        root(item["root"])
        if not item["releases"] or not all(
            re.fullmatch("sha256:[0-9a-f]{64}", d) for d in item["releases"]
        ):
            raise Stop(
                "Obtain the approved publisher release-manifest digest from your installation."
            )
    return [channel, data["organisation_id"], data["gateway_origin"].rstrip("/")]


def prepare(channel):
    path = STATE / "connection.json"
    if path.exists():
        raise Stop("An access profile already exists here. Choose a new directory.")
    data = {
        "format": "opencheque-consumer-access-v1",
        "environment": channel,
        "organisation_id": ask("Consumer organisation ID from the Console:"),
        "gateway_origin": ask(
            "Private Gateway HTTPS origin from the deployment record:"
        ),
        "log_root": root(ask("Trusted release-log public root:")),
        "publishers": {},
    }
    while True:
        pub = ask("Approved publisher organisation ID:")
        data["publishers"][pub] = {
            "root": root(ask("Independently confirmed publisher public root:")),
            "releases": [
                ask("Approved publisher release-manifest digest (sha256:...):")
            ],
        }
        if input("Add another publisher? [y/N] ").strip().lower() != "y":
            break
    connection(data, channel)
    save(path, data)
    print("Consumer access prepared. Keep the directory on the authorised backend.")


def checked(bundle, receipt, publisher, offering, trust, log_root, channel):
    verdict = verify_receipt(
        bundle,
        receipt,
        publisher_root=trust["root"],
        log_root=log_root,
        environment=channel,
        trusted_releases=trust["releases"],
    )
    if verdict["status"] != "VALID":
        raise Stop(
            "Receipt verification failed. Keep the evidence for your Gateway administrator."
        )
    encoded = bundle["receipt"].split(".")[1]
    answer = json.loads(base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4)))
    if (
        bundle["inclusion"]["entry"]["publisher_id"] != publisher
        or answer["offering_id"] != offering
    ):
        raise Stop("The signed answer belongs to another publisher or offering.")
    return answer["outputs"]


def sample():
    folder = KIT / "examples/consumer/offline-receipt"
    e = load(folder / "expected.json")
    outputs = checked(
        load(folder / "evidence.json"),
        e["receipt_id"],
        e["publisher"],
        e["offering"],
        {"root": e["publisher_root"], "releases": [e["release_digest"]]},
        e["log_root"],
        e["environment"],
    )
    print(
        "Practice receipt verified. This offline example sent no invitation and used no funds."
    )
    print(json.dumps(outputs))


def price(minor):
    return f"USD {Decimal(minor) / 100:.2f}"


def offerings(gateway, access):
    catalog = gateway.list_offerings()
    if catalog.environment != access["environment"]:
        raise Stop(
            "The Gateway returned a different environment from the one you selected."
        )
    return [
        i
        for i in catalog.offerings
        if i.eligible
        and i.currency == "USD"
        and i.publisher_id in access["publishers"]
        and i.eligible_purposes
    ]


def select(items, describe):
    if not items:
        raise Stop(
            "No eligible trusted offering is available. Check your purpose, buyer eligibility and publisher admission in the Console."
        )
    for index, item in enumerate(items, 1):
        print(f"  {index}. {describe(item)}")
    if len(items) == 1:
        return items[0]
    choice = ask("Enter the number:")
    if (
        not choice.isascii()
        or not choice.isdigit()
        or not 1 <= int(choice) <= len(items)
    ):
        raise Stop("Choose one of the listed numbers.")
    return items[int(choice) - 1]


def begin(gateway, access, identity):
    print("Choose the answer your organisation needs.")
    item = select(
        offerings(gateway, access),
        lambda i: f"{i.claim} · {i.publisher_id} · {i.id} · {price(i.price_minor)}",
    )
    print("Choose why you need this answer.")
    purpose = select(item.eligible_purposes, str)
    subject = getpass.getpass(
        "Subject reference from your own application (hidden): "
    ).strip()
    if not subject:
        raise Stop("A subject reference from your authorised backend is required.")
    print(
        f"Request {item.claim} from {item.publisher_id} for {purpose}. An answered request can cost {price(item.price_minor)}."
    )
    if input("Type SEND to request the beneficiary’s consent: ").strip() != "SEND":
        raise Stop("Request cancelled before opening a case.")
    case = {
        "connection": identity,
        "publisher": item.publisher_id,
        "offering": item.id,
        "purpose": purpose,
        "price_minor": item.price_minor,
        "idem": str(uuid.uuid4()),
        "stage": "opening",
    }
    save(STATE / "current.json", case)
    try:
        opened = gateway.open_case(
            models.OpenCase(
                publisher_id=item.publisher_id,
                offering_ids=[item.id],
                purpose=purpose,
                subject_ref=subject,
                locale="en",
                hosted_consent=True,
            )
        )
    except GatewayError as error:
        if 400 <= error.status < 500:
            case["stage"] = "refused"
            save(STATE / "current.json", case)
        raise
    case.update(case_id=opened.case_id, stage="opened")
    save(STATE / "current.json", case)
    return case


def resume(gw, access, case):
    journal = STATE / "current.json"
    if case["stage"] == "opening":
        raise Stop(
            "The Gateway may have opened the case before the response arrived. Ask your administrator to reconcile the original request before creating another."
        )
    if case["stage"] == "inviting":
        status = gw.get_consent_status(case["case_id"]).status
        if status in ("OPEN", "AWAITING_PROVIDER"):
            raise Stop(
                "Invitation delivery was interrupted. Ask your Gateway administrator to check delivery before resending."
            )
        case["stage"] = "waiting"
        save(journal, case)
    if case["stage"] == "opened":
        case["stage"] = "inviting"
        save(journal, case)
        gw.request_consent(case["case_id"], models.SelectConsent(deselected=[]))
        case["stage"] = "waiting"
        save(journal, case)
    if case["stage"] == "waiting":
        status = gw.get_consent_status(case["case_id"]).status
        if status != "APPROVED":
            if status in ("DECLINED", "EXPIRED", "CANCELLED", "REVOKED"):
                case["stage"] = "closed"
                save(journal, case)
            print(f"Case {case['case_id']} · {status}.")
            if case["stage"] == "waiting":
                print(
                    "The beneficiary decides using their private invitation. Choose Resume after they respond."
                )
            return
        current = next(
            (
                i
                for i in offerings(gw, access)
                if i.id == case["offering"]
                and i.publisher_id == case["publisher"]
                and case["purpose"] in i.eligible_purposes
            ),
            None,
        )
        if current is None or current.price_minor != case["price_minor"]:
            raise Stop(
                "The offering or price changed. Review the case before verification."
            )
        case["stage"] = "verifying"
        save(journal, case)
    if case["stage"] == "verifying":
        result = gw.verify_program(
            models.VerifyReference(case_id=case["case_id"], idem=case["idem"])
        ).to_dict()
        if (
            result["case_id"] != case["case_id"]
            or result["publisher_id"] != case["publisher"]
        ):
            raise Stop("The Gateway response did not match this case.")
        if (
            not result["items"]
            and result.get("unavailable_items")
            and result["charged_minor"] == 0
        ):
            case["stage"] = "closed"
            save(journal, case)
            print("The publisher could not supply an answer. Gateway charge: USD 0.00.")
            return
        if (
            len(result["items"]) != 1
            or result["items"][0]["offering_id"] != case["offering"]
        ):
            raise Stop(
                "The Gateway returned an unexpected set of answers. Reconcile the original request."
            )
        case.update(
            stage="evidence",
            receipt_id=result["items"][0]["receipt_id"],
            charged_minor=result["charged_minor"],
        )
        save(journal, case)
    if case["stage"] in ("evidence", "complete"):
        receipt = case["receipt_id"]
        if not re.fullmatch("[A-Za-z0-9_-]{43}", receipt):
            raise Stop("The receipt identifier is invalid.")
        evidence = STATE / ("receipt-" + receipt + ".json")
        if not evidence.exists():
            save(evidence, gw.get_receipt_evidence(receipt).to_dict())
        outputs = checked(
            load(evidence),
            receipt,
            case["publisher"],
            case["offering"],
            access["publishers"][case["publisher"]],
            access["log_root"],
            access["environment"],
        )
        case["stage"] = "complete"
        save(journal, case)
        print(
            f"Verified answer from {case['publisher']} · {case['offering']}. Gateway charge: {price(case['charged_minor'])}."
        )
        print(json.dumps(outputs))
        print(
            f"Receipt {receipt}. Evidence saved in {evidence.name} in your private consumer profile."
        )
    elif case["stage"] in ("closed", "refused"):
        print("This case is closed. Choose Start to make a new request.")


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=("sample", "connect", "start", "resume", "prepare-access")
    )
    parser.add_argument("--channel", required=True, choices=("sandbox", "production"))
    args = parser.parse_args()
    if args.action == "sample":
        sample()
        return
    with (STATE / ".lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Stop("Another session is using this profile. Return to that session.")
        if args.action == "prepare-access":
            prepare(args.channel)
            return
        access = load(ACCESS / "connection.json")
        identity = connection(access, args.channel)
        workspace = load(ACCESS / "workspace.json")
        if (
            workspace.get("format") != "opencheque-workspace-v1"
            or workspace.get("role") != "consumer"
            or workspace.get("environment") != args.channel
            or workspace.get("organisation_id") != access["organisation_id"]
        ):
            raise Stop(
                "Choose the Consumer workspace download for this Gateway, account and environment."
            )
        fingerprint = os.environ.get("OC_WORKSPACE_RELEASE_PIN", "")
        if (
            not re.fullmatch("[0-9a-f]{64}", fingerprint)
            or workspace.get("release_signing_key_sha256") != fingerprint
        ):
            raise Stop(
                "The workspace release key does not match the verified package. Check the Console and environment."
            )
        token = (ACCESS / "gateway.token").read_text().strip()
        with GatewayClient(
            access["gateway_origin"], token, ca_bundle=str(ACCESS / "gateway-ca.pem")
        ) as gw:
            if args.action == "connect":
                available = offerings(gw, access)
                print(
                    f"Connected to {identity[1]} in {args.channel}. Eligible trusted offerings: {len(available)}."
                )
                return
            journal = STATE / "current.json"
            case = load(journal) if journal.exists() else None
            if case and case["connection"] != identity:
                raise Stop(
                    "Restore the original Gateway for this case or select a new consumer profile."
                )
            if args.action == "start":
                if case and case["stage"] not in ("complete", "closed", "refused"):
                    raise Stop(
                        "A case is already in progress. Choose Resume to continue."
                    )
                if case:
                    save(STATE / ("case-" + case["idem"] + ".json"), case)
                case = begin(gw, access, identity)
            if not case:
                raise Stop("Choose Start to request your first answer.")
            try:
                resume(gw, access, case)
            except GatewayError as error:
                if error.code == "CASE_EXPIRED" and case["stage"] in (
                    "opened",
                    "inviting",
                    "waiting",
                ):
                    case["stage"] = "closed"
                    save(journal, case)
                    print(
                        f"Case {case['case_id']} expired. Choose Start if you need a new request."
                    )
                    return
                raise


if __name__ == "__main__":
    try:
        main()
    except GatewayError as e:
        print(f"{e.meaning} ({e.code}). {e.retry_hint}", file=sys.stderr)
        sys.exit(1)
    except (ValueError, OSError, KeyError, TypeError):
        print(
            "Could not read the access files or verify the response. Check the supplied files and Gateway status with your administrator.",
            file=sys.stderr,
        )
        sys.exit(1)
    except (Stop, EOFError, KeyboardInterrupt) as e:
        print(str(e) or "Stopped. Saved progress is retained.", file=sys.stderr)
        sys.exit(1)
