# Going live, wallet usage and offline receipts

## Consumer go-live

GET /v1/orgs/{org}/go-live derives production environment, verified domain, KYB, exact current agreements, declared purposes, funded USD wallet, registered Gateway key, six passed sandbox scenarios and active country. The console exposes each reason and corresponding section. An operator must resolve deployment/country failures; tenant users cannot toggle them.

ADMIN POST /go-live/gateway/challenge takes public_key and returns a five-minute signed challenge and public claims. Sign those exact claims with the Gateway's external signer:

~~~sh
oc admin sign gateway-signer.json oc-go-live-gateway+jwt gateway-challenge.json gateway-proof.jws
~~~

Upload the proof through the Console, or POST /go-live/gateway with expected_revision, challenge and proof. Private keys remain in the external signer. Registering a different key invalidates acceptance evidence for the old key.

The acceptance runner signs oc-go-live-scenarios+jwt with organisation_id, gateway_public_key, environment=sandbox, issued_at, expires_at (at most 30 days), synthetic and exactly six boolean checks: consent_approved, consent_declined, consent_expired, exact_retry, insufficient_funds, receipt_verified. Configure its public key in platform.go_live_check_keys. POST /go-live/scenarios accepts expected_revision and proof. These are runner attestations, not browser-reported booleans. Synthetic beneficiary records are normal test inputs; synthetic=true identifies mocked acceptance/provider evidence that cannot unlock production. The runner must attest real end-to-end execution and preserve its test evidence. Removing a trusted runner key immediately invalidates its report. Country-check signatures are also rechecked against current deployment trust.

Bank/card funding in production requires verified onboarding, current agreements and country activation before creating a payment request. Full credential readiness additionally requires funding, preventing a circular funding prerequisite.

## Wallets and usage

POST /v1/orgs/{org}/card-checkouts takes idem, environment and amount_minor. The configured payments adapter receives /funding/card-checkout and returns a provider reference, HTTPS hosted_url on its configured origin, expiry and explicit synthetic status. Opencheque never renders card-entry fields.

POST /v1/providers/payments/card-settlements verifies oc-card-checkout-settled+jwt. Bank proofs use their separate existing type/endpoint. A browser return is not settlement evidence. Exact retries retain the original credit, including after restart; changed inputs, method mismatch and duplicate settlement do not add funds.

GET /v1/orgs/{org}/usage/publisher and /usage/consumer support from/to UTC Unix seconds, offering, program, client, actor, sponsor and format=json|csv. The maximum interval is 31 days and 10,000 aggregate rows; larger reports require narrower filters. Client identifies the API client; actor filters the actor type. Results additionally include actor_client_id, purpose, outcome and programme membership. Programme membership is a set on one verification row, not duplicated charges. CSV and screen use the same query/filter result.

Amounts and counts are decimal strings in JSON so browser clients retain exact integers. Amounts come from committed ledger postings at capture time, including consent fees; funding is not verification spend. Older rows retain unknown dimensions/latency rather than inventing them. No contacts, answer outputs, notice text or signed receipt content enter usage reports. CSV quotes fields and neutralises spreadsheet formula prefixes.

## Offline receipt evidence

GET /v1/receipts/{id}/evidence applies the same actor ownership as receipt retrieval and returns the provider receipt, publisher-root-signed registration and Switchboard-signed release-log inclusion checkpoint. Legacy receipts without a bundle return RELEASE_EVIDENCE_REQUIRED. Gateway receipt storage retains the existing process-lifetime limitation; applications needing durable offline evidence must export and securely retain the bundle before a Gateway restart.

A publisher registration declares release_manifest_digest, the verified release manifest SHA-256 digest. Production publisher startup requires it to match configuration. Switchboard appends registration/release declarations to an immutable hash-linked log and signs each entry checkpoint. The verifier checks answer signature/hash, registration root and lifetime at issuance, node/offering/source identity, environment, trusted release allowlist and signed inclusion identity/hash.

This is STANDARD evidence of a logged publisher declaration. It does not prove the executing binary, TEE attestation or global public-log consistency. Obtain the release digest from the independently verified signed release installation; never trust a digest solely because the bundle contains it. Do not derive trusted roots from the submitted bundle.

~~~python
from opencheque import verify_receipt
result = verify_receipt(bundle, receipt_id,
    publisher_root=publisher_root, log_root=switchboard_root,
    environment="production", trusted_releases=[verified_release_digest])
assert result["status"] == "VALID"
~~~

~~~typescript
import {verifyReceipt} from "@opencheque/gateway/receipts";
const result = await verifyReceipt(bundle, receiptId, {
  publisherRoot, logRoot, environment: "production",
  trustedReleases: [verifiedReleaseDigest]
});
~~~

Both helpers run the installed trusted oc receipt verify-bundle command without a shell, with bounded input/output and timeout. The TypeScript helper is a Node entry point; browser SDK imports stay separate. The CLI accepts a JSON request on stdin. Unknown releases, different roots, altered signatures and modified log entries fail verification.
