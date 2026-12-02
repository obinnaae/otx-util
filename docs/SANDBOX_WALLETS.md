# Sandbox onboarding and wallets

Open **Funds** for the Consumer account and select **sandbox**. Check the posted signup grant and available USD balance. A standard grant of 100,000 minor units is USD 1,000.00 in synthetic funds. Use the amount actually posted to your account.

The console shows the developer checklist, sandbox balance, reserved funds and available funds. API clients and Gateway enrollment follow the contract. CS obtains the registered organisation name from authenticated Switchboard identity, snapshots it into the consent session, and uses that name in the notice and delivery. A new tenant therefore needs no additions to static consumer/key lists in the other services.

## Environment and currency

Select the same organisation and environment as your API client. Sandbox and production balances are separate. A sandbox grant or top-up cannot fund a production request.

All new wallets use USD. Enter amounts in integer cents. For example, `2500` is USD 25.00. Sandbox funds have no cash value.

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

After a top-up, confirm the settled record and refresh the available balance. Your organisation, client and agent spending caps still apply. This endpoint credits sandbox test funds.

The console retains the intent key when a response is lost, so retrying cannot double-credit the wallet. Developer users can inspect balances and funding history but cannot top up. Funding history is explicitly test funding, not a production invoice or payment receipt.
