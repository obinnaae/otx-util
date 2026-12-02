# Install the Gateway SDKs

Install the Gateway SDK on your consumer backend. Package them for your own application registry or install from this reviewed checkout. The browser consent component delegates authenticated calls to your backend.

## Python

From the repository root, use Python 3.11 or newer:

~~~sh
python3 -m venv .venv
.venv/bin/python -m pip install ./sdk/python
.venv/bin/python -c 'from opencheque import GatewayClient, verify_receipt'
.venv/bin/python examples/admin/first_answer.py --help
~~~

Use `python -m pip wheel --no-deps ./sdk/python -w dist` to build your own wheel. The runtime dependency lock is in `sdk/python/requirements.lock`. Install the authenticated `oc` executable on PATH for offline verification.

## TypeScript

Use Node.js 22 or newer and npm. Build inside the package directory so the output tarball has a predictable location.

~~~sh
(cd sdk/typescript && npm ci && npm pack)
~~~

Install the resulting `sdk/typescript/opencheque-gateway-0.1.0.tgz` into the consuming application. The Node entry point exposes the Gateway client; the separate `@opencheque/gateway/consent` and `@opencheque/gateway/consent.css` exports provide the human-facing UI. Keep credentials on your backend. The `@opencheque/gateway/receipts` export uses the trusted local `oc` verifier. [Gateway examples](GATEWAY_QUICKSTART.md) · [Receipt verification](GO_LIVE_AND_RECEIPTS.md#offline-receipt-evidence)
