# Thirty-minute cases and consumer purpose declarations

gives each case a 30-minute lifetime from successful creation. The returned case_id and case_handle are the same opaque, server-minted value, and expires_at is the exact UTC epoch deadline. Pending consent keeps its independent 15-minute deadline and code validity; opening a case does not extend an existing consent session.

Case handles use the shared oc-core Ed25519 implementation. They bind a random identifier, expiry and actor class to the Gateway signer and consumer. They carry no contact, input or subject reference, fit the existing 128-character reference limit, and cannot be extended or converted between human and agent by editing them. Private case data is bounded in memory and erased by a one-second cleanup loop after expiry. Handle validation returns CASE_EXPIRED even after that private state has been erased or the Gateway restarted with its retained key. An unexpired case lost on restart is CASE_NOT_FOUND; it must be opened again. A forged handle is CASE_NOT_FOUND, and an agent cannot inspect a human case.

## Purpose ownership and coherent admission

A consumer ADMIN or COMPLIANCE member declares purposes from the governed vocabulary in the console's Declared verification purposes panel. Other organisation members may read the declaration. Changes use an expected revision, recheck membership inside the save transaction, and append immutable registry and organisation audit records. Cross-tenant access, stale edits, missing CSRF and ungoverned purposes are refused.

The human API is GET/PUT /v1/orgs/{org}/purposes. PUT accepts expected_revision and purposes, where an empty array explicitly withdraws all purposes. The machine POST /v1/consumer/purposes/check is bound to its authenticated consumer; it cannot declare or change purposes.

The Gateway resolves the subject in the consumer vault, checks the current declaration and offering policy, then creates the case. Undeclared purposes return HTTP 403 PURPOSE_NOT_DECLARED. Unknown subjects still stop before downstream control-plane traffic. Discovery reports purpose eligibility; consent admission and each new exchange recheck the current declaration in Switchboard. Revocation therefore applies to already opened or approved cases that have not executed. Completed exact retries retain the original signed answer and charge without new execution.

New organisations start with no declaration. Local sandbox fixture bootstrap can initialise only explicit Consumer.purposes from its data pack and never overwrite a saved revision. Kubernetes deployments must use the authenticated human declaration flow; seed catalog data is not an implicit grant. Production agreements and go-live admission remain NKY-03/R2 and are not inferred from a sandbox declaration.
