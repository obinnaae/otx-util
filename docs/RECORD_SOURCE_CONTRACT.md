# oc-rsc/v1 record source

For a first installation, [set up the OpenCheque CLI on Linux](LINUX_INSTALL.md). Check the [tools and inputs for your role](ONBOARDING_TOOLS.md) before running the commands below.

The [OpenAPI contract](../connect-kit/oc-rsc-v1.openapi.json) is generated from the same finite claim/column catalogue as Publisher mappings. Every route requires HTTPS and a projected bearer credential. Only GET is supported. The service belongs inside the publisher's custody/network boundary; it is not a beneficiary-facing application.

GET /oc-rsc/v1/health returns status=ok and contract=oc-rsc/v1.
GET /oc-rsc/v1/contacts?kind=EMAIL&key=... uses exact normalized keys.
GET /oc-rsc/v1/claims/{claim}?ids=... takes a percent-encoded JSON array of at most eight record identifiers. Claim names are unversioned catalogue IDs; SourceBinding canary claim references retain their catalogue version.

Responses contain exactly {"items":[...]}, with at most eight rows and 64 KiB. Column names/types come from the OpenAPI schema. Integers never arrive as strings or floats; nullable timestamps remain null. Empty items means absence. A 5xx means unavailable and must never be converted into an ordinary negative answer. The Publisher retains its schema validation, eligibility, consent, fixed-answer and source latency boundaries.

## Reference server and mappings

In the source-service terminal, set `RSC_CONFIG` to the path of the service configuration as mounted **inside that container**. Start the server in the foreground.

~~~bash
oc connect serve --rsc "${RSC_CONFIG:?set the service configuration file}"
~~~

In a second terminal on your Publisher Node, set `SOURCE_ORIGIN` to the HTTPS origin reachable **from the node**, `SOURCE_CA` to its issuing CA bundle, and `SOURCE_TOKEN_FILE` to the bearer file mounted on the node. The TLS certificate must be a server certificate for that hostname, signed by a trusted CA. Use the publisher ID from your workspace. In a local rehearsal you can use `example-publisher` and a loopback origin when both processes run in the same network namespace.

When serving the unchanged [example snapshot](../examples/publisher/occupancy/source.example.json), set `MAPPING_CANARIES="$CUSTOMER_KIT/examples/publisher/occupancy/mapping-canaries.json"` before running the commands below. The [four sample mapping checks](../examples/publisher/occupancy/mapping-canaries.json) cover a known and missing contact, a known record with all mapped fields, and an unknown record. When you change the source data or claim, supply equivalent synthetic cases for your mapping.

~~~bash
set -euo pipefail
umask 077
SOURCE_WORK=$(mktemp -d "$HOME/rsc-check-XXXXXXXX")
oc connect init --rsc --claims UtilityOccupancyV1 --out "$SOURCE_WORK/scaffold"
jq --arg publisher "${PUBLISHER_ID:?}" --arg origin "${SOURCE_ORIGIN:?}" \
   --arg ca "${SOURCE_CA:?absolute path to the issuing CA bundle}" \
   --arg token "${SOURCE_TOKEN_FILE:?absolute path to your mounted bearer file}" \
   '.metadata.publisher=$publisher | .spec.allowed_origins=[$origin] |
    .spec.base_url=($origin+"/oc-rsc/v1/") | .spec.ca_file=$ca |
    .spec.auth.secret_ref=("file://"+$token)' \
   "$SOURCE_WORK/scaffold/SourceBinding.json" > "$SOURCE_WORK/SourceBinding.json"
oc connect validate "$SOURCE_WORK/SourceBinding.json"
oc connect test --canaries "$SOURCE_WORK/SourceBinding.json" "${MAPPING_CANARIES:?your synthetic mapping cases}"
~~~

A successful validation reports `connectivity: PASS` and `tls: PASS`. Run your private mapping canaries before signing the binding. Keep the bearer value on your node and source service.

Set `network.bind`, `network.certificate`, `network.private_key` and `network.ca_certificate` to the listener and TLS files mounted in your source container. Set `token_file`, `data_file` and `environment` in the same configuration. Start with the [synthetic snapshot](../examples/publisher/occupancy/source.example.json) to check a local sandbox source. Project certificate/private key, CA and bearer files from ESO. Keep data_file in publisher-owned storage. It is a bounded JSON snapshot containing contacts and claims (a map of unversioned claim ID to rows). The reference server validates the snapshot at startup and serves it read-only; restart to load a new snapshot. It reloads the bearer file per request and uses the shared TLS reload path. Use an application adapter for live backing data.

Run the verified customer image with the command `/usr/local/bin/oc connect serve --rsc "${RSC_CONFIG:?set the path to your source service configuration}"` in a dedicated publisher-owned container. Mount the TLS files, scoped credential, source configuration and permitted records. Use a read-only root filesystem, a non-root user and network rules that allow only your Publisher Node to reach its source port. Deploy this source service separately from the customer chart’s two application workloads.

The generated SourceBinding selects the same HTTPS contract. Replace publisher, allowed origin, base URL, CA and secret reference; run mapping canaries and signed G3 before admission. Generating a scaffold is not evidence that a publisher mapping is correct.
