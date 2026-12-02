# Opencheque Gateway TypeScript SDK

Server-side typed GatewayClient plus a credential-free browser consent component. [Gateway quickstart](https://github.com/obinnaae/otx-util/blob/main/docs/GATEWAY_QUICKSTART.md) · [Consent component](https://github.com/obinnaae/otx-util/blob/main/docs/CONSENT_COMPONENT.md) · [Installation](https://github.com/obinnaae/otx-util/blob/main/docs/SDK_BUILD.md)

## Opencheque-hosted beneficiary consent

Set `hosted_consent: true` when your backend opens the case. Request consent through the Gateway. The beneficiary opens the private invitation from their registered contact in a browser or a top-level HTTPS WebView. Opencheque handles review, verification and the decision. Your backend reads the case status. [Hosted consent contract](https://github.com/obinnaae/otx-util/blob/main/docs/SIGNED_CONSENT_FLOWS.md)

## SDK usage

Use @opencheque/gateway only on your application server. For the existing embedded flow, import @opencheque/gateway/consent and its separate stylesheet for the human interface; callbacks go through your authenticated, case-authorising, CSRF-protected backend. Never expose a Gateway token to the browser.

The client uses HTTPS with platform CA trust, bounded responses, runtime schema validation, typed errors, no redirects and no automatic retries. Persist operation keys before forwarding and reuse them after ambiguous responses. Custom fetch implementations must preserve TLS verification, redirect rejection, abort handling and credential confidentiality.

Build with npm ci and npm run build; npm pack creates the installable SDK package. Node >=22 is declared; recorded integration testing uses Node 26.13.1 LTS and TypeScript 7.0.2. The OpenAPI type generator has its own isolated TypeScript 5.9.3 toolchain.

Node-only offline verification is exported from @opencheque/gateway/receipts as verifyReceipt. It invokes the installed oc verifier; browser imports remain separate. Supply independent trust roots and verified release digests. See [receipt evidence](https://github.com/obinnaae/otx-util/blob/main/docs/GO_LIVE_AND_RECEIPTS.md#offline-receipt-evidence).
