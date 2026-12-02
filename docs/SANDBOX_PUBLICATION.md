# Sandbox publication

connects a current sandbox approval to an immutable publisher-signed manifest. Publication starts at `PENDING_CANARIES`. Only the canary gate can admit it into discovery and runtime planning; publishing, heartbeats and successful Studio simulations do not themselves satisfy G3. Production remains `LOCKED`.

## Author, sign and install

1. Save and assess the offering in Studio. Export approved content from `GET /v1/orgs/{org}/studio/offerings/{id}/export`. The response includes the approval revision, canonical offering, digest and signing type. The browser downloads the offering JSON only.
2. On the publisher's controlled host, sign with `oc admin sign <signer.json> oc-offering+jwt <offering.json> <new-manifest.jws>`. The existing external signer protocol supports the custodian's chosen provider. The included OpenBao adapter uses Transit; the organisation private key is not returned to Studio, Switchboard or the CLI.
3. Upload the signed file in Studio, or `POST /v1/orgs/{org}/studio/offerings/{id}/publication` with `expected_approval_revision` and `manifest`. ADMIN/PRODUCT_OWNER and the existing authenticated browser/CSRF protections are required. The server freshly checks the registered organisation key against HTTPS/DNS in deployed mode. The explicit local harness uses its pinned synthetic roots.
4. Import the same signed content on the publisher host using `oc claim import <node-config.json> <manifest.jws> <new-catalog.json>`. This verifies the organisation signature, publisher identity and output contract, and writes a new catalog without overwriting the current one. Point the node configuration at that catalog, supply the matching source binding and synthetic canaries, then sign a new node configuration through the same custodian signer. Installing content is not G3 admission.
5. `GET .../publication` shows the immutable manifest/digest, approval revision, publication time and separate admission state. Failed canary information must remain content-free.

The server locks and compares draft, settings, regime, vocabulary and approval revisions before committing. PHONE offerings recheck signed delivery evidence while the registered binding and receipt rows are protected against rotation. Expired evidence cannot inherit an older successful assessment. A concurrent duplicate publication is idempotent; a different publisher or different content under the same global offering ID is refused. Changes require a new ID until supplies versioned change notices. Publication and its content-free audit event commit together.

## Exact output contract

Approved manifests contain `reachable_outputs`, a canonical signed list of allowed complete answer tuples derived by the bounded analyzer. Authors cannot supply that field in drafts. An approved export is derived from the saved draft plus analysis; its manifest digest therefore differs from the original draft offering digest. Approvals predating this contract must be reassessed.

The set must be nonempty and unique, include the ordinary negative, satisfy all declared enums and fit the entropy budget. Both the shared execution engine and Gateway reject any answer outside the set. This prevents an undeclared combination of individually valid enum values from widening disclosure. Proved unreachable rules may remain in the signed claim without inflating its budget; if such a rule ever executes unexpectedly, the runtime refuses its output. Legacy packs omit the field, preserve their original canonical digests and retain conservative entropy validation.

## Coherent service consumption

Switchboard merges admitted published content into catalog and admission planning. Admission must match the current unexpired registered node, its source binding and offering digest; absent, stale or incomplete gate records do not expose an offering. Heartbeat/source health remains a separate availability check.

Gateway and Consent Service resolve new IDs through authenticated manifest endpoints, then independently verify the publisher signature using their configured trust roots. Relay-provided keys are never accepted as trust anchors. Seeded content cannot be overwritten. The Gateway freezes the signed offering in its prepared exchange for answer validation and pricing; completed exact retries remain available if later catalog/policy checks fail. The publisher imports the same signed canonical content into its private deployment.

Continue with [automatic source canaries and activation](AUTOMATIC_CANARY_GATE.md) before handing the active offering to a consumer.
