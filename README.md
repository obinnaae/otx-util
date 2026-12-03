# OpenCheque customer kit

## Start with your workspace

Browse the [workspace knowledge base](docs/WORKSPACE_HELP.md) for publisher and consumer tasks, form fields and actions.

Sign in to your organisation’s Console and open **Settings → Onboarding**. The guided Linux setup includes the OpenCheque tools and offers an offline practice run. [Publish your first offering](docs/PUBLISHER_CONTAINER.md) · [Get your first verified answer](docs/CONSUMER_CONTAINER.md)

Publishers use OpenCheque to evaluate claims against their own records and return bounded, signed answers. Consumers use a Gateway in their own environment to request those answers with the required authority, verify receipts and reconcile USD charges.

The guided setup installs the tools inside a container. Start with the [Linux prerequisites](docs/LINUX_INSTALL.md#guided-container-setup). If you administer a custom deployment, the [native CLI installation](docs/LINUX_INSTALL.md#native-cli-installation), [onboarding handoff](docs/BEFORE_YOU_BEGIN.md) and [role-specific tools](docs/ONBOARDING_TOOLS.md) cover individual components.

| I want to… | Start here |
| --- | --- |
| Set up a publisher, prove its domain, connect a source and publish the first offering | [Publisher administrator guide](docs/PUBLISHER_ADMIN_GUIDE.md) |
| Use a regular Linux signing host, OpenBao or a PKCS#11 HSM | [Plain Linux SoftHSM2](docs/PUBLISHER_ADMIN_GUIDE.md#plain-linux-signer-walkthrough) · [OpenBao configuration](docs/PUBLISHER_ADMIN_GUIDE.md#3-connect-the-organisation-key-and-publisher-node) · [Hardware signer](docs/PKCS11_SIGNER.md) |
| Set up a consumer, fund an account and obtain a first answer | [Consumer administrator guide](docs/CONSUMER_ADMIN_GUIDE.md) · [Runnable first-answer client](examples/admin/first_answer.py) |
| Obtain the Publisher Node, Subscriber Gateway and `oc` CLI | [Verify and install the signed Linux amd64 sandbox runtime](docs/RELEASE_AND_NODE_INSTALLATION.md) |
| Deploy into my cluster | [Helm chart](charts/opencheque) · [Publisher values](deploy/publisher-node.example.yaml) · [Gateway values](deploy/subscriber-gateway.example.yaml) · [Terraform publisher module](deploy/terraform/publisher-node) |
| Connect a database or API and test my source | [Database support](docs/DATABASE_CONNECTIONS.md) · [Mapped HTTPS](docs/HTTP_RECORD_SOURCE.md) · [Record Source Contract](docs/RECORD_SOURCE_CONTRACT.md) · [Canary reports](docs/CANARY_REPORTS.md) |
| Integrate an application, consent UI or agent | [Gateway quickstart](docs/GATEWAY_QUICKSTART.md) · [SDK installation](docs/SDK_BUILD.md) · [Consent component](docs/CONSENT_COMPONENT.md) · [OpenAI, Claude and agent examples](examples/agents/README.md) |
| Look up an interface or refusal | [REST OpenAPI](api/gateway.openapi.json) · [MCP contract](api/gateway.mcp.json) · [Record-source OpenAPI](connect-kit/oc-rsc-v1.openapi.json) · [Gateway errors](docs/GATEWAY_ERRORS.md) |
| Operate my workspace | [Offering operations](docs/OFFERING_OPERATIONS.md) · [Wallets and evidence](docs/GO_LIVE_AND_RECEIPTS.md) · [Disputes, payouts and access](docs/CUSTOMER_OPERATIONS.md) · [Webhooks](docs/INTEGRATION_WEBHOOKS.md) |

Start with your own sandbox workspace. Obtain the Console origin, trusted CA, approved release fingerprint, assigned IDs and service routes from your installation operator. The operator hosts the Console, Studio, Switchboard and beneficiary consent service. The customer runs its role application with its own signing identity, source or vault, and deployment credentials. Production requires its own approved release, credentials and onboarding gates. The included signed image is scoped to sandbox use.
