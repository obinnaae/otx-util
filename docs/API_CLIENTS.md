# API clients and Gateway OAuth

Human accounts use the configured OIDC provider and mandatory MFA. Machine clients have a separate, provider-independent lifecycle owned by Switchboard. Creating a client does not call a Keycloak administration API. This allows the human identity provider to change without changing application code or moving machine secrets into browser identity claims.

## Create and configure

A consumer ADMIN or DEVELOPER opens **API clients** in the console, supplies the Gateway's public Ed25519 signing key and a daily cap in the wallet currency's minor units, and creates a sandbox client. API equivalents:

- GET/POST /v1/orgs/{org}/api-clients
- PATCH /v1/orgs/{org}/api-clients/{id} with daily_cap_minor
- POST /v1/orgs/{org}/api-clients/{id}/rotate
- POST /v1/orgs/{org}/api-clients/{id}/revoke

Supply the name, installation environment, kind (`API_CLIENT` or `AGENT`), Gateway public key and spend cap. In production, an ADMIN can create a client after the Consumer go-live checks pass for that exact key. Every endpoint independently enforces organisation roles and browser CSRF protection. Names and public keys are bounded and validated. An organisation may have at most 100 active clients. The current single-Gateway-per-consumer enrollment model requires the enrolled public key; creating a client is not a Gateway key-rotation mechanism. [Production setup](CONSUMER_ADMIN_GUIDE.md#4-move-the-consumer-account-to-production)

The 256-bit random client secret is returned only at creation and rotation. Lists, audit records and database rows never contain it. Save its exact 43-character base64url value, with no trailing newline, in the chosen secret provider. OpenBao/External Secrets is the development binding. Mount it into the Gateway and add the following ServiceConfig property:

```json
{
  "oauth": {
    "token_endpoint": "https://switchboard.example/oauth/token",
    "client_id": "CLIENT_ID_FROM_CREATION",
    "client_secret_file": "/run/oauth/client_secret"
  }
}
```

The Gateway uses its existing registered signing key for DPoP. Switchboard includes the enrolled public key in the request-bound relay countersignature. Publisher Nodes verify that attestation with their pinned Switchboard key, then verify the Gateway signature, holder thumbprint and ciphertext/inner bindings. New consumers therefore do not require publisher configuration changes. All services in a release use the same shared relay schema; upgrade the sandbox service set together. It caches the opaque access token in memory for at most five minutes, rereads the bounded mounted secret before token use, and obtains a new token when the projected secret changes. Secret symlinks must resolve inside the configured mount directory; non-regular files are refused. Transport failures do not silently repeat mutations.

Switchboard's api_origin is the exact externally used HTTPS origin for machine requests. The human console's public_origin may differ. Gateway peer URLs must match the configured service origins, including the Consent Service URL in Switchboard's consent peer. Configure ingress and TLS consistently; forwarded Host headers never decide the DPoP target. No wildcard resource origins are accepted.

## Wire protocol and enforcement

Discovery is at /.well-known/oauth-authorization-server. POST /oauth/token accepts application/x-www-form-urlencoded client_credentials, scope=exchange, and client_secret_basic or client_secret_post. The request also needs an Ed25519 DPoP proof. The token response has token_type=DPoP and expires_in=300; there are no refresh tokens. Issuance is bounded to 20 live tokens per client.

Protected calls use Authorization: DPoP ACCESS_TOKEN and a fresh DPoP header. The RFC 9449 proof includes typ=dpop+jwt, alg=EdDSA, a public OKP/Ed25519 JWK, a random jti of at least 128 bits, htm, htu, iat and the access-token ath. The server verifies the signature, method, normalized HTTPS target, key binding and token hash. Query/fragment components are excluded from target comparison. Proofs allow at most 30 seconds of age and five seconds of forward clock skew. Duplicate DPoP headers, private/unknown JWK members and replayed proofs are rejected. Durable replay entries survive restart. Keep service clocks synchronized.

The token is opaque and stored only as a hash. Each protected request checks the current client generation and revocation state. Rotation immediately invalidates previous secrets and issued tokens; revocation prevents further issuance and use. Already admitted work may finish. Completed exact Exchange retries require current authentication and retain their saved receipt without charging again.

Gateway uses the same transport for catalog, directory, enrollment, wallet, Exchange and consent calls. CS authenticates machine requests through a narrowly scoped internal Switchboard validation endpoint protected by its existing service credential. It receives identity and public key only; the internal endpoint cannot create credentials or broaden scope. Failure to validate closes admission. Contacts and consent payloads are not sent to the introspection endpoint.

Exchange records the authenticated API client separately from the signed actor. Organisation, client and agent caps all apply before forwarding, reservation and consent burn. The wallet row serializes concurrent admissions; reservations count toward caps, unavailable answers release them, and captures remain receipt-driven double entry. AGENT clients must submit a matching signed agent actor. A client cap uses the wallet's currency; production and sandbox credentials cannot be interchanged.

Static Gateway bearer credentials are accepted only in the explicit Local lab profile for existing regression fixtures. Kubernetes Gateways require OAuth; Kubernetes Switchboard and CS reject the legacy Gateway authentication path. Internal node and CS service credentials remain distinct from consumer API clients.
