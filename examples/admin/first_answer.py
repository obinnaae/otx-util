"""Run on the consumer backend with its private Gateway credential and trusted CA."""

import argparse
import base64
import json
import os
from pathlib import Path

from opencheque import GatewayClient, models, verify_receipt


def require_settings(*names):
    missing = [name for name in names if not os.environ.get(name)]
    if missing:
        raise SystemExit("Set the following before running this command: " + ", ".join(missing))


def checked_answer(args):
    require_settings("PUBLISHER_ROOT", "SWITCHBOARD_LOG_ROOT", "OC_ENVIRONMENT", "RELEASE_DIGEST")
    try:
        bundle = json.loads(args.bundle.read_text())
    except (OSError, UnicodeError, json.JSONDecodeError):
        raise SystemExit("Choose a readable JSON bundle exported by the evidence command.") from None
    verdict = verify_receipt(
        bundle,
        args.receipt_id,
        publisher_root=os.environ["PUBLISHER_ROOT"],
        log_root=os.environ["SWITCHBOARD_LOG_ROOT"],
        environment=os.environ["OC_ENVIRONMENT"],
        trusted_releases=[os.environ["RELEASE_DIGEST"]],
    )
    if verdict["status"] != "VALID":
        raise SystemExit("Receipt verification failed: " + verdict["status"])
    # Read the exact signed payload that the shared verifier just authenticated.
    payload = bundle["receipt"].split(".")[1]
    answer = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
    if (
        bundle["inclusion"]["entry"]["publisher_id"] != args.publisher
        or answer["offering_id"] != args.offering
    ):
        raise SystemExit("Receipt does not match the expected publisher and offering")
    return {
        "status": "VALID",
        "receipt_id": args.receipt_id,
        "offering_id": answer["offering_id"],
        "outputs": answer["outputs"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("catalogue")
    new = commands.add_parser("open")
    new.add_argument("--publisher", required=True)
    new.add_argument("--offering", required=True)
    new.add_argument("--purpose", required=True)
    new.add_argument("--subject-ref", required=True)
    new.add_argument("--locale", default="en")
    for name in ("invite", "status", "verify", "evidence"):
        command = commands.add_parser(name)
        if name == "evidence":
            command.add_argument("receipt_id")
        else:
            command.add_argument("case_id")
        if name == "verify":
            command.add_argument("--idem", required=True)
    check = commands.add_parser(
        "check", help="Verify saved evidence offline and read the signed answer"
    )
    check.add_argument("--bundle", type=Path, required=True)
    check.add_argument("--receipt-id", required=True)
    check.add_argument("--publisher", required=True)
    check.add_argument("--offering", required=True)
    args = parser.parse_args()
    if args.action == "check":
        try:
            answer = checked_answer(args)
        except FileNotFoundError:
            raise SystemExit("Install the verified oc executable and add it to PATH.") from None
        except ValueError:
            raise SystemExit("The receipt verifier rejected the evidence. Check the bundle and trusted inputs.") from None
        print(json.dumps(answer))
        return
    require_settings("OC_GATEWAY_URL", "OC_GATEWAY_TOKEN_FILE", "OC_GATEWAY_CA")
    try:
        token = Path(os.environ["OC_GATEWAY_TOKEN_FILE"]).read_text().strip()
    except (OSError, UnicodeError):
        raise SystemExit("Set OC_GATEWAY_TOKEN_FILE to the readable application-token file on your backend.") from None
    with GatewayClient(
        os.environ["OC_GATEWAY_URL"], token, ca_bundle=os.environ["OC_GATEWAY_CA"]
    ) as gateway:
        if args.action == "catalogue":
            result = gateway.list_offerings()
        elif args.action == "open":
            result = gateway.open_case(
                models.OpenCase(
                    publisher_id=args.publisher,
                    offering_ids=[args.offering],
                    purpose=args.purpose,
                    subject_ref=args.subject_ref,
                    locale=args.locale,
                    hosted_consent=True,
                )
            )
            print(result.case_id)
            return
        elif args.action == "invite":
            result = gateway.request_consent(args.case_id, models.SelectConsent(deselected=[]))
            print(result.status)
            return
        elif args.action == "status":
            print(gateway.get_consent_status(args.case_id).status)
            return
        elif args.action == "verify":
            result = gateway.verify_program(
                models.VerifyReference(case_id=args.case_id, idem=args.idem)
            )
        else:
            result = gateway.get_receipt_evidence(args.receipt_id)
        print(json.dumps(result.to_dict()))


if __name__ == "__main__":
    main()
