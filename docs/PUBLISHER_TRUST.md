# Independent publisher trust and revocation

The Gateway and Consent Service accept publisher identities from their own operator-controlled configuration. A directory response cannot choose a new trust domain or replace that configuration. The same DNS, HTTPS, IP-address and key-document validation code is shared with Switchboard onboarding.

## Configuration and custody

Set the service's publisher_trust field to the object in [publisher-trust.example.json](../deploy/publisher-trust.example.json), using the actual publisher IDs, verified domains and display names. The public domain-to-ID mapping contains no secret. Deliver it through the same reviewed Helm/configuration pipeline as other service settings; OpenBao/External Secrets may project the configuration without giving the application any provider-specific API.

Set the verified domain and publisher identity independently for each accepted counterparty. An empty trust list accepts no publisher.

The publisher's organisation private key remains in the publisher/custodian signing provider. The consumer configures a domain, not a copy of that private key. A publisher can rotate its public root through its HTTPS well-known document and DNS fingerprint. A removed root ceases to be accepted when the configured root cache expires.

## Before sealing

For every new prepared call, the Gateway requests a signed directory response for that publisher. It verifies the Switchboard signature, environment, issuance time, expiry and unique publisher identity. Only the signed payload is used. Revoked or pending node keys are refused before a request is sealed. Directory validity is bounded by the configured directory lifetime with an absolute maximum of 299 seconds. The current Gateway refreshes this response for every newly prepared call instead of retaining a stale directory cache.

The root is fetched from the locally configured domain at /.well-known/opencheque-keys.json over HTTPS and must match the _opencheque-key DNS TXT fingerprint. The accepted JWK is OKP/Ed25519 with the expected thumbprint. Neither redirects nor ambient proxy settings are followed. DNS-resolved addresses are pinned for the TLS connection; private, loopback, link-local, multicast and other reserved targets are refused unless a development-only domain exception explicitly permits them. TLS server-name and chain verification remain mandatory even for that exception.

The Gateway verifies the publisher signature on the node registration and every requested offering manifest, checks registration time/environment/publisher identity and compares manifest content and digests with the selected offerings. Switchboard can remove access, but signing a directory containing an unsigned or differently signed artifact never makes that artifact trusted. Existing completed exact retries remain available without another charge; a new case must pass current trust checks.

## Cache and failure behavior

The organisation-root cache defaults to one hour and can be shortened to between one and 3,600 seconds. Each configured publisher has an independent bounded cache and refresh lock. An expired cache entry is discarded before refreshing. Missing keys, DNS mismatches, malformed documents, TLS failures and expired registrations fail closed; there is no stale fallback. The directory's shorter revocation bound is independent of this organisation-root cache.

The Consent Service uses the same domain trust when resolving signed offerings and publisher delivery registrations. Its notice display name comes from the operator-configured publisher identity. Deployed catalog resolution uses currently admitted signed offerings; static operator-lab offerings cannot silently substitute for publication.

For an isolated sandbox domain, obtain the supported DNS zone, HTTPS port and CA from the installation operator before publishing the JWK set. For a public production domain, serve the file over trusted HTTPS at the registered domain and publish its matching DNS TXT record. [Organisation-key setup](PUBLISHER_ADMIN_GUIDE.md#3-connect-the-organisation-key-and-publisher-node)
