# Thirty-minute cases and consumer purpose declarations

A case expires 30 minutes after you create it. The returned case_id and case_handle are the same opaque, server-minted value, and expires_at is the exact UTC epoch deadline. Pending consent keeps its independent 15-minute deadline and code validity; opening a case does not extend an existing consent session.

Keep the case handle with the authenticated user or agent that opened it. The Gateway checks its signature, owner and expiry. A handle contains no contact or subject reference. If it expires, open a new case and obtain the required authorisation again.

## Purpose ownership and coherent admission

A consumer ADMIN or COMPLIANCE member declares purposes from the governed vocabulary in the console's Declared verification purposes panel. Other organisation members may read the declaration. Changes use an expected revision, recheck membership inside the save transaction, and append immutable registry and organisation audit records. Cross-tenant access, stale edits, missing CSRF and ungoverned purposes are refused.

The human API is GET/PUT /v1/orgs/{org}/purposes. PUT accepts expected_revision and purposes, where an empty array explicitly withdraws all purposes. The machine POST /v1/consumer/purposes/check is bound to its authenticated consumer; it cannot declare or change purposes.

The Gateway resolves the subject in the consumer vault, checks the current declaration and offering policy, then creates the case. Undeclared purposes return HTTP 403 PURPOSE_NOT_DECLARED. Unknown subjects still stop before downstream control-plane traffic. Discovery reports purpose eligibility; consent admission and each new exchange recheck the current declaration in Switchboard. Revocation therefore applies to already opened or approved cases that have not executed. Completed exact retries retain the original signed answer and charge without new execution.

Declare your purposes before opening the first case. A new organisation starts with none. Repeat the required declarations and go-live checks for production.
