# Opencheque Gateway Python SDK

Server-side sync/async clients and generated models. Install this directory or its reviewed wheel. See ../../docs/GATEWAY_QUICKSTART.md and ../../docs/SDK_BUILD.md in the repository.

For new beneficiary journeys, open the case with `hosted_consent=True`. Opencheque sends the invitation and collects the decision. Follow the [Gateway quickstart](../../docs/GATEWAY_QUICKSTART.md).

Use opencheque.GatewayClient or AsyncGatewayClient and opencheque.models. These facades enforce HTTPS, bounded responses, schema checks, typed errors and no automatic retries. The opencheque_gateway namespace contains the official generated low-level client; it is generated implementation detail and does not provide the facade's bounded transport guarantees.

Keep credentials and vault references on the application server. Use your trusted CA; never disable TLS verification. Authenticate and authorise the user's case before forwarding. Persist verification and resend idempotency keys before sending. Unknown transport outcomes do not imply zero billing. Gateway signatures are checked inside the Gateway; optional offline signature checking is supplied by the shared Rust oc CLI.

Python >=3.11 is declared; recorded integration testing uses Python 3.14. Dependency versions and regeneration tooling are pinned.

Offline verification: from opencheque import verify_receipt. The installed oc verifier is required. Supply independent publisher/log roots and verified release digests; see [receipt evidence](../../docs/GO_LIVE_AND_RECEIPTS.md#offline-receipt-evidence).
