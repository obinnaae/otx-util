# API clients and Gateway OAuth

Register an API client for each application that requests answers through your Gateway. Use your enrolled human account and MFA to create, rotate or revoke a client in the Console.

## Create and configure

A consumer ADMIN or DEVELOPER opens **API clients** in the console, supplies the Gateway's public Ed25519 signing key and a daily cap in the wallet currency's minor units, and creates a sandbox client. API equivalents:

- GET/POST /v1/orgs/{org}/api-clients
- PATCH /v1/orgs/{org}/api-clients/{id} with daily_cap_minor
- POST /v1/orgs/{org}/api-clients/{id}/rotate
- POST /v1/orgs/{org}/api-clients/{id}/revoke

Supply the name, installation environment, kind (`API_CLIENT` or `AGENT`), Gateway public key and spend cap. In production, an ADMIN can create a client after the Consumer go-live checks pass for that exact key. Every endpoint independently enforces organisation roles and browser CSRF protection. Names and public keys are bounded and validated. An organisation may have at most 100 active clients. The current single-Gateway-per-consumer enrollment model requires the enrolled public key; creating a client is not a Gateway key-rotation mechanism. [Production setup](CONSUMER_ADMIN_GUIDE.md#4-move-the-consumer-account-to-production)

Save the client secret when you create or rotate it. Mount its exact 43-character base64url value, without a trailing newline, from your secret provider. Add the following property to your Gateway configuration.

```json
{
  "oauth": {
    "token_endpoint": "https://switchboard.example/oauth/token",
    "client_id": "CLIENT_ID_FROM_CREATION",
    "client_secret_file": "/run/oauth/client_secret"
  }
}
```

Register the Ed25519 public key of the Gateway that will present the client credential. The Gateway uses the matching signing key to prove possession on each protected request.

Get the exact OAuth and service HTTPS origins from your installation operator. These can differ from the Console origin. Configure TLS and routes for those origins, including the port. A mismatched origin invalidates the DPoP proof.

## Wire protocol and enforcement

Discovery is at /.well-known/oauth-authorization-server. POST /oauth/token accepts application/x-www-form-urlencoded client_credentials, scope=exchange, and client_secret_basic or client_secret_post. The request also needs an Ed25519 DPoP proof. The token response has token_type=DPoP and expires_in=300; there are no refresh tokens. Issuance is bounded to 20 live tokens per client.

Protected calls use Authorization: DPoP ACCESS_TOKEN and a fresh DPoP header. The RFC 9449 proof includes typ=dpop+jwt, alg=EdDSA, a public OKP/Ed25519 JWK, a random jti of at least 128 bits, htm, htu, iat and the access-token ath. The server verifies the signature, method, normalized HTTPS target, key binding and token hash. Query/fragment components are excluded from target comparison. Proofs allow at most 30 seconds of age and five seconds of forward clock skew. Duplicate DPoP headers, private/unknown JWK members and replayed proofs are rejected. Durable replay entries survive restart. Keep service clocks synchronized.

The token is opaque and stored only as a hash. Each protected request checks the current client generation and revocation state. Rotation immediately invalidates previous secrets and issued tokens; revocation prevents further issuance and use. Already admitted work may finish. Completed exact Exchange retries require current authentication and retain their saved receipt without charging again.

Exchange records the authenticated API client separately from the signed actor. Organisation, client and agent caps all apply before forwarding, reservation and consent burn. The wallet row serializes concurrent admissions; reservations count toward caps, unavailable answers release them, and captures remain receipt-driven double entry. AGENT clients must submit a matching signed agent actor. A client cap uses the wallet's currency; production and sandbox credentials cannot be interchanged.

For a deployed Gateway, configure OAuth and the registered signing key before attempting a catalogue or verification request. Keep the application-to-Gateway credential on your backend.
