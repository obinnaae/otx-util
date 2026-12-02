# Sandbox onboarding and wallets

Verified consumer or BOTH signup creates the organisation, its ADMIN membership, separate sandbox and production wallet rows, and a 100,000-minor-unit sandbox grant in one PostgreSQL transaction. The grant uses the same balanced ledger and wallet used by Exchange captures. A failed transaction exposes none of that partial state. Concurrent or repeated verification of the same signup challenge cannot issue another grant.

The console shows the developer checklist, sandbox balance, reserved funds and available funds. API clients and Gateway enrollment follow the contract. CS obtains the registered organisation name from authenticated Switchboard identity, snapshots it into the consent session, and uses that name in the notice and delivery. A new tenant therefore needs no additions to static consumer/key lists in the other services.

## Environment and currency

Wallet uniqueness is (consumer_id, environment). All currently enabled exchange admission, reservation, capture, failure and restart-recovery paths explicitly select sandbox. The production wallet is locked, starts at zero, and has no selected currency. A database constraint prevents an unconfigured wallet from holding or reserving funds. Production funding and OAuth client creation remain unavailable.

The deployment's platform policy supplies sandbox_currency. The development data pack and every new sandbox wallet use USD, independently of country. A minor unit is one cent; synthetic credits still have no cash value. Amounts are integer minor units; there is no conversion or floating-point accounting. Test credits have no cash value. USD configuration and production gates must be completed before future production funding can be enabled; a zero production wallet is not permission to make production calls.

On upgrade, the service backfills missing consumer wallets in bounded batches. Existing sandbox wallets retain their exact balances and historic funding; a restart never grants another 100,000 units. A consumer signed up before automatic funding receives one audited grant only when its sandbox wallet is absent. Existing currencies are preserved.

## Free test top-ups

- GET /v1/orgs/{org}/wallets: organisation-scoped balances and environment state.
- GET /v1/orgs/{org}/wallet/top-ups: the latest 100 test funding records.
- POST /v1/orgs/{org}/wallet/top-ups: ADMIN or FINANCE only, with browser CSRF protection.

POST body:

```json
{
  "environment": "sandbox",
  "amount_minor": 100000,
  "idem": "a-unique-funding-intent"
}
```

The amount must be a positive integer, at most 100,000,000 minor units per request. The idempotency key is 1–128 ASCII letters, digits, hyphens or underscores. Repeating an identical intent returns the original settled record; changing its amount or colliding with the signup-grant operation returns 409. Idempotency survives restart.

A wallet lock serializes simultaneous credits and spending. Each credit commits its balance update, two opposing ledger postings, funding record, audit event and content-free wallet.topup_settled notification together. Funding does not change organisation, client or agent spend caps. Only sandbox can be credited through this endpoint; no payment adapter or real payment is invoked.

The console retains the intent key when a response is lost, so retrying cannot double-credit the wallet. Developer users can inspect balances and funding history but cannot top up. Funding history is explicitly test funding, not a production invoice or payment receipt.
