# oc-rsc/v1 record source

The [OpenAPI contract](../connect-kit/oc-rsc-v1.openapi.json) is generated from the same finite claim/column catalogue as Publisher mappings. Every route requires HTTPS and a projected bearer credential. Only GET is supported. The service belongs inside the publisher's custody/network boundary; it is not a beneficiary-facing application.

GET /oc-rsc/v1/health returns status=ok and contract=oc-rsc/v1.
GET /oc-rsc/v1/contacts?kind=EMAIL&key=... uses exact normalized keys.
GET /oc-rsc/v1/claims/{claim}?ids=... takes a percent-encoded JSON array of at most eight record identifiers. Claim names are unversioned catalogue IDs; SourceBinding canary claim references retain their catalogue version.

Responses contain exactly {"items":[...]}, with at most eight rows and 64 KiB. Column names/types come from the OpenAPI schema. Integers never arrive as strings or floats; nullable timestamps remain null. Empty items means absence. A 5xx means unavailable and must never be converted into an ordinary negative answer. The Publisher retains its schema validation, eligibility, consent, fixed-answer and source latency boundaries.

## Reference server and mappings

~~~sh
oc connect serve --rsc /run/config/rsc.json
oc connect init --rsc --claims UtilityOccupancyV1 --out publisher-rsc
oc connect validate publisher-rsc/SourceBinding.json
oc connect test --canaries publisher-rsc/SourceBinding.json /run/private/mapping-cases.json
~~~

The reference configuration contains network (the normal TLS Network object), token_file, data_file, environment and optional conformance=false. Project certificate/private key, CA and bearer files from ESO. Keep data_file in publisher-owned storage. It is a bounded JSON snapshot containing contacts and claims (a map of unversioned claim ID to rows). The reference server validates the snapshot at startup and serves it read-only; restart to load a new snapshot. It reloads the bearer file per request and uses the shared TLS reload path. Use an application adapter for live backing data.

Deploy the release image as its own custodian container, command /usr/local/bin/oc connect serve --rsc /run/config/rsc.json. Mount only its TLS, source credential, configuration and custodian snapshot. Run non-root with a read-only root filesystem, resource limits and NetworkPolicy allowing only the Publisher to reach the source port. Do not mount Switchboard, Gateway or Consent keys. The existing Helm workloads/ExternalSecret contract can deploy this container in the custodian namespace.

The generated SourceBinding selects the same HTTPS contract. Replace publisher, allowed origin, base URL, CA and secret reference; run mapping canaries and signed G3 before admission. Generating a scaffold is not evidence that a publisher mapping is correct.
