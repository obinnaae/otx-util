# Agent identity deployment

The application accepts provider-neutral OIDC discovery/JWKS and a configuration
mapping from the IdP client claim to an Opencheque AGENT API client. The issuer,
audience, accepted algorithms, verified email, fresh human authentication and MFA
claims are checked before any MCP operation. Switchboard remains authoritative
for the API client's generation, revocation, organisation and caps.


Set the trusted issuer, audience, registered redirect URI and client mapping with the consumer's identity administrator. Bind the client to its sponsor and spend limits. Supply a short-lived delegated token to the agent backend. The beneficiary makes the decision on the hosted consent page.

[Agent clients, example jobs and provider options](../examples/agents/README.md)
