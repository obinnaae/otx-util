# Prepare your organisation for onboarding

For your first session, start with [the guided publisher setup](PUBLISHER_CONTAINER.md) or [the guided consumer setup](CONSUMER_CONTAINER.md). You can practise without an enrolled service. The handoff below lists the responsibilities for connecting a real workspace.

Use a separate workspace, signing identity and private working directory for each organisation and environment. The publisher evaluates its records and signs an offering. The consumer opens a case and verifies the resulting receipt. The beneficiary reviews the request and decides whether to approve it.

## Start with the Linux tools

Follow [Install OpenCheque on Linux](LINUX_INSTALL.md) on each signing or receipt-verification machine. The instructions start at an empty terminal, install the system packages, clone the public kit, verify the release and run the first OpenCheque CLI command. They also show how to reopen a terminal with the correct settings. For a browser-only task, ask the operator for the Console URL and use the account instructions in your role guide.

`CUSTOMER_KIT` is the absolute directory holding your checkout. A path like `/run/tls` in a Helm values file belongs **inside your workload container**. Ask the workload administrator where the corresponding files are mounted before entering a path. Keep keys, credentials, case files and exported receipts outside Git. [Tools by role and provider](ONBOARDING_TOOLS.md)

## Collect the handoff for your installation

| Who supplies it | What you need | Where you use it |
| --- | --- | --- |
| Your installation operator | Console sign-in URL, sandbox country, service origins, trusted TLS CA and [environment-specific release fingerprint in the Console and public sandbox fingerprint](LINUX_INSTALL.md#3-verify-and-install-the-cli) | Sign-in, TLS, release verification and service enrolment |
| Your identity administrator | A verified work identity with MFA for each founder or an invitation to the intended organisation | Console onboarding. Use the intended identity and confirm the active organisation before making changes. |
| Your domain administrator | Control of the registered domain’s HTTPS site and DNS TXT records | Workspace domain verification, then publication of the publisher’s public signing key and fingerprint |
| Publisher administrator and infrastructure team | Publisher and node IDs, organisation signer, enrolled service identity, protected Node configuration, approved source and delivery routes, synthetic test records | Sign the registration, connect the source, publish the approved offering and pass the canary checks |
| Consumer administrator and infrastructure team | Gateway identity, private app credential, OAuth configuration, vault resolver and synthetic subject reference, permitted purpose and posted sandbox funds | Configure the Gateway and request the first answer |
| Both organisations and the installation operator | Eligible publisher and offering IDs, independently trusted publisher and release-log public keys, and the admitted release-manifest digest | Bind the request to the intended offering and verify the receipt offline |

An organisation signer, a Gateway OAuth client secret and an application-to-Gateway credential serve different purposes. Keep each in the owning organisation. Share the publisher’s **public** key, offering ID and signed public documents. Deliver service tokens and TLS private keys only to their intended workload.

## Choose what you can test

- **Before you have a workspace**, you can install the tools, generate a signing key, validate and simulate an offering, sign it locally, and test a source with synthetic data. Use the [offline publisher exercise](../examples/publisher/occupancy/README.md).
- **Once your workspace and domain are verified**, follow the [publisher guide](PUBLISHER_ADMIN_GUIDE.md) or [consumer guide](CONSUMER_ADMIN_GUIDE.md). A live answer requires an admitted offering, an authorised consumer and beneficiary decision, and a funded sandbox wallet. Keep the receipt ID and export the evidence bundle for offline verification.
- **For production**, get the production origins, approved signed release and trust roots, production credentials, and the country’s go-live requirements. A sandbox key, signature or successful local exercise grants no production authority.
