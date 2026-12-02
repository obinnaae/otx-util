// Gateway error codes and recovery guidance from the published API contract.
const definitions = {
  "ACTOR_INVALID": {
    "billing": "NOT_CAPTURED",
    "meaning": "This actor cannot perform the requested human or agent operation.",
    "reserved": false,
    "retry_hint": "Use the authorised human flow; never expose a code or hosted capability to an agent.",
    "status": [
      403
    ]
  },
  "AGENT_SPONSOR_INVALID": {
    "billing": "NOT_CAPTURED",
    "meaning": "This actor cannot perform the requested human or agent operation.",
    "reserved": false,
    "retry_hint": "Use the authorised human flow; never expose a code or hosted capability to an agent.",
    "status": [
      403
    ]
  },
  "ANSWER_INVALID": {
    "billing": "UNKNOWN",
    "meaning": "A transport, execution or integrity failure may follow an admitted verification.",
    "reserved": false,
    "retry_hint": "Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key.",
    "status": [
      400,
      500,
      502
    ]
  },
  "AUTHORIZATION_INVALID": {
    "billing": "NOT_CAPTURED",
    "meaning": "The authorization is stale or does not match this case.",
    "reserved": false,
    "retry_hint": "Open a new request with the intended scope.",
    "status": [
      403
    ]
  },
  "BASELINE_VIOLATION": {
    "billing": "NOT_CAPTURED",
    "meaning": "The request conflicts with published consent, purpose or regime policy.",
    "reserved": false,
    "retry_hint": "Correct the declared policy or selected offering; do not retry unchanged.",
    "status": [
      400,
      403
    ]
  },
  "BUDGET_EXHAUSTED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The publisher contact budget for this consumer and claim family has been reached.",
    "reserved": false,
    "retry_hint": "Wait for the rolling 24-hour window.",
    "status": [
      429
    ]
  },
  "BUDGET_PROOF_INVALID": {
    "billing": "NOT_CAPTURED",
    "meaning": "The publisher could not establish its privacy budget proof.",
    "reserved": false,
    "retry_hint": "Ask the publisher to check its mounted budget key and node configuration.",
    "status": [
      502
    ]
  },
  "CASE_EXPIRED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The case's 30-minute lifetime has elapsed.",
    "reserved": false,
    "retry_hint": "Create a fresh case with new consent; reconcile any previously submitted operation first.",
    "status": [
      410
    ]
  },
  "CASE_LIMIT": {
    "billing": "NOT_CAPTURED",
    "meaning": "A bounded admission or concurrency limit refused this request.",
    "reserved": false,
    "retry_hint": "Back off with jitter and retry later; keep the original operation key.",
    "status": [
      429
    ]
  },
  "CASE_NOT_AUTHORISED": {
    "billing": "NOT_CAPTURED",
    "meaning": "This actor cannot perform the requested human or agent operation.",
    "reserved": false,
    "retry_hint": "Use the authorised human flow; never expose a code or hosted capability to an agent.",
    "status": [
      403
    ]
  },
  "CASE_NOT_FOUND": {
    "billing": "NOT_CAPTURED",
    "meaning": "The requested vault reference or scoped resource is not available.",
    "reserved": false,
    "retry_hint": "Check the reference and ownership. Gateway case/receipt state is process-local in the current single-replica slice.",
    "status": [
      404
    ]
  },
  "CATALOGUE_UNAVAILABLE": {
    "billing": "NOT_CAPTURED",
    "meaning": "A dependency was unavailable before verification forwarding.",
    "reserved": false,
    "retry_hint": "Back off with jitter, check service health, and keep the original operation key.",
    "status": [
      503
    ]
  },
  "CLAIM_UNAVAILABLE": {
    "billing": "NOT_CAPTURED",
    "meaning": "An offering is unavailable before forwarding, or an item returned no billable answer.",
    "reserved": false,
    "retry_hint": "Refresh availability and retry later. An item failure requires fresh consent for a new verification; an exact retry returns the original result.",
    "status": [
      503
    ]
  },
  "CONSENT_ALREADY_USED": {
    "billing": "NOT_CAPTURED",
    "meaning": "Consent has already been bound to a verification attempt.",
    "reserved": false,
    "retry_hint": "Retrieve or retry the original verification with the original idempotency key; do not create a new key.",
    "status": [
      409
    ]
  },
  "CONSENT_BUSY": {
    "billing": "NOT_CAPTURED",
    "meaning": "A bounded admission or concurrency limit refused this request.",
    "reserved": false,
    "retry_hint": "Back off with jitter and retry later; keep the original operation key.",
    "status": [
      429
    ]
  },
  "CONSENT_CODE_INVALID": {
    "billing": "NOT_CAPTURED",
    "meaning": "The supplied code was not accepted.",
    "reserved": false,
    "retry_hint": "Have the beneficiary check the latest message; do not automate guesses.",
    "status": [
      400
    ]
  },
  "CONSENT_CONFLICT": {
    "billing": "NOT_CAPTURED",
    "meaning": "The registered consent binding conflicts with an existing grant.",
    "reserved": false,
    "retry_hint": "Stop and investigate the integration; do not alter the signed grant.",
    "status": [
      409
    ]
  },
  "CONSENT_CONTACT_MISMATCH": {
    "billing": "NOT_CAPTURED",
    "meaning": "Consent is not valid for this contact, Gateway, purpose or selected scope; this reveals no publisher record state.",
    "reserved": false,
    "retry_hint": "Start a fresh case and obtain consent for exactly the requested scope.",
    "status": [
      400,
      403
    ]
  },
  "CONSENT_DELIVERY_INVALID": {
    "billing": "NOT_CAPTURED",
    "meaning": "Required deployment or provider configuration failed validation before forwarding.",
    "reserved": false,
    "retry_hint": "Correct configuration and service health; do not retry blindly.",
    "status": [
      500,
      502,
      503
    ]
  },
  "CONSENT_DELIVERY_NOT_CONFIGURED": {
    "billing": "NOT_CAPTURED",
    "meaning": "Required deployment or provider configuration failed validation before forwarding.",
    "reserved": false,
    "retry_hint": "Correct configuration and service health; do not retry blindly.",
    "status": [
      500,
      502,
      503
    ]
  },
  "CONSENT_EXPIRED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The consent session or approval window is closed.",
    "reserved": false,
    "retry_hint": "Start a fresh case and obtain new consent.",
    "status": [
      410
    ]
  },
  "CONSENT_HOLDER_MISMATCH": {
    "billing": "NOT_CAPTURED",
    "meaning": "Consent is not valid for this contact, Gateway, purpose or selected scope; this reveals no publisher record state.",
    "reserved": false,
    "retry_hint": "Start a fresh case and obtain consent for exactly the requested scope.",
    "status": [
      400,
      403
    ]
  },
  "CONSENT_INVALID": {
    "billing": "NOT_CAPTURED",
    "meaning": "Consent is not valid for this contact, Gateway, purpose or selected scope; this reveals no publisher record state.",
    "reserved": false,
    "retry_hint": "Start a fresh case and obtain consent for exactly the requested scope.",
    "status": [
      400,
      403
    ]
  },
  "CONSENT_LOCKED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The session has exhausted its attempt or send allowance.",
    "reserved": false,
    "retry_hint": "Stop automatic retries; a fresh beneficiary flow is required.",
    "status": [
      429
    ]
  },
  "CONSENT_RATE_LIMIT": {
    "billing": "NOT_CAPTURED",
    "meaning": "A consumer, contact, prefix or publisher delivery-abuse limit refused this request.",
    "reserved": false,
    "retry_hint": "Wait for the configured delivery period or contact the operator; do not vary contacts to bypass limits.",
    "status": [
      429
    ]
  },
  "CONSENT_REQUIRED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The requested verification needs valid human consent.",
    "reserved": false,
    "retry_hint": "Complete the consent flow before verification.",
    "status": [
      403
    ]
  },
  "CONSENT_RESEND_CONFLICT": {
    "billing": "NOT_CAPTURED",
    "meaning": "An idempotency key was reused for a different operation or payload.",
    "reserved": false,
    "retry_hint": "Use the original request and key. Investigate the mismatch before creating another operation.",
    "status": [
      409
    ]
  },
  "CONSENT_RESEND_PENDING": {
    "billing": "NOT_CAPTURED",
    "meaning": "An earlier resend has an unresolved transport outcome.",
    "reserved": false,
    "retry_hint": "Retry that resend with its original idempotency key and identical input.",
    "status": [
      409
    ]
  },
  "CONSENT_RESEND_TOO_SOON": {
    "billing": "NOT_CAPTURED",
    "meaning": "The session's resend cooldown has not elapsed.",
    "reserved": false,
    "retry_hint": "Wait at least 30 seconds from the previous send before retrying.",
    "status": [
      429
    ]
  },
  "CONSENT_RESPONSE_KEY_REQUIRED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The request's identifiers, contact or offering selection violate the API contract.",
    "reserved": false,
    "retry_hint": "Correct the request before retrying.",
    "status": [
      400
    ]
  },
  "CONSENT_REUSED": {
    "billing": "NOT_CAPTURED",
    "meaning": "Consent has already been bound to a verification attempt.",
    "reserved": false,
    "retry_hint": "Retrieve or retry the original verification with the original idempotency key; do not create a new key.",
    "status": [
      409
    ]
  },
  "CONSENT_SCOPE_LOCKED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The session's selected scope can no longer change.",
    "reserved": false,
    "retry_hint": "Complete the existing scope or start a fresh case with the beneficiary's agreement.",
    "status": [
      409
    ]
  },
  "CONSENT_SCOPE_MISMATCH": {
    "billing": "NOT_CAPTURED",
    "meaning": "Consent is not valid for this contact, Gateway, purpose or selected scope; this reveals no publisher record state.",
    "reserved": false,
    "retry_hint": "Start a fresh case and obtain consent for exactly the requested scope.",
    "status": [
      400,
      403
    ]
  },
  "CONSENT_SEND_LIMIT": {
    "billing": "NOT_CAPTURED",
    "meaning": "The session has exhausted its attempt or send allowance.",
    "reserved": false,
    "retry_hint": "Stop automatic retries; a fresh beneficiary flow is required.",
    "status": [
      429
    ]
  },
  "CONSENT_SESSION_CAP_REACHED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The authenticated client's new agent consent-session quota is exhausted.",
    "reserved": false,
    "retry_hint": "Wait until the next UTC day or ask finance to change the quota, then open a fresh case.",
    "status": [
      429
    ]
  },
  "CONSENT_SESSION_CLOSED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The consent session or approval window is closed.",
    "reserved": false,
    "retry_hint": "Start a fresh case and obtain new consent.",
    "status": [
      410
    ]
  },
  "CONSENT_WITHDRAWN": {
    "billing": "NOT_CAPTURED",
    "meaning": "The beneficiary has withdrawn unused consent.",
    "reserved": false,
    "retry_hint": "Do not retry automatically or seek a replacement consent without a new beneficiary-initiated request.",
    "status": [
      410
    ]
  },
  "CONSUMER_NOT_FOUND": {
    "billing": "NOT_CAPTURED",
    "meaning": "Consumer enrollment, wallet currency or Gateway registration does not match the request.",
    "reserved": false,
    "retry_hint": "Correct enrollment or currency configuration before retrying.",
    "status": [
      403
    ]
  },
  "CORRECTION_IN_PROGRESS": {
    "billing": "NOT_CAPTURED",
    "meaning": "Another correction attempt is pending.",
    "reserved": false,
    "retry_hint": "Check the original attempt before retrying.",
    "status": [
      409
    ]
  },
  "CORRECTION_REFERENCE_INVALID": {
    "billing": "NOT_CAPTURED",
    "meaning": "The correction reference is invalid.",
    "reserved": false,
    "retry_hint": "Open a correction case and let the Gateway bind the verification.",
    "status": [
      400
    ]
  },
  "CORRECTION_SCOPE_MISMATCH": {
    "billing": "NOT_CAPTURED",
    "meaning": "The correction does not match the disputed offering or purpose.",
    "reserved": false,
    "retry_hint": "Use the disputed receipt to select the original offering and purpose.",
    "status": [
      403
    ]
  },
  "CORRECTION_SUBJECT_MISMATCH": {
    "billing": "NOT_CAPTURED",
    "meaning": "The correction subject could not be linked to the original consent.",
    "reserved": false,
    "retry_hint": "Check the consumer\u2019s private receipt-to-beneficiary record.",
    "status": [
      403
    ]
  },
  "COUNTRY_NOT_ACTIVE": {
    "billing": "NOT_CAPTURED",
    "meaning": "The country is not active for new production consent sessions.",
    "reserved": false,
    "retry_hint": "Inspect country readiness and retry after the failed checks recover.",
    "status": [
      403
    ]
  },
  "CURRENCY_MISMATCH": {
    "billing": "NOT_CAPTURED",
    "meaning": "Consumer enrollment, wallet currency or Gateway registration does not match the request.",
    "reserved": false,
    "retry_hint": "Correct enrollment or currency configuration before retrying.",
    "status": [
      403
    ]
  },
  "DELIVERY_CAP_REACHED": {
    "billing": "NOT_CAPTURED",
    "meaning": "A consumer, contact, prefix or publisher delivery-abuse limit refused this request.",
    "reserved": false,
    "retry_hint": "Wait for the configured delivery period or contact the operator; do not vary contacts to bypass limits.",
    "status": [
      429
    ]
  },
  "DELIVERY_NOT_CONFIGURED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The offering lacks required signed notice or delivery configuration.",
    "reserved": false,
    "retry_hint": "Ask the publisher/operator to complete publication configuration.",
    "status": [
      409
    ]
  },
  "DELIVERY_PROOF_INVALID": {
    "billing": "NOT_CAPTURED",
    "meaning": "The signed consent or delivery request proof is invalid.",
    "reserved": false,
    "retry_hint": "Investigate the configured keys and request binding.",
    "status": [
      403
    ]
  },
  "DELIVERY_UNAVAILABLE": {
    "billing": "UNKNOWN",
    "meaning": "Delivery could not be confirmed at the API boundary.",
    "reserved": false,
    "retry_hint": "Check consent status before another send; never infer delivery or create an automatic duplicate.",
    "status": [
      503
    ]
  },
  "DEMAND_ATTEMPT_CONFLICT": {
    "billing": "NOT_CAPTURED",
    "meaning": "The selection attempt belongs to another contact or choice.",
    "reserved": false,
    "retry_hint": "Resume the original case with the original contact and choice.",
    "status": [
      409
    ]
  },
  "DEMAND_PLAN_UNKNOWN": {
    "billing": "NOT_CAPTURED",
    "meaning": "The short-lived selection proof could not be found.",
    "reserved": false,
    "retry_hint": "Retry the same provider selection through the application.",
    "status": [
      404
    ]
  },
  "DEMAND_PROOF_INVALID": {
    "billing": "NOT_CAPTURED",
    "meaning": "The selection proof is outside its authorised scope or lifetime.",
    "reserved": false,
    "retry_hint": "Request a fresh proof through the same human selection flow.",
    "status": [
      403
    ]
  },
  "DISPUTE_NOT_AWAITING_CONSENT": {
    "billing": "NOT_CAPTURED",
    "meaning": "The dispute does not currently require a new consent.",
    "reserved": false,
    "retry_hint": "Refresh the dispute before opening a correction case.",
    "status": [
      409
    ]
  },
  "DISPUTE_NOT_FOUND": {
    "billing": "NOT_CAPTURED",
    "meaning": "This tenant has no dispute with that reference.",
    "reserved": false,
    "retry_hint": "Check the reference in the consumer\u2019s dispute console.",
    "status": [
      404
    ]
  },
  "DUAL_CONTROL_REQUIRED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The requested check requires a lawful basis and two current designated approvers.",
    "reserved": false,
    "retry_hint": "Review the pending request in the consumer console.",
    "status": [
      403
    ]
  },
  "EMAIL_FALLBACK_NOT_READY": {
    "billing": "NOT_CAPTURED",
    "meaning": "The uniform SMS-to-email fallback time has not arrived.",
    "reserved": false,
    "retry_hint": "Wait until delivery.email_fallback_at before requesting fallback.",
    "status": [
      409
    ]
  },
  "EMAIL_REFERENCE_NOT_FOUND": {
    "billing": "NOT_CAPTURED",
    "meaning": "The requested vault reference or scoped resource is not available.",
    "reserved": false,
    "retry_hint": "Check the reference and ownership. Gateway case/receipt state is process-local in the current single-replica slice.",
    "status": [
      404
    ]
  },
  "ERR_OUTPUT_VIOLATION": {
    "billing": "UNKNOWN",
    "meaning": "A transport, execution or integrity failure may follow an admitted verification.",
    "reserved": false,
    "retry_hint": "Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key.",
    "status": [
      400,
      500,
      502
    ]
  },
  "ERR_RESPONSE_OVERSIZE": {
    "billing": "UNKNOWN",
    "meaning": "A transport, execution or integrity failure may follow an admitted verification.",
    "reserved": false,
    "retry_hint": "Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key.",
    "status": [
      400,
      500,
      502
    ]
  },
  "FRESH_CORRECTION_CONSENT_REQUIRED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The correction needs a new, matching beneficiary approval.",
    "reserved": false,
    "retry_hint": "Use a fresh correction case from the consumer\u2019s dispute flow.",
    "status": [
      403
    ]
  },
  "GATEWAY_NOT_REGISTERED": {
    "billing": "NOT_CAPTURED",
    "meaning": "Consumer enrollment, wallet currency or Gateway registration does not match the request.",
    "reserved": false,
    "retry_hint": "Correct enrollment or currency configuration before retrying.",
    "status": [
      403
    ]
  },
  "HOSTED_CONSENT_REQUIRED": {
    "billing": "NOT_CAPTURED",
    "meaning": "This actor cannot perform the requested human or agent operation.",
    "reserved": false,
    "retry_hint": "Use the authorised human flow; never expose a code or hosted capability to an agent.",
    "status": [
      403
    ]
  },
  "HUMAN_ACTION_REQUIRED": {
    "billing": "NOT_CAPTURED",
    "meaning": "This actor cannot perform the requested human or agent operation.",
    "reserved": false,
    "retry_hint": "Use the authorised human flow; never expose a code or hosted capability to an agent.",
    "status": [
      403
    ]
  },
  "HUMAN_REQUIRED": {
    "billing": "NOT_CAPTURED",
    "meaning": "This actor cannot perform the requested human or agent operation.",
    "reserved": false,
    "retry_hint": "Use the authorised human flow; never expose a code or hosted capability to an agent.",
    "status": [
      403
    ]
  },
  "IDEMPOTENCY_CONFLICT": {
    "billing": "NOT_CAPTURED",
    "meaning": "An idempotency key was reused for a different operation or payload.",
    "reserved": false,
    "retry_hint": "Use the original request and key. Investigate the mismatch before creating another operation.",
    "status": [
      409
    ]
  },
  "INSUFFICIENT_FUNDS": {
    "billing": "NOT_CAPTURED",
    "meaning": "Available cash plus approved credit cannot cover the required reservation.",
    "reserved": false,
    "retry_hint": "Fund the wallet, then retry the exact verification idempotency key. For a refused consent start, open a fresh case.",
    "status": [
      402
    ]
  },
  "INTERNAL": {
    "billing": "UNKNOWN",
    "meaning": "A transport, execution or integrity failure may follow an admitted verification.",
    "reserved": false,
    "retry_hint": "Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key.",
    "status": [
      400,
      500,
      502
    ]
  },
  "INVALID_CONFIGURATION": {
    "billing": "NOT_CAPTURED",
    "meaning": "Required deployment or provider configuration failed validation before forwarding.",
    "reserved": false,
    "retry_hint": "Correct configuration and service health; do not retry blindly.",
    "status": [
      500,
      502,
      503
    ]
  },
  "INVALID_CONTACT": {
    "billing": "NOT_CAPTURED",
    "meaning": "The request's identifiers, contact or offering selection violate the API contract.",
    "reserved": false,
    "retry_hint": "Correct the request before retrying.",
    "status": [
      400
    ]
  },
  "INVALID_ENVELOPE": {
    "billing": "UNKNOWN",
    "meaning": "A transport, execution or integrity failure may follow an admitted verification.",
    "reserved": false,
    "retry_hint": "Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key.",
    "status": [
      400,
      500,
      502
    ]
  },
  "INVALID_KEY": {
    "billing": "UNKNOWN",
    "meaning": "A signature, key, manifest or ticket failed validation.",
    "reserved": false,
    "retry_hint": "Stop and investigate trust/configuration. Reconcile the original operation if it was already submitted.",
    "status": [
      400,
      403,
      502
    ]
  },
  "INVALID_REFERENCE": {
    "billing": "NOT_CAPTURED",
    "meaning": "The request's identifiers, contact or offering selection violate the API contract.",
    "reserved": false,
    "retry_hint": "Correct the request before retrying.",
    "status": [
      400
    ]
  },
  "INVALID_REQUEST": {
    "billing": "NOT_CAPTURED",
    "meaning": "The JSON body is malformed, has unknown fields or does not match the operation schema.",
    "reserved": false,
    "retry_hint": "Correct the JSON to match the Gateway OpenAPI schema.",
    "status": [
      400,
      422
    ]
  },
  "INVALID_SESSION": {
    "billing": "NOT_CAPTURED",
    "meaning": "The request's identifiers, contact or offering selection violate the API contract.",
    "reserved": false,
    "retry_hint": "Correct the request before retrying.",
    "status": [
      400
    ]
  },
  "KEY_NOT_TRUSTED": {
    "billing": "UNKNOWN",
    "meaning": "A signature, key, manifest or ticket failed validation.",
    "reserved": false,
    "retry_hint": "Stop and investigate trust/configuration. Reconcile the original operation if it was already submitted.",
    "status": [
      400,
      403,
      502
    ]
  },
  "MANIFEST_INVALID": {
    "billing": "UNKNOWN",
    "meaning": "A signature, key, manifest or ticket failed validation.",
    "reserved": false,
    "retry_hint": "Stop and investigate trust/configuration. Reconcile the original operation if it was already submitted.",
    "status": [
      400,
      403,
      502
    ]
  },
  "METHOD_NOT_ALLOWED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The route does not support this HTTP method.",
    "reserved": false,
    "retry_hint": "Use the method documented in OpenAPI.",
    "status": [
      405
    ]
  },
  "NODE_KEY_REVOKED": {
    "billing": "UNKNOWN",
    "meaning": "A signature, key, manifest or ticket failed validation.",
    "reserved": false,
    "retry_hint": "Stop and investigate trust/configuration. Reconcile the original operation if it was already submitted.",
    "status": [
      400,
      403,
      502
    ]
  },
  "NODE_UNAVAILABLE": {
    "billing": "UNKNOWN",
    "meaning": "A transport, execution or integrity failure may follow an admitted verification.",
    "reserved": false,
    "retry_hint": "Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key.",
    "status": [
      400,
      500,
      502
    ]
  },
  "NOTICE_PURPOSE_TRANSLATION_MISSING": {
    "billing": "NOT_CAPTURED",
    "meaning": "The offering lacks required signed notice or delivery configuration.",
    "reserved": false,
    "retry_hint": "Ask the publisher/operator to complete publication configuration.",
    "status": [
      409
    ]
  },
  "NOTICE_TRANSLATION_MISSING": {
    "billing": "NOT_CAPTURED",
    "meaning": "The offering lacks required signed notice or delivery configuration.",
    "reserved": false,
    "retry_hint": "Ask the publisher/operator to complete publication configuration.",
    "status": [
      409
    ]
  },
  "NOT_ELIGIBLE": {
    "billing": "NOT_CAPTURED",
    "meaning": "The consumer is not currently eligible for this production offering; no new verification was forwarded.",
    "reserved": false,
    "retry_hint": "Resolve the current eligibility reasons before starting a new verification.",
    "status": [
      403
    ]
  },
  "NO_MATCH": {
    "billing": "NOT_CAPTURED",
    "meaning": "Reserved item-level failure with no answer receipt; ordinary negative claim outputs are valid, billable answers.",
    "reserved": false,
    "retry_hint": "Treat the item as unavailable; never infer that a person lacks a publisher record.",
    "status": [
      200
    ]
  },
  "NO_OFFERINGS": {
    "billing": "NOT_CAPTURED",
    "meaning": "The request's identifiers, contact or offering selection violate the API contract.",
    "reserved": false,
    "retry_hint": "Correct the request before retrying.",
    "status": [
      400
    ]
  },
  "OAUTH_DPOP_REPLAY": {
    "billing": "NOT_CAPTURED",
    "meaning": "The app credential or Gateway OAuth/DPoP proof is invalid, expired, revoked or replayed.",
    "reserved": false,
    "retry_hint": "Refresh credentials/proofs through the configured provider. Never reuse a DPoP proof.",
    "status": [
      401
    ]
  },
  "OAUTH_INVALID_DPOP_PROOF": {
    "billing": "NOT_CAPTURED",
    "meaning": "The app credential or Gateway OAuth/DPoP proof is invalid, expired, revoked or replayed.",
    "reserved": false,
    "retry_hint": "Refresh credentials/proofs through the configured provider. Never reuse a DPoP proof.",
    "status": [
      401
    ]
  },
  "OAUTH_INVALID_TOKEN": {
    "billing": "NOT_CAPTURED",
    "meaning": "The app credential or Gateway OAuth/DPoP proof is invalid, expired, revoked or replayed.",
    "reserved": false,
    "retry_hint": "Refresh credentials/proofs through the configured provider. Never reuse a DPoP proof.",
    "status": [
      401
    ]
  },
  "OAUTH_REQUIRED": {
    "billing": "NOT_CAPTURED",
    "meaning": "Required deployment or provider configuration failed validation before forwarding.",
    "reserved": false,
    "retry_hint": "Correct configuration and service health; do not retry blindly.",
    "status": [
      500,
      502,
      503
    ]
  },
  "OAUTH_TOKEN_RATE_LIMIT": {
    "billing": "NOT_CAPTURED",
    "meaning": "A bounded admission or concurrency limit refused this request.",
    "reserved": false,
    "retry_hint": "Back off with jitter and retry later; keep the original operation key.",
    "status": [
      429
    ]
  },
  "OFFERING_VERSION_CHANGED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The approved offering version has changed.",
    "reserved": false,
    "retry_hint": "Review current terms and obtain fresh consent before verifying.",
    "status": [
      409
    ]
  },
  "ONE_PUBLISHER_PER_CALL": {
    "billing": "NOT_CAPTURED",
    "meaning": "The request's identifiers, contact or offering selection violate the API contract.",
    "reserved": false,
    "retry_hint": "Correct the request before retrying.",
    "status": [
      400
    ]
  },
  "POLICY_DENIED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The request conflicts with published consent, purpose or regime policy.",
    "reserved": false,
    "retry_hint": "Correct the declared policy or selected offering; do not retry unchanged.",
    "status": [
      400,
      403
    ]
  },
  "POLICY_DOWNGRADE_FORBIDDEN": {
    "billing": "NOT_CAPTURED",
    "meaning": "The request conflicts with published consent, purpose or regime policy.",
    "reserved": false,
    "retry_hint": "Correct the declared policy or selected offering; do not retry unchanged.",
    "status": [
      400,
      403
    ]
  },
  "PROGRAM_CATALOGUE_LIMIT": {
    "billing": "NOT_CAPTURED",
    "meaning": "The program catalogue exceeds its configured response bound.",
    "reserved": false,
    "retry_hint": "Correct the program or publisher selection before starting a new operation.",
    "status": [
      503
    ]
  },
  "PROGRAM_INVALID": {
    "billing": "NOT_CAPTURED",
    "meaning": "The program definition or resolved scope is invalid.",
    "reserved": false,
    "retry_hint": "Correct the program or publisher selection before starting a new operation.",
    "status": [
      400,
      502
    ]
  },
  "PROGRAM_RETIRED": {
    "billing": "NOT_CAPTURED",
    "meaning": "This pinned program has reached its announced retirement date.",
    "reserved": false,
    "retry_hint": "Select a published successor and request fresh consent.",
    "status": [
      410
    ]
  },
  "PROGRAM_UNAVAILABLE_AT_PUBLISHER": {
    "billing": "NOT_CAPTURED",
    "meaning": "The chosen publisher cannot resolve all required program items with a compatible consent policy; specify offerings if matching is ambiguous.",
    "reserved": false,
    "retry_hint": "Correct the program or publisher selection before starting a new operation.",
    "status": [
      409
    ]
  },
  "PROVIDER_SELECTION_LOCKED": {
    "billing": "NOT_CAPTURED",
    "meaning": "This case is already bound to a provider choice.",
    "reserved": false,
    "retry_hint": "Resume this case with the original choice.",
    "status": [
      409
    ]
  },
  "PROVIDER_SELECTION_UNKNOWN": {
    "billing": "NOT_CAPTURED",
    "meaning": "The human provider-selection session is missing or expired.",
    "reserved": false,
    "retry_hint": "Return to the application to begin a fresh selection.",
    "status": [
      404
    ]
  },
  "PROVIDER_UNKNOWN": {
    "billing": "NOT_CAPTURED",
    "meaning": "The selected brand does not exist in this country's directory.",
    "reserved": false,
    "retry_hint": "Refresh the provider list for the selected country.",
    "status": [
      400
    ]
  },
  "PUBLISHER_UNAVAILABLE": {
    "billing": "NOT_CAPTURED",
    "meaning": "A dependency was unavailable before verification forwarding.",
    "reserved": false,
    "retry_hint": "Back off with jitter, check service health, and keep the original operation key.",
    "status": [
      503
    ]
  },
  "RECEIPT_NOT_FOUND": {
    "billing": "NOT_CAPTURED",
    "meaning": "The requested vault reference or scoped resource is not available.",
    "reserved": false,
    "retry_hint": "Check the reference and ownership. Gateway case/receipt state is process-local in the current single-replica slice.",
    "status": [
      404
    ]
  },
  "REGIME_FLOOR_VIOLATION": {
    "billing": "NOT_CAPTURED",
    "meaning": "The request conflicts with published consent, purpose or regime policy.",
    "reserved": false,
    "retry_hint": "Correct the declared policy or selected offering; do not retry unchanged.",
    "status": [
      400,
      403
    ]
  },
  "RELEASE_EVIDENCE_REQUIRED": {
    "billing": "UNKNOWN",
    "meaning": "The stored receipt has no complete release evidence bundle; this does not change its original billing outcome.",
    "reserved": false,
    "retry_hint": "Reconcile the original receipt and retain its available evidence. Use a registered release for future verification.",
    "status": [
      409
    ]
  },
  "REQUEST_PROOF_INVALID": {
    "billing": "NOT_CAPTURED",
    "meaning": "The signed consent or delivery request proof is invalid.",
    "reserved": false,
    "retry_hint": "Investigate the configured keys and request binding.",
    "status": [
      403
    ]
  },
  "REQUEST_REPLAY": {
    "billing": "NOT_CAPTURED",
    "meaning": "A one-time signed request proof has already been consumed.",
    "reserved": false,
    "retry_hint": "Use the original operation's status; generate a fresh proof only for an authorised new request.",
    "status": [
      409
    ]
  },
  "REQUEST_TOO_LARGE": {
    "billing": "NOT_CAPTURED",
    "meaning": "The request exceeds the Gateway's 65,536-byte limit.",
    "reserved": false,
    "retry_hint": "Reduce the request to the documented schema; never split one publisher verification into duplicate attempts.",
    "status": [
      413
    ]
  },
  "REQUIRED_OFFERING": {
    "billing": "NOT_CAPTURED",
    "meaning": "The request's identifiers, contact or offering selection violate the API contract.",
    "reserved": false,
    "retry_hint": "Correct the request before retrying.",
    "status": [
      400
    ]
  },
  "RESEND_IDEMPOTENCY_CONFLICT": {
    "billing": "NOT_CAPTURED",
    "meaning": "An idempotency key was reused for a different operation or payload.",
    "reserved": false,
    "retry_hint": "Use the original request and key. Investigate the mismatch before creating another operation.",
    "status": [
      409
    ]
  },
  "RESPONSE_ALREADY_CONSUMED": {
    "billing": "UNKNOWN",
    "meaning": "A transport, execution or integrity failure may follow an admitted verification.",
    "reserved": false,
    "retry_hint": "Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key.",
    "status": [
      400,
      500,
      502
    ]
  },
  "ROUTE_NOT_FOUND": {
    "billing": "NOT_CAPTURED",
    "meaning": "The requested route does not exist.",
    "reserved": false,
    "retry_hint": "Check the Gateway base URL and API path.",
    "status": [
      404
    ]
  },
  "SANDBOX_ORIGIN_MISMATCH": {
    "billing": "NOT_CAPTURED",
    "meaning": "Required deployment or provider configuration failed validation before forwarding.",
    "reserved": false,
    "retry_hint": "Correct configuration and service health; do not retry blindly.",
    "status": [
      500,
      502,
      503
    ]
  },
  "SESSION_NOT_FOUND": {
    "billing": "NOT_CAPTURED",
    "meaning": "The requested vault reference or scoped resource is not available.",
    "reserved": false,
    "retry_hint": "Check the reference and ownership. Gateway case/receipt state is process-local in the current single-replica slice.",
    "status": [
      404
    ]
  },
  "SETTINGS_CURRENCY_REQUIRED": {
    "billing": "NOT_CAPTURED",
    "meaning": "Required deployment or provider configuration failed validation before forwarding.",
    "reserved": false,
    "retry_hint": "Correct configuration and service health; do not retry blindly.",
    "status": [
      500,
      502,
      503
    ]
  },
  "SIGNED_NOTICE_REQUIRED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The offering lacks required signed notice or delivery configuration.",
    "reserved": false,
    "retry_hint": "Ask the publisher/operator to complete publication configuration.",
    "status": [
      409
    ]
  },
  "SINGLE_OFFERING_REQUIRED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The request's identifiers, contact or offering selection violate the API contract.",
    "reserved": false,
    "retry_hint": "Correct the request before retrying.",
    "status": [
      400
    ]
  },
  "SPEND_CAP_REACHED": {
    "billing": "NOT_CAPTURED",
    "meaning": "A daily, calendar-month, agent or in-flight spend limit would be exceeded.",
    "reserved": false,
    "retry_hint": "Wait for the applicable UTC period or reservation release, or ask finance to change the cap; preserve the verification idempotency key.",
    "status": [
      429
    ]
  },
  "SPONSOR_REQUIRED": {
    "billing": "NOT_CAPTURED",
    "meaning": "This actor cannot perform the requested human or agent operation.",
    "reserved": false,
    "retry_hint": "Use the authorised human flow; never expose a code or hosted capability to an agent.",
    "status": [
      403
    ]
  },
  "SUBJECT_REF_UNKNOWN": {
    "billing": "NOT_CAPTURED",
    "meaning": "The requested vault reference or scoped resource is not available.",
    "reserved": false,
    "retry_hint": "Check the reference and ownership. Gateway case/receipt state is process-local in the current single-replica slice.",
    "status": [
      404
    ]
  },
  "TARGET_SUSPENDED": {
    "billing": "UNKNOWN",
    "meaning": "Security Operations suspended an identity or offering involved in this request.",
    "reserved": false,
    "retry_hint": "Contact the operator. Reconcile any earlier submission before starting another exchange.",
    "status": [
      403
    ]
  },
  "TICKET_INVALID": {
    "billing": "UNKNOWN",
    "meaning": "A signature, key, manifest or ticket failed validation.",
    "reserved": false,
    "retry_hint": "Stop and investigate trust/configuration. Reconcile the original operation if it was already submitted.",
    "status": [
      400,
      403,
      502
    ]
  },
  "UNAUTHENTICATED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The app credential or Gateway OAuth/DPoP proof is invalid, expired, revoked or replayed.",
    "reserved": false,
    "retry_hint": "Refresh credentials/proofs through the configured provider. Never reuse a DPoP proof.",
    "status": [
      401
    ]
  },
  "UNCERTAIN_DELIVERY": {
    "billing": "UNKNOWN",
    "meaning": "A transport, execution or integrity failure may follow an admitted verification.",
    "reserved": false,
    "retry_hint": "Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key.",
    "status": [
      400,
      500,
      502
    ]
  },
  "UNSUPPORTED_MEDIA_TYPE": {
    "billing": "NOT_CAPTURED",
    "meaning": "A JSON operation did not receive application/json.",
    "reserved": false,
    "retry_hint": "Send Content-Type: application/json.",
    "status": [
      415
    ]
  },
  "UPDATE_PENDING": {
    "billing": "NOT_CAPTURED",
    "meaning": "The selected publisher has not yet adopted this program version.",
    "reserved": false,
    "retry_hint": "Choose a compatible published version or wait for a coverage change.",
    "status": [
      409
    ]
  },
  "UPSTREAM_INVALID": {
    "billing": "UNKNOWN",
    "meaning": "A transport, execution or integrity failure may follow an admitted verification.",
    "reserved": false,
    "retry_hint": "Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key.",
    "status": [
      400,
      500,
      502
    ]
  },
  "UPSTREAM_UNAVAILABLE": {
    "billing": "UNKNOWN",
    "meaning": "A transport, execution or integrity failure may follow an admitted verification.",
    "reserved": false,
    "retry_hint": "Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key.",
    "status": [
      400,
      500,
      502
    ]
  },
  "USAGE_RECEIPT_INVALID": {
    "billing": "UNKNOWN",
    "meaning": "A transport, execution or integrity failure may follow an admitted verification.",
    "reserved": false,
    "retry_hint": "Reconcile wallet activity and retry only the original case and idempotency key. Do not assume no charge or create a replacement key.",
    "status": [
      400,
      500,
      502
    ]
  },
  "VAULT_BUSY": {
    "billing": "NOT_CAPTURED",
    "meaning": "A bounded admission or concurrency limit refused this request.",
    "reserved": false,
    "retry_hint": "Back off with jitter and retry later; keep the original operation key.",
    "status": [
      429
    ]
  },
  "VAULT_CONFIGURATION_INVALID": {
    "billing": "NOT_CAPTURED",
    "meaning": "Required deployment or provider configuration failed validation before forwarding.",
    "reserved": false,
    "retry_hint": "Correct configuration and service health; do not retry blindly.",
    "status": [
      500,
      502,
      503
    ]
  },
  "VAULT_RESPONSE_INVALID": {
    "billing": "NOT_CAPTURED",
    "meaning": "Required deployment or provider configuration failed validation before forwarding.",
    "reserved": false,
    "retry_hint": "Correct configuration and service health; do not retry blindly.",
    "status": [
      500,
      502,
      503
    ]
  },
  "VAULT_UNAVAILABLE": {
    "billing": "NOT_CAPTURED",
    "meaning": "A dependency was unavailable before verification forwarding.",
    "reserved": false,
    "retry_hint": "Back off with jitter, check service health, and keep the original operation key.",
    "status": [
      503
    ]
  },
  "VOLUME_CAP_REACHED": {
    "billing": "NOT_CAPTURED",
    "meaning": "The offering has reached its rolling authorization volume cap.",
    "reserved": false,
    "retry_hint": "Wait for the rolling 24-hour window.",
    "status": [
      429
    ]
  }
} as const;
export type ErrorCode = keyof typeof definitions;
export class GatewayError extends Error {
  readonly billing: "NOT_CAPTURED" | "UNKNOWN";
  readonly retryHint: string;
  readonly meaning: string;
  constructor(readonly status: number, readonly code: string, readonly details?: unknown) {
    super(code+" (HTTP "+status+")");
    this.name=new.target.name;
    const definition=definitions[code as ErrorCode];
    const valid=definition && (definition.status as readonly number[]).includes(status);
    this.billing=valid?definition.billing:"UNKNOWN";
    this.retryHint=valid?definition.retry_hint:"Reconcile the original operation before retrying.";
    this.meaning=definition?.meaning??"Unknown Gateway error.";
  }
}
export class ActorInvalidError extends GatewayError {}
export class AgentSponsorInvalidError extends GatewayError {}
export class AnswerInvalidError extends GatewayError {}
export class AuthorizationInvalidError extends GatewayError {}
export class BaselineViolationError extends GatewayError {}
export class BudgetExhaustedError extends GatewayError {}
export class BudgetProofInvalidError extends GatewayError {}
export class CaseExpiredError extends GatewayError {}
export class CaseLimitError extends GatewayError {}
export class CaseNotAuthorisedError extends GatewayError {}
export class CaseNotFoundError extends GatewayError {}
export class CatalogueUnavailableError extends GatewayError {}
export class ClaimUnavailableError extends GatewayError {}
export class ConsentAlreadyUsedError extends GatewayError {}
export class ConsentBusyError extends GatewayError {}
export class ConsentCodeInvalidError extends GatewayError {}
export class ConsentConflictError extends GatewayError {}
export class ConsentContactMismatchError extends GatewayError {}
export class ConsentDeliveryInvalidError extends GatewayError {}
export class ConsentDeliveryNotConfiguredError extends GatewayError {}
export class ConsentExpiredError extends GatewayError {}
export class ConsentHolderMismatchError extends GatewayError {}
export class ConsentInvalidError extends GatewayError {}
export class ConsentLockedError extends GatewayError {}
export class ConsentRateLimitError extends GatewayError {}
export class ConsentRequiredError extends GatewayError {}
export class ConsentResendConflictError extends GatewayError {}
export class ConsentResendPendingError extends GatewayError {}
export class ConsentResendTooSoonError extends GatewayError {}
export class ConsentResponseKeyRequiredError extends GatewayError {}
export class ConsentReusedError extends GatewayError {}
export class ConsentScopeLockedError extends GatewayError {}
export class ConsentScopeMismatchError extends GatewayError {}
export class ConsentSendLimitError extends GatewayError {}
export class ConsentSessionCapReachedError extends GatewayError {}
export class ConsentSessionClosedError extends GatewayError {}
export class ConsentWithdrawnError extends GatewayError {}
export class ConsumerNotFoundError extends GatewayError {}
export class CorrectionInProgressError extends GatewayError {}
export class CorrectionReferenceInvalidError extends GatewayError {}
export class CorrectionScopeMismatchError extends GatewayError {}
export class CorrectionSubjectMismatchError extends GatewayError {}
export class CountryNotActiveError extends GatewayError {}
export class CurrencyMismatchError extends GatewayError {}
export class DeliveryCapReachedError extends GatewayError {}
export class DeliveryNotConfiguredError extends GatewayError {}
export class DeliveryProofInvalidError extends GatewayError {}
export class DeliveryUnavailableError extends GatewayError {}
export class DemandAttemptConflictError extends GatewayError {}
export class DemandPlanUnknownError extends GatewayError {}
export class DemandProofInvalidError extends GatewayError {}
export class DisputeNotAwaitingConsentError extends GatewayError {}
export class DisputeNotFoundError extends GatewayError {}
export class DualControlRequiredError extends GatewayError {}
export class EmailFallbackNotReadyError extends GatewayError {}
export class EmailReferenceNotFoundError extends GatewayError {}
export class ErrOutputViolationError extends GatewayError {}
export class ErrResponseOversizeError extends GatewayError {}
export class FreshCorrectionConsentRequiredError extends GatewayError {}
export class GatewayNotRegisteredError extends GatewayError {}
export class HostedConsentRequiredError extends GatewayError {}
export class HumanActionRequiredError extends GatewayError {}
export class HumanRequiredError extends GatewayError {}
export class IdempotencyConflictError extends GatewayError {}
export class InsufficientFundsError extends GatewayError {}
export class InternalError extends GatewayError {}
export class InvalidConfigurationError extends GatewayError {}
export class InvalidContactError extends GatewayError {}
export class InvalidEnvelopeError extends GatewayError {}
export class InvalidKeyError extends GatewayError {}
export class InvalidReferenceError extends GatewayError {}
export class InvalidRequestError extends GatewayError {}
export class InvalidSessionError extends GatewayError {}
export class KeyNotTrustedError extends GatewayError {}
export class ManifestInvalidError extends GatewayError {}
export class MethodNotAllowedError extends GatewayError {}
export class NodeKeyRevokedError extends GatewayError {}
export class NodeUnavailableError extends GatewayError {}
export class NoticePurposeTranslationMissingError extends GatewayError {}
export class NoticeTranslationMissingError extends GatewayError {}
export class NotEligibleError extends GatewayError {}
export class NoMatchError extends GatewayError {}
export class NoOfferingsError extends GatewayError {}
export class OauthDpopReplayError extends GatewayError {}
export class OauthInvalidDpopProofError extends GatewayError {}
export class OauthInvalidTokenError extends GatewayError {}
export class OauthRequiredError extends GatewayError {}
export class OauthTokenRateLimitError extends GatewayError {}
export class OfferingVersionChangedError extends GatewayError {}
export class OnePublisherPerCallError extends GatewayError {}
export class PolicyDeniedError extends GatewayError {}
export class PolicyDowngradeForbiddenError extends GatewayError {}
export class ProgramCatalogueLimitError extends GatewayError {}
export class ProgramInvalidError extends GatewayError {}
export class ProgramRetiredError extends GatewayError {}
export class ProgramUnavailableAtPublisherError extends GatewayError {}
export class ProviderSelectionLockedError extends GatewayError {}
export class ProviderSelectionUnknownError extends GatewayError {}
export class ProviderUnknownError extends GatewayError {}
export class PublisherUnavailableError extends GatewayError {}
export class ReceiptNotFoundError extends GatewayError {}
export class RegimeFloorViolationError extends GatewayError {}
export class ReleaseEvidenceRequiredError extends GatewayError {}
export class RequestProofInvalidError extends GatewayError {}
export class RequestReplayError extends GatewayError {}
export class RequestTooLargeError extends GatewayError {}
export class RequiredOfferingError extends GatewayError {}
export class ResendIdempotencyConflictError extends GatewayError {}
export class ResponseAlreadyConsumedError extends GatewayError {}
export class RouteNotFoundError extends GatewayError {}
export class SandboxOriginMismatchError extends GatewayError {}
export class SessionNotFoundError extends GatewayError {}
export class SettingsCurrencyRequiredError extends GatewayError {}
export class SignedNoticeRequiredError extends GatewayError {}
export class SingleOfferingRequiredError extends GatewayError {}
export class SpendCapReachedError extends GatewayError {}
export class SponsorRequiredError extends GatewayError {}
export class SubjectRefUnknownError extends GatewayError {}
export class TargetSuspendedError extends GatewayError {}
export class TicketInvalidError extends GatewayError {}
export class UnauthenticatedError extends GatewayError {}
export class UncertainDeliveryError extends GatewayError {}
export class UnsupportedMediaTypeError extends GatewayError {}
export class UpdatePendingError extends GatewayError {}
export class UpstreamInvalidError extends GatewayError {}
export class UpstreamUnavailableError extends GatewayError {}
export class UsageReceiptInvalidError extends GatewayError {}
export class VaultBusyError extends GatewayError {}
export class VaultConfigurationInvalidError extends GatewayError {}
export class VaultResponseInvalidError extends GatewayError {}
export class VaultUnavailableError extends GatewayError {}
export class VolumeCapReachedError extends GatewayError {}
const types: Record<string, typeof GatewayError> = {
  "ACTOR_INVALID": ActorInvalidError,
  "AGENT_SPONSOR_INVALID": AgentSponsorInvalidError,
  "ANSWER_INVALID": AnswerInvalidError,
  "AUTHORIZATION_INVALID": AuthorizationInvalidError,
  "BASELINE_VIOLATION": BaselineViolationError,
  "BUDGET_EXHAUSTED": BudgetExhaustedError,
  "BUDGET_PROOF_INVALID": BudgetProofInvalidError,
  "CASE_EXPIRED": CaseExpiredError,
  "CASE_LIMIT": CaseLimitError,
  "CASE_NOT_AUTHORISED": CaseNotAuthorisedError,
  "CASE_NOT_FOUND": CaseNotFoundError,
  "CATALOGUE_UNAVAILABLE": CatalogueUnavailableError,
  "CLAIM_UNAVAILABLE": ClaimUnavailableError,
  "CONSENT_ALREADY_USED": ConsentAlreadyUsedError,
  "CONSENT_BUSY": ConsentBusyError,
  "CONSENT_CODE_INVALID": ConsentCodeInvalidError,
  "CONSENT_CONFLICT": ConsentConflictError,
  "CONSENT_CONTACT_MISMATCH": ConsentContactMismatchError,
  "CONSENT_DELIVERY_INVALID": ConsentDeliveryInvalidError,
  "CONSENT_DELIVERY_NOT_CONFIGURED": ConsentDeliveryNotConfiguredError,
  "CONSENT_EXPIRED": ConsentExpiredError,
  "CONSENT_HOLDER_MISMATCH": ConsentHolderMismatchError,
  "CONSENT_INVALID": ConsentInvalidError,
  "CONSENT_LOCKED": ConsentLockedError,
  "CONSENT_RATE_LIMIT": ConsentRateLimitError,
  "CONSENT_REQUIRED": ConsentRequiredError,
  "CONSENT_RESEND_CONFLICT": ConsentResendConflictError,
  "CONSENT_RESEND_PENDING": ConsentResendPendingError,
  "CONSENT_RESEND_TOO_SOON": ConsentResendTooSoonError,
  "CONSENT_RESPONSE_KEY_REQUIRED": ConsentResponseKeyRequiredError,
  "CONSENT_REUSED": ConsentReusedError,
  "CONSENT_SCOPE_LOCKED": ConsentScopeLockedError,
  "CONSENT_SCOPE_MISMATCH": ConsentScopeMismatchError,
  "CONSENT_SEND_LIMIT": ConsentSendLimitError,
  "CONSENT_SESSION_CAP_REACHED": ConsentSessionCapReachedError,
  "CONSENT_SESSION_CLOSED": ConsentSessionClosedError,
  "CONSENT_WITHDRAWN": ConsentWithdrawnError,
  "CONSUMER_NOT_FOUND": ConsumerNotFoundError,
  "CORRECTION_IN_PROGRESS": CorrectionInProgressError,
  "CORRECTION_REFERENCE_INVALID": CorrectionReferenceInvalidError,
  "CORRECTION_SCOPE_MISMATCH": CorrectionScopeMismatchError,
  "CORRECTION_SUBJECT_MISMATCH": CorrectionSubjectMismatchError,
  "COUNTRY_NOT_ACTIVE": CountryNotActiveError,
  "CURRENCY_MISMATCH": CurrencyMismatchError,
  "DELIVERY_CAP_REACHED": DeliveryCapReachedError,
  "DELIVERY_NOT_CONFIGURED": DeliveryNotConfiguredError,
  "DELIVERY_PROOF_INVALID": DeliveryProofInvalidError,
  "DELIVERY_UNAVAILABLE": DeliveryUnavailableError,
  "DEMAND_ATTEMPT_CONFLICT": DemandAttemptConflictError,
  "DEMAND_PLAN_UNKNOWN": DemandPlanUnknownError,
  "DEMAND_PROOF_INVALID": DemandProofInvalidError,
  "DISPUTE_NOT_AWAITING_CONSENT": DisputeNotAwaitingConsentError,
  "DISPUTE_NOT_FOUND": DisputeNotFoundError,
  "DUAL_CONTROL_REQUIRED": DualControlRequiredError,
  "EMAIL_FALLBACK_NOT_READY": EmailFallbackNotReadyError,
  "EMAIL_REFERENCE_NOT_FOUND": EmailReferenceNotFoundError,
  "ERR_OUTPUT_VIOLATION": ErrOutputViolationError,
  "ERR_RESPONSE_OVERSIZE": ErrResponseOversizeError,
  "FRESH_CORRECTION_CONSENT_REQUIRED": FreshCorrectionConsentRequiredError,
  "GATEWAY_NOT_REGISTERED": GatewayNotRegisteredError,
  "HOSTED_CONSENT_REQUIRED": HostedConsentRequiredError,
  "HUMAN_ACTION_REQUIRED": HumanActionRequiredError,
  "HUMAN_REQUIRED": HumanRequiredError,
  "IDEMPOTENCY_CONFLICT": IdempotencyConflictError,
  "INSUFFICIENT_FUNDS": InsufficientFundsError,
  "INTERNAL": InternalError,
  "INVALID_CONFIGURATION": InvalidConfigurationError,
  "INVALID_CONTACT": InvalidContactError,
  "INVALID_ENVELOPE": InvalidEnvelopeError,
  "INVALID_KEY": InvalidKeyError,
  "INVALID_REFERENCE": InvalidReferenceError,
  "INVALID_REQUEST": InvalidRequestError,
  "INVALID_SESSION": InvalidSessionError,
  "KEY_NOT_TRUSTED": KeyNotTrustedError,
  "MANIFEST_INVALID": ManifestInvalidError,
  "METHOD_NOT_ALLOWED": MethodNotAllowedError,
  "NODE_KEY_REVOKED": NodeKeyRevokedError,
  "NODE_UNAVAILABLE": NodeUnavailableError,
  "NOTICE_PURPOSE_TRANSLATION_MISSING": NoticePurposeTranslationMissingError,
  "NOTICE_TRANSLATION_MISSING": NoticeTranslationMissingError,
  "NOT_ELIGIBLE": NotEligibleError,
  "NO_MATCH": NoMatchError,
  "NO_OFFERINGS": NoOfferingsError,
  "OAUTH_DPOP_REPLAY": OauthDpopReplayError,
  "OAUTH_INVALID_DPOP_PROOF": OauthInvalidDpopProofError,
  "OAUTH_INVALID_TOKEN": OauthInvalidTokenError,
  "OAUTH_REQUIRED": OauthRequiredError,
  "OAUTH_TOKEN_RATE_LIMIT": OauthTokenRateLimitError,
  "OFFERING_VERSION_CHANGED": OfferingVersionChangedError,
  "ONE_PUBLISHER_PER_CALL": OnePublisherPerCallError,
  "POLICY_DENIED": PolicyDeniedError,
  "POLICY_DOWNGRADE_FORBIDDEN": PolicyDowngradeForbiddenError,
  "PROGRAM_CATALOGUE_LIMIT": ProgramCatalogueLimitError,
  "PROGRAM_INVALID": ProgramInvalidError,
  "PROGRAM_RETIRED": ProgramRetiredError,
  "PROGRAM_UNAVAILABLE_AT_PUBLISHER": ProgramUnavailableAtPublisherError,
  "PROVIDER_SELECTION_LOCKED": ProviderSelectionLockedError,
  "PROVIDER_SELECTION_UNKNOWN": ProviderSelectionUnknownError,
  "PROVIDER_UNKNOWN": ProviderUnknownError,
  "PUBLISHER_UNAVAILABLE": PublisherUnavailableError,
  "RECEIPT_NOT_FOUND": ReceiptNotFoundError,
  "REGIME_FLOOR_VIOLATION": RegimeFloorViolationError,
  "RELEASE_EVIDENCE_REQUIRED": ReleaseEvidenceRequiredError,
  "REQUEST_PROOF_INVALID": RequestProofInvalidError,
  "REQUEST_REPLAY": RequestReplayError,
  "REQUEST_TOO_LARGE": RequestTooLargeError,
  "REQUIRED_OFFERING": RequiredOfferingError,
  "RESEND_IDEMPOTENCY_CONFLICT": ResendIdempotencyConflictError,
  "RESPONSE_ALREADY_CONSUMED": ResponseAlreadyConsumedError,
  "ROUTE_NOT_FOUND": RouteNotFoundError,
  "SANDBOX_ORIGIN_MISMATCH": SandboxOriginMismatchError,
  "SESSION_NOT_FOUND": SessionNotFoundError,
  "SETTINGS_CURRENCY_REQUIRED": SettingsCurrencyRequiredError,
  "SIGNED_NOTICE_REQUIRED": SignedNoticeRequiredError,
  "SINGLE_OFFERING_REQUIRED": SingleOfferingRequiredError,
  "SPEND_CAP_REACHED": SpendCapReachedError,
  "SPONSOR_REQUIRED": SponsorRequiredError,
  "SUBJECT_REF_UNKNOWN": SubjectRefUnknownError,
  "TARGET_SUSPENDED": TargetSuspendedError,
  "TICKET_INVALID": TicketInvalidError,
  "UNAUTHENTICATED": UnauthenticatedError,
  "UNCERTAIN_DELIVERY": UncertainDeliveryError,
  "UNSUPPORTED_MEDIA_TYPE": UnsupportedMediaTypeError,
  "UPDATE_PENDING": UpdatePendingError,
  "UPSTREAM_INVALID": UpstreamInvalidError,
  "UPSTREAM_UNAVAILABLE": UpstreamUnavailableError,
  "USAGE_RECEIPT_INVALID": UsageReceiptInvalidError,
  "VAULT_BUSY": VaultBusyError,
  "VAULT_CONFIGURATION_INVALID": VaultConfigurationInvalidError,
  "VAULT_RESPONSE_INVALID": VaultResponseInvalidError,
  "VAULT_UNAVAILABLE": VaultUnavailableError,
  "VOLUME_CAP_REACHED": VolumeCapReachedError,
};
export function errorForResponse(status: number, payload: unknown): GatewayError {
  const body=payload && typeof payload==="object"?payload as Record<string,unknown>:{};
  const code=typeof body.error==="string" && /^[A-Z_]{1,64}$/.test(body.error)?body.error:"INVALID_RESPONSE";
  return new (types[code]??GatewayError)(status,code,body.details);
}
export function errorForItem(item: {status: string; error?: string}): GatewayError {
  const error=errorForResponse(200,item);
  if(item.status==="UNAVAILABLE" && item.error && item.error in definitions){
    Object.defineProperty(error,"billing",{value:"NOT_CAPTURED"});
    Object.defineProperty(error,"retryHint",{value:definitions[item.error as ErrorCode].retry_hint});
  }
  return error;
}
