# Install the Gateway SDKs

Install the Gateway SDK on your consumer backend. Package them for your own application registry or install from this reviewed checkout. The browser consent component delegates authenticated calls to your backend.

## Python

Use the [Linux installation and Python SDK check](LINUX_INSTALL.md#4-install-what-your-role-uses) to set up the Python environment for the consumer guide. To install a separate development environment for your application, start with Python 3.11 or newer and run:

~~~sh
cd "${CUSTOMER_KIT:?set the checkout path}"
python3 -m venv .venv
.venv/bin/python -m pip install ./sdk/python
.venv/bin/python -c 'from opencheque import GatewayClient, verify_receipt'
.venv/bin/python examples/admin/first_answer.py --help
~~~

Use `python -m pip wheel --no-deps ./sdk/python -w dist` to build your own wheel. The runtime dependency lock is in `sdk/python/requirements.lock`. Install the authenticated `oc` executable on PATH for offline verification.

## TypeScript

Install Node.js 22 or newer with npm. The SDK is supplied in the checkout. Run the following from the root of your own Node application (the directory containing its `package.json`). It builds the package, installs it into that application and checks the Gateway client and receipt verifier exports. [Node.js for Linux](https://nodejs.org/en/download) · [npm installation](https://docs.npmjs.com/downloading-and-installing-node-js-and-npm)

~~~sh
(
  set -eu
  node --version
  npm --version
  test -f package.json || { echo 'Run this in your Node application directory.' >&2; exit 1; }
  sdk="${CUSTOMER_KIT:?set the checkout path}/sdk/typescript"
  packages="$PWD/vendor/opencheque"
  mkdir -p "$packages"
  (cd "$sdk" && npm ci)
  package=$(cd "$sdk" && npm pack --silent --pack-destination "$packages")
  npm install "./vendor/opencheque/$package"
  node --input-type=module -e "import { GatewayClient } from '@opencheque/gateway'; import * as receipts from '@opencheque/gateway/receipts'; console.log(GatewayClient.name, Object.keys(receipts));"
)
~~~

For a new test application, create an empty directory, enter it, and run `npm init -y` before the block. Retain the tarball with the application and lockfile, or publish it to your approved registry, so a clean install can resolve the dependency. The Node entry point exposes the Gateway client; the separate `@opencheque/gateway/consent` and `@opencheque/gateway/consent.css` exports provide the human-facing UI. Keep credentials on your backend. The `@opencheque/gateway/receipts` export uses the trusted local `oc` verifier. [Gateway examples](GATEWAY_QUICKSTART.md) · [Receipt verification](GO_LIVE_AND_RECEIPTS.md#offline-receipt-evidence)
