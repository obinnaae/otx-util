# Sector programs and beneficiary-selected verification

A beneficiary chooses the organisation that holds their account. A custodian can take a signed program proposal, reuse its contact index and publish a compatible offering through the regular admission process. The Nigeria example prices the tenure check at USD 0.20 and estimates USD 0.14 in publisher royalties. Its market shares, sources of customer records, notices, identities and funds are synthetic. ·

## Choose a provider before sending consent

The existing caller-selected API continues to accept a publisher and its offering or program IDs. To ask the beneficiary to choose, open a Gateway case with one program ID, its purpose and the consumer-owned subject reference. Omit the publisher ID. The Gateway returns a case handle in `AWAITING_PROVIDER`. The application’s authenticated backend can obtain a fragment link at `GET /v1/cases/{id}/provider-link`. Deliver that link through the human application session. An MCP agent receives the case handle and can poll the status. The human selection capability stays with the application and beneficiary.

An embedded application can supply `providerSelection` to the TypeScript consent component. Its `options(country?)` and `select(country, brandId)` callbacks call the application backend, which uses the typed Gateway methods for `provider-options` and `provider-choice`. The component takes a localized list of country options. Pass a null brand ID for “My provider isn’t listed”. Both interfaces use the same server-side choice and then the existing consent review, delivery, approval and verification operations. [Gateway contract](../api/gateway.openapi.json) · [Component](../sdk/typescript/src/consent.ts)

The Gateway resolves the contact inside the consumer boundary and suggests a country from the phone calling code locally. For an email the beneficiary chooses the country. A REST vault must accept `{"subject_ref":"…","projection":"routing_contact"}` and return exactly `subject_ref`, `contact_kind` and `contact_value`. The ordinary publisher-scoped lookup still supplies its secondary fields. When the selected publisher has no vault entry, the Gateway can send the ordinary contact-only check to that publisher. The node’s normal negative-answer rules apply. If the two projections disagree about the contact, the Gateway stops.

The Switchboard groups public brands by the program’s current compatible offerings, node health, consumer eligibility and serving gates. It receives country, program and brand. A missing required item ends selection before delivery or a charge. Missing optional item IDs appear in `unavailable_items` and stay outside the signed consent scope. An available choice binds the whole verification to one publisher. The hosted page supports English and French, keyboard selection and mobile widths.

## Public operator directory

The public carrier directory supports discovery. A listed brand can be a prospect. Participation and activation require independent verification in the installation.

A publisher Admin or Product Owner submits its country, brand ID, name and domain under **Sector programs → Claim a brand**. For a known carrier the domain must satisfy both organisation ownership and the registry’s verified authority. Conflicts and missing domain evidence go to the exception handler, who records the digest of supporting evidence. A separate claim can proceed while another is under review.

## Request, propose and adopt

1. A consumer requests an interface with its class and purpose. The Program Owner reviews requests, authors the item interfaces and uploads a revision under **Proposal review**. Counsel reviews the notices on that exact revision. Publishing requires a different authorised principal. The server runs claim lint, bounded-output and entropy checks, fixture simulations, and both read-only HTTP mappings before signing the proposal.
2. A Partner Manager can invite a custodian. The custodian can start adoption or record a structured decline. Choosing `LATER` requires a future date and creates a follow-up task.
3. The custodian downloads the signed kit. Each item includes a claim draft, vectors, notice and commercial terms, DDL for PostgreSQL, SQL Server, Oracle, MySQL and DB2, and mappings for operator-owned TM Forum-shaped and CAMARA-shaped read-only endpoints. The publisher pins the Switchboard signing root in its node configuration and keeps its own signing key in its trust boundary.
4. Generate the delta in a fresh directory. Review the generated SQL or mappings, bind them to the real source and install the private synthetic canary cases. The node runs the tests with its read-only credentials. A telco phone offering requires eight scenario classes, including recent SIM swap.

~~~sh
oc claim adopt node.json adoption-kit.jws odbc adoption-delta
oc connect validate deployed-binding.json
oc connect test --privileges deployed-binding.json
oc claim adopt --test node.json private-synthetic-cases.json signed-report.json
~~~

5. **Prepare sandbox offering** creates and assesses the custodian-scoped draft. The regular Claim Studio export and publication flow accepts the custodian’s signed manifest. Lower prices, shorter approvals and narrower allowed audiences can use the kit approval. Loosened terms enter review. A node becomes visible after a fresh signed challenge, the required timing and privacy checks, and a valid delivery test. Production also applies the existing organisation, agreement, promotion and serving controls. OIDC roles, mounted key files and the existing secret-operator configuration continue to supply identity and signing roots.

## Coverage, version changes and demand

Governance installs a revisioned market-share policy at `PUT /v1/governance/sector-markets/{family}/{country}`. Set `shares_bps` by verified brand ID, the public HTTPS source and observation date, active and generally available thresholds, and monthly demand thresholds. Shares sum to at most 10,000 basis points. Production rejects policies labelled synthetic. An unconfigured market displays unmeasured coverage. Each published program ID pins one family, version and country.

A coverage subscription delivers `coverage.changed` through the existing notification service. The signed webhook includes the current percentage in basis points, tier, market date and live publisher IDs. It responds to admission, pause, lapse and recovery. Minor upgrades run a fresh source-backed canary before routing changes. A failed trial records rollback and leaves the previous pin available. Once the source is repaired, the custodian can retry the upgrade checks from its adoption panel. A breaking major needs a published retirement date. Consumers resolving an old pin and subscribed organisations receive the retirement notice. A newer pin awaiting publisher adoption returns `UPDATE_PENDING`. An expired pin returns `PROGRAM_RETIRED`.

Production demand requires a verified consumer, current agreements and declared purpose. The Switchboard sends a five-minute signed plan directly to the Consent Service. The Gateway supplies the opaque attempt and private contact to Consent. Only Consent holds the keyed 30-day deduplication tag. The witness commits the comparison and signed outbox receipt together. Retried delivery has one audit effect per attempt and missing item. The event records the hour, program and version, reason, class, purpose, jurisdiction, attribution and contact-verification flag. An unlisted provider has no custodian attribution. Sandbox calls generate zero demand.

After a UTC month closes, a publisher can download its signed summary and CSV. A Partner Manager can obtain a prospect report under **Partner follow-up**. The report declares the audit cutoff, historical coverage when available, currency and a SHA-256 CSV digest. The cutoff permits an independent audit recount. Delayed signed receipts create an archived supplemental revision. CSV aliases are scoped to a report. Sparse segments with fewer than three consumers are merged. A named consumer must have opted in and belong to a qualifying segment in a publisher report. Prospect reports contain aggregate royalties and pseudonymous events. Multi-item proposals specify item-level royalties that sum to the program estimate.
