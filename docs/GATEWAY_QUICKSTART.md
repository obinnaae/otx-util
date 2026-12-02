# Gateway quickstart

Use the verified customer runtime and SDK to complete one consented answer through your own Gateway.

## Prerequisites

Use a sandbox consumer organisation with test credits, an active API client, a running consumer-owned Gateway, its trusted CA, and a vault subject reference for a synthetic beneficiary. Choose an available publisher and purpose from the catalogue. The publisher must have a valid registration, installed offering, current canary admission and working consent delivery. Confirm the consumer's class, jurisdiction and purpose are eligible.

Keep the application-to-Gateway credential on your backend. The Gateway uses a separate OAuth client for its calls to the exchange. Mount each credential and the trusted CA from your organisation’s secret provider. Give the browser only the case data and hosted consent controls it needs.

## Install and read the catalogue

From the customer kit directory on your application development machine, install the SDK you plan to use.

    python3 -m venv "$HOME/oc-gateway-venv"
    "$HOME/oc-gateway-venv/bin/python" -m pip install ./sdk/python

Or build and install the TypeScript package:

    npm --prefix sdk/typescript ci
    (cd sdk/typescript && npm pack)
    npm install ./sdk/typescript/opencheque-gateway-0.1.0.tgz

These commands install local artifacts; the packages are not published to public registries. Package consumers should use their internal artifact registry and lock dependencies. Use Node.js 22 or newer and Python 3.11 or newer.

Set `OC_GATEWAY_URL` to your Gateway HTTPS origin, `OC_GATEWAY_TOKEN_FILE` to your protected app-token file and `OC_GATEWAY_CA` to the CA bundle trusted for that origin. For Node.js with a private CA, set `NODE_EXTRA_CA_CERTS="$OC_GATEWAY_CA"` before launching the process.

Python, on your authenticated application backend:

    import os
    from pathlib import Path
    from opencheque import GatewayClient, models

    gateway = GatewayClient(
        os.environ["OC_GATEWAY_URL"],
        Path(os.environ["OC_GATEWAY_TOKEN_FILE"]).read_text().strip(),
        ca_bundle=os.environ["OC_GATEWAY_CA"],
    )
    offerings = gateway.list_offerings()

TypeScript (server only; use platform trust or NODE_EXTRA_CA_CERTS for the private CA):

    import {readFileSync} from "node:fs";
    import {GatewayClient} from "@opencheque/gateway";

    const {OC_GATEWAY_URL, OC_GATEWAY_TOKEN_FILE} = process.env;
    if (!OC_GATEWAY_URL || !OC_GATEWAY_TOKEN_FILE) throw new Error("Set the Gateway origin and token file");
    const gateway = new GatewayClient({
      baseUrl: OC_GATEWAY_URL,
      token: readFileSync(OC_GATEWAY_TOKEN_FILE, "utf8").trim(),
    });
    const catalogue = await gateway.listOfferings();

Select an eligible offering and its permitted purpose. No catalogue entry proves that the beneficiary exists.

## Open the case and obtain human consent

Python:

    case = gateway.open_case(models.OpenCase(
        subject_ref=authorised_subject_reference,
        publisher_id=selected_publisher,
        offering_ids=selected_offerings,
        optional_offering_ids=optional_offerings,
        purpose=permitted_purpose,
        locale="en",
        hosted_consent=True,
    ))
    pending = gateway.request_consent(
        case.case_id, models.SelectConsent(deselected=[])
    )

Opencheque sends a private invitation to the beneficiary’s registered contact. They can open it in their browser or in a top-level HTTPS WebView. On that page they review the requester, purpose and checks, remove optional checks, and approve with a code or decline. The invitation and the code stay with the beneficiary. [Hosted consent contract](SIGNED_CONSENT_FLOWS.md)

Bind each case to the authenticated user on your backend. When the user returns, read the decision with the same authorised backend and proceed to verification only after approval.

    decision = gateway.get_consent_status(case.case_id)
    if decision.status == "APPROVED":
        show_continue_action()

TypeScript uses `openCase`, `requestConsent` and `getConsentStatus` with the same case fields. Existing integrations that collect codes through their own interface can continue to use the [embedded consent component](CONSENT_COMPONENT.md).

## Verify once and retain receipts

Persist a unique idempotency key with the application's operation **before** forwarding:

    result = gateway.verify_program(models.VerifyReference(
        case_id=case.case_id, idem=persisted_verification_key
    ))
    for item in result.items:
        if item.status == "ANSWERED":
            retain_receipt_for_authorised_user(item.receipt_id, item.receipt)
        else:
            record_unavailable(item.offering_id, item.error)

TypeScript: await gateway.verifyProgram({case_id: case.case_id, idem: persistedVerificationKey}).

The Gateway verifies signed answers and their request/consent/offering bindings before returning them. UNAVAILABLE items are unbilled; answered siblings retain their independent receipts and charges. A negative answer is still a valid billable answer. charged_minor reports the verification charge; an earlier confirmed consent message can have its separate flat session fee.

Preserve the exact key after a timeout or lost response and reconcile the original operation. Neither SDK retries automatically. Creating a fresh key can create a different operation or conflict with consumed consent.

Optional offline signature check using the shared Rust cryptography:

    oc receipt verify trusted-node-public-key.txt answer-receipt.jws expected-receipt-id

Supply the Node key from independently validated registration evidence and the receipt identifier retained with the original result. This command verifies the receipt hash, JWS type and Node signature and prints binding metadata without answer outputs. It does **not** independently establish registration validity, release-log inclusion, freshness or billing; full offline evidence-bundle validation remains the separate scope.

## Errors and wallet evidence

Confirm the capture in the sandbox wallet ledger. Use an isolated test case with exhausted funds/caps to observe 402 INSUFFICIENT_FUNDS or 429 SPEND_CAP_REACHED. Neither refusal should contact a publisher or messaging provider. Never empty a shared team's wallet to run this check.

Catch GatewayError (or a specific generated subclass), inspect its code, status, billing and retry hint, and present a suitable human message. Do not display raw upstream payloads. See [GATEWAY_ERRORS.md](GATEWAY_ERRORS.md). Unknown transport/protocol outcomes have UNKNOWN billing; a refusal's NOT_CAPTURED does not reverse a previously confirmed consent-session fee.

Close Python clients or use their sync/async context managers. Requests enforce HTTPS, schema validation, finite timeouts, a 256 KiB response limit and no redirects. Python's timeout bounds each network operation and checks elapsed time between response chunks; TypeScript uses an abort deadline.
