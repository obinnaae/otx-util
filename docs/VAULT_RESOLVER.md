# Consumer-owned REST vault resolution

resolves opaque subject_ref and publisher_id inside the subscriber Gateway before catalog, consent or publisher calls. An unknown reference returns HTTP 404 SUBJECT_REF_UNKNOWN. This necessarily contacts the configured vault to establish absence; no downstream verification/consent traffic follows. Malformed references are rejected before even that vault call.

The Gateway service's vault path accepts a strict REST configuration object; see [deployment example](../deploy/vault-resolver.example.json). The legacy synthetic array is restricted to sandbox and remains available for isolated component fixtures. Production uses the consumer's HTTPS resolver. Business data and provider implementation remain under consumer custody.

## Wire contract

The Gateway makes an authenticated JSON POST to the fixed configured endpoint with exactly subject_ref and publisher_id. The bearer credential is read from a projected file on each resolution, including email fallback, so ESO/provider rotation does not require code changes or a Gateway restart. The HTTPS server certificate is checked against system roots plus an optional mounted CA bundle. Requests have no environment proxy, follow no redirect, and use a fixed bounded deadline. Private network endpoints are intentional for a consumer-owned vault; callers cannot supply or alter the endpoint.

HTTP 200 application/json returns exactly these fields:

- subject_ref and publisher_id, both identical to the requested values.
- contact_kind (PHONE or EMAIL) and canonical contact_value.
- secondary: a string map of private inputs, at most 16 fields and 4096 bytes per value.

HTTP 404 means unknown. Other non-success statuses, timeout and TLS failure become VAULT_UNAVAILABLE, without forwarding provider bodies. Incorrect identity, noncanonical contact, malformed JSON, unsupported fields/media and oversized bodies become VAULT_RESPONSE_INVALID. Response size defaults to 16 KiB, configurable only within 1–64 KiB; timeout defaults to three seconds, bounded between 100 milliseconds and ten seconds. Sixteen concurrent resolutions bound provider load, with VAULT_BUSY for excess requests. Both declared and streaming response length are limited.

Only the Gateway holds returned PII. It zeroizes owned contact/input strings and decoded response buffers when dropped. Consent inputs and node requests use the existing shared sealed protocol; raw vault responses never enter Switchboard, logs, MCP results or application responses. Each case keeps its resolved snapshot so completed exact retries do not re-resolve a changed subject. An explicit human email-fallback reference resolves again and must return EMAIL.

## Deployment

Mount the consumer-owned vault binding, CA and credentials into the Gateway. Use the same paths in the ServiceConfig and secret projections.
