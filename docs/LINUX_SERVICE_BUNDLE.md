# Run your enrolled Node or Gateway on Linux

This page is for the person responsible for the Linux service. If your organisation already operates an enrolled Node or Gateway, the publisher and consumer can use their guided menus directly.

## Prepare the handoff

Use an unprivileged service account, a supported Linux x86-64 container engine and an approved private bridge network with routes to the services your organisation uses. The person responsible for your installation supplies the Console workspace download, a service identity enrolled for the same organisation, TLS certificate and private key, trusted CA and the service configuration issued for that environment and runtime release. For a new publisher, the deployment owner supplies an empty catalogue and Node-specific signing, encryption, source and delivery material. The publisher custodian signs the first registration with the guided enrolment command below. [Service enrolment](RELEASE_AND_NODE_INSTALLATION.md) · [Publisher configuration](AGENT_DEPLOYMENT.md) · [Gateway configuration](GATEWAY_QUICKSTART.md)

Prepare a private bundle directory on this machine. Use real files and directories owned by the service account with access restricted to it. Put the issued service configuration at `config/config.json` and the CA at `tls/ca.crt`. The network listener inside the container is `0.0.0.0:8443`. Use the enrolled network service configuration with `deployment` set to `kubernetes` (the runtime's network service mode). File references under `/run/` resolve into matching directories inside the bundle. For example, `/run/tls/server.key` resolves to `tls/server.key`.

| Service | Directories that may be mounted read-only |
| --- | --- |
| Publisher Node | config, tls, material, public, source-credentials, canaries, delivery, enrolment |
| Consumer Gateway | config, tls, material, public, oauth, vault, trust, identity, credentials |

### Register a new Publisher Node

Complete publisher workspace setup and verify its organisation key. Ask the deployment owner for the dedicated Node bundle and assigned Node ID. For this first registration, put the single-publisher empty catalogue under `public/` or `config/`, leave `registration` empty, and include the source binding and delivery binding for your own organisation. Key and binding paths in the configuration must point into the service directories above. Provide ordinary `config/`, `public/` and `canaries/` directories. Use the Node’s Ed25519 signing key, its separate HPKE key material, and the delivery key and credential issued for this provider. Keep the organisation signer in the publisher workspace. [Prepare source and delivery bindings](PUBLISHER_ADMIN_GUIDE.md#3-connect-the-organisation-key-and-publisher-node)

~~bash
./opencheque publisher enrol
~~

Select the prepared bundle. The helper shows the Node ID, environment, public signing key and source and delivery fingerprints. Check the identity with your deployment owner, then type `ENROL`. One offline container derives the public registration from the Node bundle. A separate short-lived container signs the empty registration with your chosen custodian. The helper saves the signed result in `config/config.json` and keeps the previous configuration under `config/turnkey-revisions/`. Complete service enrolment with your operator and start the Node while its registration is current. The generated registration is valid for one hour. Your deployment owner manages subsequent registration renewal. Your DNS administrator and operator still complete domain proof, service admission and certificate issuance.

Put only the files required by that single workload inside those directories. Keep the organisation signer, its credentials and backup material in a separate place. Have your network administrator provide the bridge name, a certificate hostname and a free local port of 1024 or higher. Publish the service through the approved TLS route for your installation. The launcher binds its host port to loopback.

## Start and check the service

From the verified kit directory, choose the command for your role. Set `OC_WORKSPACE_FILE` to your downloaded workspace file to skip the file prompt. To select a separate profile on a shared account, set `OC_PROFILE` to a distinct short name before running any command.

~~~bash
./opencheque publisher node check
./opencheque publisher node start
./opencheque publisher node status
~~~

~~~bash
./opencheque consumer gateway check
./opencheque consumer gateway start
./opencheque consumer gateway status
~~~

At **check**, enter the workspace file and private bundle directory. At **start**, confirm the network, hostname and host port and type `START`. Success reports a running container and a verified HTTPS health check. Then check admission or integration status in the Console. For a publisher, proceed through Studio approval, signing, activation and canary checks. For a consumer, prepare the access directory for the [first request](CONSUMER_CONTAINER.md).

Use `./opencheque publisher node restart` or `./opencheque consumer gateway restart` after an authorised configuration change for the same release. Keep the bundle at its original path and retain the private service state and backup. For upgrades or certificate and credential rotation, follow your deployment owner's release process. [Customer operations](CUSTOMER_OPERATIONS.md)
