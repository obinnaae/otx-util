# Gateway error contract

The canonical contract is `api/gateway-errors.json`. This document
and Python/TypeScript error classes are generated together. `error` is the stable
machine code; `details` is optional structured context. `billing` and
`retry_hint` are additive response fields. Clients preserve unknown codes in the
typed `GatewayError` base class and conservatively classify their billing as
UNKNOWN. HTTP status/code mismatches also remain UNKNOWN.

`NOT_CAPTURED` means no verification capture for this refused call. It never
refunds earlier successful calls or an already-confirmed consent fee. Gateway
402/429 refusals occur before publisher execution; no new provider message or
verification capture is caused by that refused invocation. An earlier request
using the same case may already have sent a consent message.

`UNKNOWN` means a submitted operation may already have completed or captured.
Never generate a fresh verification idempotency key merely because a connection
failed. Reconcile the wallet's ticket/session references and retry the original
case with its exact key. SDK transport failures must not imply a zero bill.

HTTP 200 program results can contain both ANSWERED and UNAVAILABLE items.
Each answered item has its own signed receipt and capture; unavailable items
have no capture. SDKs return the whole program result and expose
`error_for_item` / `errorForItem` for typed inspection without discarding
successful siblings. Ordinary negative claim outputs are valid, billable answers.

A consent start refused after session creation retains its refusal on retry.
After correcting funds or limits, open a fresh case. Human code failures should
require a new human action. `BUDGET_EXHAUSTED` means the publisher's rolling 24-hour contact budget for this consumer and claim family has been reached. The Switchboard withholds the answer and releases the reservation.

Framework JSON, route, method, size and media-type errors are normalized at the
Gateway without reflecting submitted JSON. REST responses use `Cache-Control:
no-store`. The MCP JSON-RPC error envelope remains independent.

| Code | HTTP status | Verification billing | Meaning | Retry hint |
| --- | --- | --- | --- | --- |
| `ACTOR_INVALID` | 403 | NOT_CAPTURED | This actor cannot perform the requested human or agent operation. | Use the authorised human flow; never expose a code or hosted capability to an agent. |
| `AGENT_SPONSOR_INVALID` | 403 | NOT_CAPTURED | This actor cannot perform the requested human or agent operation. | Use the authorised human flow; never expose a code or hosted capability to an agent. |
| `ANSWER_INVALID` | 400, 500, 502 | UNKNOWN | A transport, execution or integrity failure may follow an admitted verification. | Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key. |
| `AUTHORIZATION_INVALID` | 403 | NOT_CAPTURED | The authorization is stale or does not match this case. | Open a new request with the intended scope. |
| `BASELINE_VIOLATION` | 400, 403 | NOT_CAPTURED | The request conflicts with published consent, purpose or regime policy. | Correct the declared policy or selected offering; do not retry unchanged. |
| `BUDGET_EXHAUSTED` | 429 | NOT_CAPTURED | The publisher contact budget for this consumer and claim family has been reached. | Wait for the rolling 24-hour window. |
| `BUDGET_PROOF_INVALID` | 502 | NOT_CAPTURED | The publisher could not establish its privacy budget proof. | Ask the publisher to check its mounted budget key and node configuration. |
| `CASE_EXPIRED` | 410 | NOT_CAPTURED | The case's 30-minute lifetime has elapsed. | Create a fresh case with new consent; reconcile any previously submitted operation first. |
| `CASE_LIMIT` | 429 | NOT_CAPTURED | A bounded admission or concurrency limit refused this request. | Back off with jitter and retry later; keep the original operation key. |
| `CASE_NOT_AUTHORISED` | 403 | NOT_CAPTURED | This actor cannot perform the requested human or agent operation. | Use the authorised human flow; never expose a code or hosted capability to an agent. |
| `CASE_NOT_FOUND` | 404 | NOT_CAPTURED | The requested vault reference or scoped resource is not available. | Check the reference and ownership. Gateway case/receipt state is process-local in the current single-replica slice. |
| `CATALOGUE_UNAVAILABLE` | 503 | NOT_CAPTURED | A dependency was unavailable before verification forwarding. | Back off with jitter, check service health, and keep the original operation key. |
| `CLAIM_UNAVAILABLE` | 503 | NOT_CAPTURED | An offering is unavailable before forwarding, or an item returned no billable answer. | Refresh availability and retry later. An item failure requires fresh consent for a new verification; an exact retry returns the original result. |
| `CONSENT_ALREADY_USED` | 409 | NOT_CAPTURED | Consent has already been bound to a verification attempt. | Retrieve or retry the original verification with the original idempotency key; do not create a new key. |
| `CONSENT_BUSY` | 429 | NOT_CAPTURED | A bounded admission or concurrency limit refused this request. | Back off with jitter and retry later; keep the original operation key. |
| `CONSENT_CODE_INVALID` | 400 | NOT_CAPTURED | The supplied code was not accepted. | Have the beneficiary check the latest message; do not automate guesses. |
| `CONSENT_CONFLICT` | 409 | NOT_CAPTURED | The registered consent binding conflicts with an existing grant. | Stop and investigate the integration; do not alter the signed grant. |
| `CONSENT_CONTACT_MISMATCH` | 400, 403 | NOT_CAPTURED | Consent is not valid for this contact, Gateway, purpose or selected scope; this reveals no publisher record state. | Start a fresh case and obtain consent for exactly the requested scope. |
| `CONSENT_DELIVERY_INVALID` | 500, 502, 503 | NOT_CAPTURED | Required deployment or provider configuration failed validation before forwarding. | Correct configuration and service health; do not retry blindly. |
| `CONSENT_DELIVERY_NOT_CONFIGURED` | 500, 502, 503 | NOT_CAPTURED | Required deployment or provider configuration failed validation before forwarding. | Correct configuration and service health; do not retry blindly. |
| `CONSENT_EXPIRED` | 410 | NOT_CAPTURED | The consent session or approval window is closed. | Start a fresh case and obtain new consent. |
| `CONSENT_HOLDER_MISMATCH` | 400, 403 | NOT_CAPTURED | Consent is not valid for this contact, Gateway, purpose or selected scope; this reveals no publisher record state. | Start a fresh case and obtain consent for exactly the requested scope. |
| `CONSENT_INVALID` | 400, 403 | NOT_CAPTURED | Consent is not valid for this contact, Gateway, purpose or selected scope; this reveals no publisher record state. | Start a fresh case and obtain consent for exactly the requested scope. |
| `CONSENT_LOCKED` | 429 | NOT_CAPTURED | The session has exhausted its attempt or send allowance. | Stop automatic retries; a fresh beneficiary flow is required. |
| `CONSENT_RATE_LIMIT` | 429 | NOT_CAPTURED | A consumer, contact, prefix or publisher delivery-abuse limit refused this request. | Wait for the configured delivery period or contact the operator; do not vary contacts to bypass limits. |
| `CONSENT_REQUIRED` | 403 | NOT_CAPTURED | The requested verification needs valid human consent. | Complete the consent flow before verification. |
| `CONSENT_RESEND_CONFLICT` | 409 | NOT_CAPTURED | An idempotency key was reused for a different operation or payload. | Use the original request and key. Investigate the mismatch before creating another operation. |
| `CONSENT_RESEND_PENDING` | 409 | NOT_CAPTURED | An earlier resend has an unresolved transport outcome. | Retry that resend with its original idempotency key and identical input. |
| `CONSENT_RESEND_TOO_SOON` | 429 | NOT_CAPTURED | The session's resend cooldown has not elapsed. | Wait at least 30 seconds from the previous send before retrying. |
| `CONSENT_RESPONSE_KEY_REQUIRED` | 400 | NOT_CAPTURED | The request's identifiers, contact or offering selection violate the API contract. | Correct the request before retrying. |
| `CONSENT_REUSED` | 409 | NOT_CAPTURED | Consent has already been bound to a verification attempt. | Retrieve or retry the original verification with the original idempotency key; do not create a new key. |
| `CONSENT_SCOPE_LOCKED` | 409 | NOT_CAPTURED | The session's selected scope can no longer change. | Complete the existing scope or start a fresh case with the beneficiary's agreement. |
| `CONSENT_SCOPE_MISMATCH` | 400, 403 | NOT_CAPTURED | Consent is not valid for this contact, Gateway, purpose or selected scope; this reveals no publisher record state. | Start a fresh case and obtain consent for exactly the requested scope. |
| `CONSENT_SEND_LIMIT` | 429 | NOT_CAPTURED | The session has exhausted its attempt or send allowance. | Stop automatic retries; a fresh beneficiary flow is required. |
| `CONSENT_SESSION_CAP_REACHED` | 429 | NOT_CAPTURED | The authenticated client's new agent consent-session quota is exhausted. | Wait until the next UTC day or ask finance to change the quota, then open a fresh case. |
| `CONSENT_SESSION_CLOSED` | 410 | NOT_CAPTURED | The consent session or approval window is closed. | Start a fresh case and obtain new consent. |
| `CONSENT_WITHDRAWN` | 410 | NOT_CAPTURED | The beneficiary has withdrawn unused consent. | Do not retry automatically or seek a replacement consent without a new beneficiary-initiated request. |
| `CONSUMER_NOT_FOUND` | 403 | NOT_CAPTURED | Consumer enrollment, wallet currency or Gateway registration does not match the request. | Correct enrollment or currency configuration before retrying. |
| `CORRECTION_IN_PROGRESS` | 409 | NOT_CAPTURED | Another correction attempt is pending. | Check the original attempt before retrying. |
| `CORRECTION_REFERENCE_INVALID` | 400 | NOT_CAPTURED | The correction reference is invalid. | Open a correction case and let the Gateway bind the verification. |
| `CORRECTION_SCOPE_MISMATCH` | 403 | NOT_CAPTURED | The correction does not match the disputed offering or purpose. | Use the disputed receipt to select the original offering and purpose. |
| `CORRECTION_SUBJECT_MISMATCH` | 403 | NOT_CAPTURED | The correction subject could not be linked to the original consent. | Check the consumer’s private receipt-to-beneficiary record. |
| `COUNTRY_NOT_ACTIVE` | 403 | NOT_CAPTURED | The country is not active for new production consent sessions. | Inspect country readiness and retry after the failed checks recover. |
| `CURRENCY_MISMATCH` | 403 | NOT_CAPTURED | Consumer enrollment, wallet currency or Gateway registration does not match the request. | Correct enrollment or currency configuration before retrying. |
| `DELIVERY_CAP_REACHED` | 429 | NOT_CAPTURED | A consumer, contact, prefix or publisher delivery-abuse limit refused this request. | Wait for the configured delivery period or contact the operator; do not vary contacts to bypass limits. |
| `DELIVERY_NOT_CONFIGURED` | 409 | NOT_CAPTURED | The offering lacks required signed notice or delivery configuration. | Ask the publisher/operator to complete publication configuration. |
| `DELIVERY_PROOF_INVALID` | 403 | NOT_CAPTURED | The signed consent or delivery request proof is invalid. | Investigate the configured keys and request binding. |
| `DELIVERY_UNAVAILABLE` | 503 | UNKNOWN | Delivery could not be confirmed at the API boundary. | Check consent status before another send; never infer delivery or create an automatic duplicate. |
| `DEMAND_ATTEMPT_CONFLICT` | 409 | NOT_CAPTURED | The selection attempt belongs to another contact or choice. | Resume the original case with the original contact and choice. |
| `DEMAND_PLAN_UNKNOWN` | 404 | NOT_CAPTURED | The short-lived selection proof could not be found. | Retry the same provider selection through the application. |
| `DEMAND_PROOF_INVALID` | 403 | NOT_CAPTURED | The selection proof is outside its authorised scope or lifetime. | Request a fresh proof through the same human selection flow. |
| `DISPUTE_NOT_AWAITING_CONSENT` | 409 | NOT_CAPTURED | The dispute does not currently require a new consent. | Refresh the dispute before opening a correction case. |
| `DISPUTE_NOT_FOUND` | 404 | NOT_CAPTURED | This tenant has no dispute with that reference. | Check the reference in the consumer’s dispute console. |
| `DUAL_CONTROL_REQUIRED` | 403 | NOT_CAPTURED | The requested check requires a lawful basis and two current designated approvers. | Review the pending request in the consumer console. |
| `EMAIL_FALLBACK_NOT_READY` | 409 | NOT_CAPTURED | The uniform SMS-to-email fallback time has not arrived. | Wait until delivery.email_fallback_at before requesting fallback. |
| `EMAIL_REFERENCE_NOT_FOUND` | 404 | NOT_CAPTURED | The requested vault reference or scoped resource is not available. | Check the reference and ownership. Gateway case/receipt state is process-local in the current single-replica slice. |
| `ERR_OUTPUT_VIOLATION` | 400, 500, 502 | UNKNOWN | A transport, execution or integrity failure may follow an admitted verification. | Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key. |
| `ERR_RESPONSE_OVERSIZE` | 400, 500, 502 | UNKNOWN | A transport, execution or integrity failure may follow an admitted verification. | Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key. |
| `FRESH_CORRECTION_CONSENT_REQUIRED` | 403 | NOT_CAPTURED | The correction needs a new, matching beneficiary approval. | Use a fresh correction case from the consumer’s dispute flow. |
| `GATEWAY_NOT_REGISTERED` | 403 | NOT_CAPTURED | Consumer enrollment, wallet currency or Gateway registration does not match the request. | Correct enrollment or currency configuration before retrying. |
| `HOSTED_CONSENT_REQUIRED` | 403 | NOT_CAPTURED | This actor cannot perform the requested human or agent operation. | Use the authorised human flow; never expose a code or hosted capability to an agent. |
| `HUMAN_ACTION_REQUIRED` | 403 | NOT_CAPTURED | This actor cannot perform the requested human or agent operation. | Use the authorised human flow; never expose a code or hosted capability to an agent. |
| `HUMAN_REQUIRED` | 403 | NOT_CAPTURED | This actor cannot perform the requested human or agent operation. | Use the authorised human flow; never expose a code or hosted capability to an agent. |
| `IDEMPOTENCY_CONFLICT` | 409 | NOT_CAPTURED | An idempotency key was reused for a different operation or payload. | Use the original request and key. Investigate the mismatch before creating another operation. |
| `INSUFFICIENT_FUNDS` | 402 | NOT_CAPTURED | Available cash plus approved credit cannot cover the required reservation. | Fund the wallet, then retry the exact verification idempotency key. For a refused consent start, open a fresh case. |
| `INTERNAL` | 400, 500, 502 | UNKNOWN | A transport, execution or integrity failure may follow an admitted verification. | Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key. |
| `INVALID_CONFIGURATION` | 500, 502, 503 | NOT_CAPTURED | Required deployment or provider configuration failed validation before forwarding. | Correct configuration and service health; do not retry blindly. |
| `INVALID_CONTACT` | 400 | NOT_CAPTURED | The request's identifiers, contact or offering selection violate the API contract. | Correct the request before retrying. |
| `INVALID_ENVELOPE` | 400, 500, 502 | UNKNOWN | A transport, execution or integrity failure may follow an admitted verification. | Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key. |
| `INVALID_KEY` | 400, 403, 502 | UNKNOWN | A signature, key, manifest or ticket failed validation. | Stop and investigate trust/configuration. Reconcile the original operation if it was already submitted. |
| `INVALID_REFERENCE` | 400 | NOT_CAPTURED | The request's identifiers, contact or offering selection violate the API contract. | Correct the request before retrying. |
| `INVALID_REQUEST` | 400, 422 | NOT_CAPTURED | The JSON body is malformed, has unknown fields or does not match the operation schema. | Correct the JSON to match the Gateway OpenAPI schema. |
| `INVALID_SESSION` | 400 | NOT_CAPTURED | The request's identifiers, contact or offering selection violate the API contract. | Correct the request before retrying. |
| `KEY_NOT_TRUSTED` | 400, 403, 502 | UNKNOWN | A signature, key, manifest or ticket failed validation. | Stop and investigate trust/configuration. Reconcile the original operation if it was already submitted. |
| `MANIFEST_INVALID` | 400, 403, 502 | UNKNOWN | A signature, key, manifest or ticket failed validation. | Stop and investigate trust/configuration. Reconcile the original operation if it was already submitted. |
| `METHOD_NOT_ALLOWED` | 405 | NOT_CAPTURED | The route does not support this HTTP method. | Use the method documented in OpenAPI. |
| `NODE_KEY_REVOKED` | 400, 403, 502 | UNKNOWN | A signature, key, manifest or ticket failed validation. | Stop and investigate trust/configuration. Reconcile the original operation if it was already submitted. |
| `NODE_UNAVAILABLE` | 400, 500, 502 | UNKNOWN | A transport, execution or integrity failure may follow an admitted verification. | Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key. |
| `NOTICE_PURPOSE_TRANSLATION_MISSING` | 409 | NOT_CAPTURED | The offering lacks required signed notice or delivery configuration. | Ask the publisher/operator to complete publication configuration. |
| `NOTICE_TRANSLATION_MISSING` | 409 | NOT_CAPTURED | The offering lacks required signed notice or delivery configuration. | Ask the publisher/operator to complete publication configuration. |
| `NOT_ELIGIBLE` | 403 | NOT_CAPTURED | The consumer is not currently eligible for this production offering; no new verification was forwarded. | Resolve the current eligibility reasons before starting a new verification. |
| `NO_MATCH` | 200 | NOT_CAPTURED | Reserved item-level failure with no answer receipt; ordinary negative claim outputs are valid, billable answers. | Treat the item as unavailable; never infer that a person lacks a publisher record. |
| `NO_OFFERINGS` | 400 | NOT_CAPTURED | The request's identifiers, contact or offering selection violate the API contract. | Correct the request before retrying. |
| `OAUTH_DPOP_REPLAY` | 401 | NOT_CAPTURED | The app credential or Gateway OAuth/DPoP proof is invalid, expired, revoked or replayed. | Refresh credentials/proofs through the configured provider. Never reuse a DPoP proof. |
| `OAUTH_INVALID_DPOP_PROOF` | 401 | NOT_CAPTURED | The app credential or Gateway OAuth/DPoP proof is invalid, expired, revoked or replayed. | Refresh credentials/proofs through the configured provider. Never reuse a DPoP proof. |
| `OAUTH_INVALID_TOKEN` | 401 | NOT_CAPTURED | The app credential or Gateway OAuth/DPoP proof is invalid, expired, revoked or replayed. | Refresh credentials/proofs through the configured provider. Never reuse a DPoP proof. |
| `OAUTH_REQUIRED` | 500, 502, 503 | NOT_CAPTURED | Required deployment or provider configuration failed validation before forwarding. | Correct configuration and service health; do not retry blindly. |
| `OAUTH_TOKEN_RATE_LIMIT` | 429 | NOT_CAPTURED | A bounded admission or concurrency limit refused this request. | Back off with jitter and retry later; keep the original operation key. |
| `OFFERING_VERSION_CHANGED` | 409 | NOT_CAPTURED | The approved offering version has changed. | Review current terms and obtain fresh consent before verifying. |
| `ONE_PUBLISHER_PER_CALL` | 400 | NOT_CAPTURED | The request's identifiers, contact or offering selection violate the API contract. | Correct the request before retrying. |
| `POLICY_DENIED` | 400, 403 | NOT_CAPTURED | The request conflicts with published consent, purpose or regime policy. | Correct the declared policy or selected offering; do not retry unchanged. |
| `POLICY_DOWNGRADE_FORBIDDEN` | 400, 403 | NOT_CAPTURED | The request conflicts with published consent, purpose or regime policy. | Correct the declared policy or selected offering; do not retry unchanged. |
| `PROGRAM_CATALOGUE_LIMIT` | 503 | NOT_CAPTURED | The program catalogue exceeds its configured response bound. | Correct the program or publisher selection before starting a new operation. |
| `PROGRAM_INVALID` | 400, 502 | NOT_CAPTURED | The program definition or resolved scope is invalid. | Correct the program or publisher selection before starting a new operation. |
| `PROGRAM_RETIRED` | 410 | NOT_CAPTURED | This pinned program has reached its announced retirement date. | Select a published successor and request fresh consent. |
| `PROGRAM_UNAVAILABLE_AT_PUBLISHER` | 409 | NOT_CAPTURED | The chosen publisher cannot resolve all required program items with a compatible consent policy; specify offerings if matching is ambiguous. | Correct the program or publisher selection before starting a new operation. |
| `PROVIDER_SELECTION_LOCKED` | 409 | NOT_CAPTURED | This case is already bound to a provider choice. | Resume this case with the original choice. |
| `PROVIDER_SELECTION_UNKNOWN` | 404 | NOT_CAPTURED | The human provider-selection session is missing or expired. | Return to the application to begin a fresh selection. |
| `PROVIDER_UNKNOWN` | 400 | NOT_CAPTURED | The selected brand does not exist in this country's directory. | Refresh the provider list for the selected country. |
| `PUBLISHER_UNAVAILABLE` | 503 | NOT_CAPTURED | A dependency was unavailable before verification forwarding. | Back off with jitter, check service health, and keep the original operation key. |
| `RECEIPT_NOT_FOUND` | 404 | NOT_CAPTURED | The requested vault reference or scoped resource is not available. | Check the reference and ownership. Gateway case/receipt state is process-local in the current single-replica slice. |
| `REGIME_FLOOR_VIOLATION` | 400, 403 | NOT_CAPTURED | The request conflicts with published consent, purpose or regime policy. | Correct the declared policy or selected offering; do not retry unchanged. |
| `RELEASE_EVIDENCE_REQUIRED` | 409 | UNKNOWN | The stored receipt has no complete release evidence bundle; this does not change its original billing outcome. | Reconcile the original receipt and retain its available evidence. Use a registered release for future verification. |
| `REQUEST_PROOF_INVALID` | 403 | NOT_CAPTURED | The signed consent or delivery request proof is invalid. | Investigate the configured keys and request binding. |
| `REQUEST_REPLAY` | 409 | NOT_CAPTURED | A one-time signed request proof has already been consumed. | Use the original operation's status; generate a fresh proof only for an authorised new request. |
| `REQUEST_TOO_LARGE` | 413 | NOT_CAPTURED | The request exceeds the Gateway's 65,536-byte limit. | Reduce the request to the documented schema; never split one publisher verification into duplicate attempts. |
| `REQUIRED_OFFERING` | 400 | NOT_CAPTURED | The request's identifiers, contact or offering selection violate the API contract. | Correct the request before retrying. |
| `RESEND_IDEMPOTENCY_CONFLICT` | 409 | NOT_CAPTURED | An idempotency key was reused for a different operation or payload. | Use the original request and key. Investigate the mismatch before creating another operation. |
| `RESPONSE_ALREADY_CONSUMED` | 400, 500, 502 | UNKNOWN | A transport, execution or integrity failure may follow an admitted verification. | Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key. |
| `ROUTE_NOT_FOUND` | 404 | NOT_CAPTURED | The requested route does not exist. | Check the Gateway base URL and API path. |
| `SANDBOX_ORIGIN_MISMATCH` | 500, 502, 503 | NOT_CAPTURED | Required deployment or provider configuration failed validation before forwarding. | Correct configuration and service health; do not retry blindly. |
| `SESSION_NOT_FOUND` | 404 | NOT_CAPTURED | The requested vault reference or scoped resource is not available. | Check the reference and ownership. Gateway case/receipt state is process-local in the current single-replica slice. |
| `SETTINGS_CURRENCY_REQUIRED` | 500, 502, 503 | NOT_CAPTURED | Required deployment or provider configuration failed validation before forwarding. | Correct configuration and service health; do not retry blindly. |
| `SIGNED_NOTICE_REQUIRED` | 409 | NOT_CAPTURED | The offering lacks required signed notice or delivery configuration. | Ask the publisher/operator to complete publication configuration. |
| `SINGLE_OFFERING_REQUIRED` | 400 | NOT_CAPTURED | The request's identifiers, contact or offering selection violate the API contract. | Correct the request before retrying. |
| `SPEND_CAP_REACHED` | 429 | NOT_CAPTURED | A daily, calendar-month, agent or in-flight spend limit would be exceeded. | Wait for the applicable UTC period or reservation release, or ask finance to change the cap; preserve the verification idempotency key. |
| `SPONSOR_REQUIRED` | 403 | NOT_CAPTURED | This actor cannot perform the requested human or agent operation. | Use the authorised human flow; never expose a code or hosted capability to an agent. |
| `SUBJECT_REF_UNKNOWN` | 404 | NOT_CAPTURED | The requested vault reference or scoped resource is not available. | Check the reference and ownership. Gateway case/receipt state is process-local in the current single-replica slice. |
| `TARGET_SUSPENDED` | 403 | UNKNOWN | Security Operations suspended an identity or offering involved in this request. | Contact the operator. Reconcile any earlier submission before starting another exchange. |
| `TICKET_INVALID` | 400, 403, 502 | UNKNOWN | A signature, key, manifest or ticket failed validation. | Stop and investigate trust/configuration. Reconcile the original operation if it was already submitted. |
| `UNAUTHENTICATED` | 401 | NOT_CAPTURED | The app credential or Gateway OAuth/DPoP proof is invalid, expired, revoked or replayed. | Refresh credentials/proofs through the configured provider. Never reuse a DPoP proof. |
| `UNCERTAIN_DELIVERY` | 400, 500, 502 | UNKNOWN | A transport, execution or integrity failure may follow an admitted verification. | Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key. |
| `UNSUPPORTED_MEDIA_TYPE` | 415 | NOT_CAPTURED | A JSON operation did not receive application/json. | Send Content-Type: application/json. |
| `UPDATE_PENDING` | 409 | NOT_CAPTURED | The selected publisher has not yet adopted this program version. | Choose a compatible published version or wait for a coverage change. |
| `UPSTREAM_INVALID` | 400, 500, 502 | UNKNOWN | A transport, execution or integrity failure may follow an admitted verification. | Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key. |
| `UPSTREAM_UNAVAILABLE` | 400, 500, 502 | UNKNOWN | A transport, execution or integrity failure may follow an admitted verification. | Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key. |
| `USAGE_RECEIPT_INVALID` | 400, 500, 502 | UNKNOWN | A transport, execution or integrity failure may follow an admitted verification. | Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key. |
| `VAULT_BUSY` | 429 | NOT_CAPTURED | A bounded admission or concurrency limit refused this request. | Back off with jitter and retry later; keep the original operation key. |
| `VAULT_CONFIGURATION_INVALID` | 500, 502, 503 | NOT_CAPTURED | Required deployment or provider configuration failed validation before forwarding. | Correct configuration and service health; do not retry blindly. |
| `VAULT_RESPONSE_INVALID` | 500, 502, 503 | NOT_CAPTURED | Required deployment or provider configuration failed validation before forwarding. | Correct configuration and service health; do not retry blindly. |
| `VAULT_UNAVAILABLE` | 503 | NOT_CAPTURED | A dependency was unavailable before verification forwarding. | Back off with jitter, check service health, and keep the original operation key. |
| `VOLUME_CAP_REACHED` | 429 | NOT_CAPTURED | The offering has reached its rolling authorization volume cap. | Wait for the rolling 24-hour window. |

For an encrypted publisher item, the outer HTTP status is 200 regardless of the
item's error code. All UNAVAILABLE items are unbilled even where the same code's
top-level transport classification is UNKNOWN. The current case/receipt store
is process-local and single-replica; a Gateway restart is not evidence of durable
case recovery. Wallet/exchange idempotency remains persisted at Switchboard.
