# Wallet admission and consent billing

The Gateway applies wallet, client and consent-session limits before a paid verification. Rehearse funding and billing with synthetic USD in the sandbox.

## Credit and verification

Available balance is cash balance + approved credit line - all in-flight
reservations. A credit facility is not a cash receipt or a ledger top-up.
Only a separately provisioned FINANCE_OPERATIONS operator can change it, with
CSRF, an expected revision, a bounded reason code and an audit event. Reductions
cannot invalidate existing debt or reservations. Tenant administrators cannot
grant themselves credit.

Verification captures remain conditional on valid publisher usage receipts.
Unavailable items do not charge; partial responses capture only answered items.
Completed exact retries reuse the stored response. Requests reserve funds under
the wallet lock; cap checks precede the funds check. HTTP 429/402 refusals do not
forward to the publisher.

Exchange reservations have a 30-second lifetime, longer than the 10-second
upstream timeout. Expiry, failure and settlement acquire the same wallet lock.
A late publisher response cannot capture after release. Startup recovery retains
the existing single-active-relay contract; multi-replica ownership/HA is a
separate qualification requirement.

## Consent sessions

Each currency has an audited consent_fee_minor platform setting in operator
settings. Migrated configurations default to zero; introducing a nonzero tariff
requires an explicit operator change. The fee and settings revision freeze on
first admission for the session.

Before sending, the relay requires cap headroom and available funds for both
the session fee and the selected verification price. It reserves only the fee;
verification obtains its own reservation when requested. This is not a promise
that a later verification will be admitted after intervening spending or policy
changes.

A successful configured SMTP/SMS submission, or an explicit sandbox inbox/sink
submission, records a content-free send confirmation in Consent Service storage.
That durable outbox settles one fee for the session. Invitations, multiple
notice messages, resends and SMS-to-email fallback reuse it. There is no
additional fallback fee; publisher SMS transport costs remain the publisher's.

The relay posts a balanced consumer wallet debit and platform:consent_revenue
credit for a nonzero fee. Retries and concurrent settlement callbacks cannot
create another posting. A relay outage retains the reservation and outbox for
reconciliation. A session with no confirmed send releases its reservation after
expiry plus a 30-second grace period for bounded delivery calls.

Provider acceptance is not handset delivery. Provider acceptance and the local
confirmation commit cannot be atomic: a crash or lost acknowledgement between
them is unconfirmed and is not billed automatically. Resolving it requires the
provider's submission/delivery evidence. Settlement retry never resends a message.
No contact, code, notice text or beneficiary input enters the billing boundary.

## Shared refusal rules

Consent preflight, first delivery, resend/hosted delivery and verification use
the same cap calculations. Confirmed consent fees and pending fee reservations
count alongside verification captures and reservations. Authenticated client
identity and generation bind the client cap; revocation applies before another
forward. Agent credentials must retain their signed agent identity when
starting consent.

SMS confirmation uses a signed publisher submission receipt sealed to the
Consent Service with the existing oc-core HPKE protocol. The relay's uniform
delivery acknowledgement never authorizes a fee. Status queries are signed,
nonce-bound and authenticated; known and unknown message identifiers return
equal-size encrypted envelopes with the same response floor. The publisher
persists submission state without retaining message plaintext. The Consent
Service durably retries receipt retrieval across restarts and atomically records
confirmation before fee settlement. It retains an unresolved SMS reservation
until reconciliation, with a 24-hour deadline after message expiry for receipt
retrieval; an outcome still unresolved at that reconciliation releases without a
charge. A prolonged Consent Service outage retains the reservation until recovery. Provider acknowledgement loss remains unconfirmed.

## Consumer finance activity

GET /v1/orgs/{org}/wallets returns cash, credit, in-flight and available amounts,
plus the current consent tariff and settings revision. The tariff is a quote
for new sessions; existing fees retain their frozen amount.

GET /v1/orgs/{org}/wallet/transactions accepts environment (sandbox by default),
limit (1–100) and before (the returned opaque decimal posting cursor). It returns
all accounts in each balanced posting group, with funding, ticket or session
references and per-offering identifiers. GET /v1/orgs/{org}/wallet/inflight uses
an after cursor and exposes reservations without beneficiary data. Both enforce
current tenant membership. Cursor pagination does not skip or duplicate older
postings when new rows are appended.

The console refreshes open latest-activity views every 20 seconds while visible.
Historical pages stay stable until Show latest is selected. Reservation
reconciliation timestamps are operational deadlines, not a guarantee that an
unavailable service has already released its hold.


## spend controls

Organisation finance administrators can set daily and calendar-month caps and
edit or revoke API/agent clients from the wallet console. Client creation and
credential rotation remain developer/administrator operations. Every mutation
requires a human session, CSRF and current membership; organisation changes and
the shipping client editors use revision checks. The legacy client PATCH accepts
an omitted revision for compatibility; integrations should supply it.

All periods use UTC. Captured verification and consent fees count by capture time;
all pending reservations count in both windows, including reservations admitted
before a boundary. Effective organisation caps are the lower of the tenant
override and platform ceiling. A null organisation override inherits the ceiling.
Agent calls additionally obey platform agent daily/monthly ceilings. Zero stops
new paid admissions; lowering a cap never cancels an already admitted settlement.
Production remains locked.

Each client also has a bounded agent consent-session quota per UTC day (default
1,000; zero disables new agent sessions). The wallet transaction serializes the
quota check and session reservation, including zero-fee sessions. Admitted
sessions count even if no send succeeds and their reservation later releases.
Resends and completion of an existing session do not create another quota entry.
Rotation preserves usage; revocation blocks new sends/exchanges. Existing
publisher/contact/prefix delivery-abuse limits remain independently enforced.

Monthly settings migrate to an explicit compatibility ceiling of 1,000,000,000,000
minor units; operators and tenant finance should configure appropriate budgets.

An initial delivery refused at the final admission check records its 402/429
refusal durably. Retrying that case returns the same refusal instead of a false
pending state. After resolving the limit/funding condition, create a fresh case.
Preflight refusals that have not created a Consent Service session remain
retryable on the same case. No refusal sends a message or captures a fee.
