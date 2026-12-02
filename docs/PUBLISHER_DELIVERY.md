# Publisher-owned consent delivery

Your Publisher Node delivers SMS for the hosted Consent Service (CS). The node is a bounded transport client for the publisher's existing SMS route. Opencheque has no shared SMS provider account.

## Installation and trust

Provision a separate 32-byte delivery key, the route credentials and a publisher-local delivery administration token in the publisher's secret provider. External Secrets Operator can project these files from your organisation’s provider. The delivery key must differ from the node signing and source HPKE keys; the delivery OHTTP key ID is 2.

Choose a [delivery binding example](../deploy/examples/delivery). Set `DELIVERY_BINDING` to your completed file, `DELIVERY_KEY_FILE` to your mounted key, `ORG_SIGNER` and `NODE_CONFIG` to the publisher’s configurations, and `CONSENT_ORIGIN` and `NODE_ORIGIN` to the trusted HTTPS origins issued for this environment. Write the public outputs in a fresh private directory.

```bash
set -euo pipefail
umask 077
OUTPUT=$(mktemp -d "$HOME/delivery-check-XXXXXXXX")
oc connect delivery bind --http "${DELIVERY_BINDING:?}" "${DELIVERY_KEY_FILE:?}" "$OUTPUT/delivery-public.json"
# Use --smpp for an SMPP binding.
oc admin node-config "${ORG_SIGNER:?}" "${NODE_CONFIG:?}" "$OUTPUT/node-registration.jws"
oc connect delivery test "$NODE_CONFIG" "${CONSENT_ORIGIN:?}" "$OUTPUT/delivery-test.jws"
oc connect delivery status "$NODE_CONFIG" "${NODE_ORIGIN:?}"
```

Set `delivery_binding` and `delivery_key` in the node configuration before signing it. Enrol the resulting organisation-signed registration through the existing node admission flow. The `bind` output is public metadata, not admission by itself. `test` reads the engineer's own test phone and the received code from hidden standard input; neither is a command-line argument or output. The CS generates and verifies the code, and signs a receipt bound to the publisher, node, environment and exact effective binding.

Public configuration is checked before credential reads. The effective binding also includes a delivery-keyed HMAC fingerprint of credential bytes. It does not publish a password hash. Credential or route changes fail closed and require a newly signed registration and code-back test; restoring an identical previously tested binding does not change its identity. A CA bundle can renew at the same approved path without changing credentials. Projected-secret symlinks are allowed only within the configured secret directory.

Receipts last at most 30 days and are invalidated by a different binding digest. The G3 admission gate consumes this evidence; a successful sandbox receipt cannot authorize production. Production requires a separate route test at G4.

## Transport and accounting

HTTP mappings are typed JSON or form fields: destination, text, sender, idempotency identifier, or a constant. Values are serialized by the HTTP library, not substituted into URL or JSON strings. HTTPS is mandatory; redirects, environment proxies and URL credentials are disabled. Authentication is an authorization or API-key header read from a secret file. Basic-auth secrets contain the base64 encoding of the provider credential pair, without a trailing newline. They are still secrets and belong in OpenBao, not values files.

The Twilio starter maps the documented form fields `To`, `From` and `Body` and uses publisher-owned HTTP Basic credentials. It is an example binding, not a platform SMS account or evidence of a live commercial-provider test. See the [Messages API](https://www.twilio.com/docs/messaging/api/message-resource) and [authentication documentation](https://www.twilio.com/docs/messaging/api).

SMPP uses the maintained smpp-core SMPP 3.4 state machine over verified TLS, explicit sender TON/NPI, bounded I/O, request windows and queues. A multipart UCS-2 message uses SAR reference/total/sequence TLVs. Operators whose SMSC only exposes plaintext must provide an authenticated TLS termination inside their controlled network; the application never silently downgrades transport.

Encoding is strict: one GSM-7 segment of at most 160 septets, or at most three UCS-2 segments (70 code units for one, 67 per concatenated segment). GSM escape characters count twice. Non-BMP characters and oversized text are rejected, never transliterated or truncated. An oversized consent notice uses email fallback rather than silently increasing SMS cost.

The daily cap counts segment units, including tests and uncertain sends. Both Switchboard and the node keep durable, publisher-scoped UTC-day counters across restarts and binding changes. Dispatch IDs prevent duplicate submission. Provider failure, timeout or process loss never triggers an automatic resend: an ambiguous submission may already have been charged.

The node returns the same `ACCEPTED` after a fixed 100 ms boundary independently of provider outcomes. Admission and delivery queues are bounded separately. Only ciphertext waits in the delivery queue; destination and text are opened immediately before sending, are not written to state or logs, and are dropped after the bounded attempt. The Switchboard stores proof hashes and accounting metadata, never SMS text or destinations.

## Consent, fallback and privacy

The CS seals a padded 2 KiB delivery envelope to the organisation-signed delivery key and signs its hash and context. Its fixed SMS template names requester, purpose and publisher, gives code validity and anti-sharing text, and links to the full notice. The CS serves that capability-protected notice without exposing the code.

Every PHONE session exposes an email fallback time 30 seconds after dispatch regardless of delivery outcome. A configured cap, untested binding or unsupported SMS length can make fallback immediately available. PHONE policies must also permit EMAIL: the strict media intersection is preserved, and a PHONE-only intersection is rejected rather than overriding policy.

The human Gateway API accepts an EMAIL vault reference at
`POST /v1/cases/{id}/consent/email-fallback`. It requires a stable opaque `idem` alongside `contact_ref`; resend likewise takes an `idem`. Exact retries do not send another code, and reusing an identifier for another contact is rejected. Agents cannot call these actions. The original publisher, offerings, input commitment and Gateway holder stay fixed. CS issues a new code and a new email-bound consent token; the publisher subsequently matches the registered email as the sole primary lookup key. Knowing an unrelated email does not bypass B1 or the secondary match.

Fallback and resend share three sends and five cumulative guesses. Old codes stop working, the original 15-minute session deadline does not extend, and rebinding does not remove the phone's five-session/24-hour quota entry. Per-consumer quotas and a configurable E.164 digit-prefix quota also apply. Prefix counters use HMAC tags, retain no raw prefix, and count sessions rather than resends; this cost guard is not a carrier or country lookup. Ambiguous Gateway retries retain the exact sealed request and nonce; exchange preparation waits until the contact change is reconciled.

Email uses the CS SMTP adapter, not the publisher SMS route. Kubernetes deployments require explicit delivery configuration and cannot enable the local OTP-file fixture. Production requires authenticated TLS mail and the approved production domain controls.

Publisher-only submission counts are available in the Console's **Private SMS delivery activity** panel for publisher ADMIN/PLATFORM_ENGINEER roles, and through `oc connect delivery status`. The browser sends the publisher credential directly to the node; it clears the input immediately and stores neither credential nor metrics in browser storage. The Switchboard does not proxy or store the response.

Configure the exact Console HTTPS origin in the signed binding's `console_origins`. Configure the exact public node HTTPS origin in the Switchboard platform settings' `publisher_metric_origins`; this extends the Console CSP only to approved node endpoints. Both lists default empty. The node's CORS allowlist permits only credential-bearing GETs from those origins; it never enables cross-origin cookies or wildcard origins. CORS does not replace the publisher-owned credential. Keep that credential in OpenBao/ESO or the publisher's chosen provider and restrict access to the publisher's authorised operators. The Switchboard and agent APIs do not expose recipient delivery outcomes. Counts distinguish queued, submitted and unknown; a submission ACK is never labelled handset delivery. Handset delivery receipts are not claimed.
