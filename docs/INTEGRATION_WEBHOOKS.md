# Integration webhooks

Register an organisation endpoint from Console → Notifications or POST /v1/orgs/{org}/webhooks with an HTTPS URL and events: consent.session.updated, wallet.low_balance and offering.changed. ADMIN, PLATFORM_ENGINEER, DEVELOPER and FINANCE may manage endpoints. Human mutations require the existing session/CSRF boundary. A one-time signing_secret is returned on creation/rotation; store it in the consumer's secret provider and never in browser storage, source or logs. Listing endpoints does not return it.

The console's test action queues webhook.test through the same durable dispatcher, signature and delivery log. Email subscriptions use the existing mail adapter. Endpoint URLs must use HTTPS port 443 without credentials, query or fragment. DNS addresses are checked and pinned for each delivery; redirects are refused. Explicit development-only private-domain allowances do not apply to production.

## Events and privacy

Each body has v, id, type, organisation_id, environment, created_at and data. The data object contains resource_id and status. The program.retiring event also carries retire_at, and coverage.changed carries the coverage snapshot. A consent resource is its opaque session identifier; a wallet resource is the consumer organisation; an offering resource is its catalogue identifier. No contact, OTP, notice, consent token, answer, balance or private source row is included.

- consent.session.updated is emitted from the durable Consent Service lifecycle for PENDING, APPROVED, DECLINED and EXPIRED.
- wallet.low_balance is opt-in. Finance/Admin sets threshold_minor through GET/PUT /v1/orgs/{org}/wallet/alerts, with environment=sandbox and expected_revision. Null disables it. The finance wallet panel exposes the same control. Subscribe to the event separately. The worker checks available cash + approved credit − all reservations against the threshold, under the wallet lock, and atomically records a notice and a rolling 24-hour cooldown per organisation/threshold. It evaluates batches of up to 100 wallets. A brief threshold crossing between evaluations is not guaranteed to produce an alert. Threshold changes, disabling/re-enabling and restarts do not bypass the existing cooldown for that threshold.
- offering.changed invalidates cached catalogue metadata on publication, canary admission changes, binding/registration invalidation, regime notice/replacement and publisher liveness changes. The publisher receives its event; enabled consumer/BOTH subscriptions in the same region receive content-free copies through durable, keyset-paged fanout (100 organisations per batch). Subscriptions created after the source event are not entitled to historical replay. AVAILABLE describes a liveness change; it does not establish canary admission or eligibility. Re-read the catalogue and enforce current purpose/commercial policy.

required a working low-balance producer, so threshold API/UI and cooldown support were brought forward from the later story. No production gate is unlocked by this dependency work.

The historical offering.status registration name is accepted as an alias and stored as offering.changed. Existing subscriptions migrate to the new name. Already queued legacy bodies/signatures are immutable and may still arrive during their retry window; receivers with existing subscriptions should accept both until that queue drains.

## Delivery history

Open **Notifications and webhooks → View delivery history** in the organisation console. **Load more** continues from the last visible delivery. The endpoint list shows active destinations first.

API clients can call `GET /v1/orgs/{org}/notifications/deliveries`. Each page contains up to 100 deliveries. When `next_cursor` is present and non-null, send its `before`, `event_id` and `endpoint_id` fields together as query parameters for the next page. Multiple endpoints can receive the same event in the same second. Passing only `before` retains the older timestamp filter and returns deliveries strictly earlier than that second.

## Authenticating delivery

The header X-Opencheque-Signature is sha256= followed by lowercase hex HMAC-SHA256 over the **exact raw HTTP body**, using the base64url-decoded per-endpoint signing secret. X-Opencheque-Event-Id must equal the authenticated body's id.

Python receiver core, before parsing JSON or doing business work:

    import base64, hashlib, hmac
    secret = base64.urlsafe_b64decode(stored_secret + "=" * (-len(stored_secret) % 4))
    expected = "sha256=" + hmac.new(secret, raw_body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, supplied_signature):
        reject_unauthenticated_request()

Bound the incoming body and header sizes. After authentication, validate v, type, organisation_id, environment, id and the finite data shape. Atomically deduplicate the event ID with the application's durable work record before acknowledging 2xx. Reject wrong-tenant/environment events even if infrastructure has accidentally reused a secret. The signature must never be checked over reserialized JSON.

Deliveries are **at least once**, with exponential backoff from 30 seconds to one hour and a 24-hour delivery deadline. The dispatcher leases work and resumes after restart; retries preserve the event ID, body and signature. Concurrent events and retries can arrive out of order. Re-read authoritative state before changing business decisions. Do not apply a five-minute replay cutoff that rejects legitimate next-day retries; maintain durable ID deduplication across the retry window. Do not treat a webhook as a bearer grant or proof that an offering is usable.

Rotation/disable cancels pending delivery records; an already transmitted request may still reach the receiver. Coordinate receiver key rollover accordingly. Durable offering fanout creates one tenant event per source event and survives checkpoint replay. Delivery logs expose outcome codes and attempt metadata, not response bodies.
