# Signed consent delivery and hosted approval

extends the shipping Consent Service, Gateway and Publisher Node protocol. It uses the same signed offering, policy resolver and notice renderer as Studio preview. The explicit local operator lab retains legacy notices; deployed configurations require signed notice bundles. Production access remains locked behind the later release gates.

## Notice and token contract

The Consent Service freezes the selected locale, publisher and consumer names, purpose, code-free hosted notice, template digests and offering membership when the session starts. Identical bundles share one rendered message; different bundles retain their own signed text. Substitution is one pass and plain text. SMS validates actual encoded length and declared variable limits before dispatch; overflow offers email and never truncates a message. Missing translations fail before session creation or delivery.

The signed token records the canonical hosted-text hash, locale, every template ID/digest and its exact offering membership, plus the initiating actor. Gateway and Node independently compare these bindings with the publisher-signed offerings. Codes are substituted only into delivery messages and are absent from the frozen bundle and public notice page. The public page escapes HTML and sends no-store, no-referrer, restrictive CSP and frame protection.

## Hosted consent for consumer apps

Create the case with `hosted_consent: true` in `POST /v1/cases`, then call `POST /v1/cases/{id}/consent` with the selected scope. Opencheque sends the private invitation to the beneficiary’s registered contact. Both a normal browser and a native app’s HTTPS WebView can load that invitation as their top-level page. Keep the original HTTPS origin and navigation intact. The beneficiary reviews the notice, confirms their contact and submits their decision directly to Opencheque.

Obtain the hosted consent HTTPS origin from the installation operator. The beneficiary’s device needs to reach and trust it. Validate a delivered invitation on the intended network before enabling mobile clients.

Use the ordinary case status endpoint to learn the result. The case response carries no invitation capability or approval code. Keep gateway credentials on the consumer backend, and keep private invitation URLs out of logs and analytics. Existing clients that omit the option retain their existing flow. Agent-initiated cases always use hosted consent.

## Human consent for agent requests

An agent-started case sends an invitation containing a private, random 128-bit capability link through the registered publisher SMS route or the Consent Service email adapter. It creates no usable OTP until a human confirms the contact on that page. The Gateway and MCP responses expose status, never the capability or code. The existing app-token verification shortcut is also refused for agent-started sessions.

The page shows the full notice, a masked contact hint and optional offerings. A human confirms the proposed contact and can remove optional items before the first code. Required items cannot be removed, empty selections are refused and subsequent sends cannot widen or change the selected scope. Confirmation rechecks the currently admitted offerings and effective policy. Exact-origin POST checks protect confirmation, code verification, fallback and decline. Five combined failed contact/code attempts lock the session.

For phone consent the page offers email after 30 seconds, or immediately when delivery cannot be attempted. The human supplies the email and proves possession with a fresh code; the old SMS code is invalid. The invitation and all code sends share the three-send session budget. Publisher delivery remains sealed through Switchboard. The existing source eligibility rules apply to the ultimately proved contact, including tenure, verification and holder status.

A per-case Gateway public encryption configuration travels inside the sealed session request. On approval the Consent Service returns the proved contact in a padded encrypted update bound to the signed token's identifier and contact binding. Only that Gateway case can decrypt it. The Gateway permits the original contact or the explicit phone-to-email fallback, validates all token scope and actor fields, and seals the approved contact to the Publisher Node. Neither the agent nor Switchboard receives the plaintext contact or update.

## Lifetime and custody

Only encrypted pending request material is persisted for restart-safe hosted confirmation. It includes the proposed contact and secondary inputs and is sealed to the Consent Service key with the shared protocol suite. Plaintext is request-local; secret strings are zeroized where owned. Approval or decline erases this encrypted pending request. The cleanup worker clears pending request/OTP material, rendered notices and frozen template bundles at the 15-minute pending-session deadline. Approved sessions retain their code-free notice bindings and encrypted Gateway contact update until the signed approval expires, allowing delayed status polling to recover the proved contact; cleanup then erases those transient fields. Long-lived records retain bindings and signed token metadata, not codes or inputs.

Pending sessions expire after 15 minutes. Codes expire after 10 minutes or the session deadline, whichever comes first. Approval validity is the strictest selected offering policy. The Gateway bills and evaluates only the subset actually approved, while central single-use consent enforcement and withdrawal remain mandatory.

The bundled hosted invitation/UI supports English and French when the complete presentation pack and signed notice translations are activated (CFG-05). Unsupported or incomplete locales are refused before delivery. Private capabilities must be redacted from ingress/access logs and excluded from analytics and third-party assets.

## Hosted send retries

The shipping hosted page supplies an idempotency key for each confirmation/resend or email fallback. The Consent Service stores a keyed, domain-separated request tag in the same transaction as the send-count/code transition. Exact retries acknowledge the existing transition without another message or budget increment, including after restart; reusing the key with different contact, selection or operation returns RESEND_IDEMPOTENCY_CONFLICT.

Only an opaque operation ID/kind is kept in browser session storage, under a hash of the page path. No contact, code or capability is copied into that record. A response loss retains the operation key until the server acknowledges it or status confirms the same transition. If session storage is unavailable, the page still retains the key in memory; reload recovery then depends on reading current server state. The UI uses the server resend deadline and never automatically sends another code.

Legacy direct callers may omit idem for compatibility; they do not receive the new retry guarantee. Integrations should always supply a unique key before forwarding and preserve the same body/key until reconciled. Request tags are erased at session expiry. The state transition and external provider submission cannot form a single database transaction: a process failure between them can leave an admitted send without delivery. Retrying that key does not dispatch again; a deliberate later resend within the remaining allowance is the recovery path. Consent fees still require confirmed provider submission.

The invitation, first approval code and fallback together exhaust the three-send allowance. Email fallback after a successfully submitted invitation/code does not create another flat session fee. A delivered message is not evidence that a source record exists. The selected contact must still satisfy the publisher's holder/eligibility policy, and changing it never substitutes the original case's private verification inputs.

## Explicit withdrawal

Opening a withdrawal link is read-only. The beneficiary confirms a localized
form; the hosted invitation's Decline action likewise requires confirmation and
supports cancellation. Success is shown only after central revocation is durable.
Switchboard unavailability leaves the approval unchanged locally and returns a
failure so the beneficiary can retry. An unused revoked grant cannot reach a
publisher, including a request prepared before withdrawal but admitted afterward.
Already completed checks and exact completed retries retain their existing result.

A withdrawal prevents subsequent exchange under the withdrawn approval. Ask for a fresh beneficiary decision before another verification.
