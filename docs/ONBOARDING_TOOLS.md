# Tools for your onboarding route

Complete the [Linux CLI installation](LINUX_INSTALL.md) first. Use the sections below when your role guide reaches signing, service deployment or application integration. Your installation operator is the team that runs your OpenCheque Console. Your Linux, Kubernetes, DNS or security administrator may be a different person.

## Publisher signing

Choose **one** custody route with the person authorised to protect your organisation key. A signer is the program or device that produces a signature while keeping the private key under your control.

| Your equipment | What OpenCheque supplies | What you install or obtain |
| --- | --- | --- |
| Ordinary Linux server | A Python PKCS#11 adapter, its dependency lock, and a configuration helper | Install SoftHSM2, OpenSC and OpenSSL in [Linux installation, step 4](LINUX_INSTALL.md#4-install-what-your-role-uses). Follow the [plain Linux key walkthrough](PUBLISHER_ADMIN_GUIDE.md#plain-linux-signer-walkthrough) to initialise the token, generate a key, export its public part, publish it and sign. |
| Hardware security module (HSM) | The same adapter and helper | Obtain the model-specific Linux PKCS#11 library, access to a token, a PIN delivery method and the vendor's setup instructions from the HSM owner. Use the [hardware signing guide](PKCS11_SIGNER.md) to install the adapter and test access. [OpenSC tools](https://github.com/OpenSC/OpenSC/wiki) |
| OpenBao Transit | A Python adapter using the OpenBao HTTPS API and a signer configuration helper. Both run directly from your checkout. | Ask the OpenBao administrator for the HTTPS address, CA certificate file, Kubernetes auth role, projected workload JWT file and Transit key name. The signing workload uses these inputs. Follow the [OpenBao signer commands](PUBLISHER_ADMIN_GUIDE.md#3-connect-the-organisation-key-and-publisher-node). [OpenBao installation](https://openbao.org/docs/install/) · [Transit](https://openbao.org/docs/secrets/transit/) · [Kubernetes authentication](https://openbao.org/docs/auth/kubernetes/) |

To see what the supplied configuration helper accepts, run `python3 "$CUSTOMER_KIT/tools/configure-signer.py" --help`. The helper writes a local configuration pointing to the selected adapter. `oc admin init-org-key` and `oc admin sign` invoke that adapter. Keep its configuration and any credentials on the signing machine.

## Deploy a Publisher Node or Subscriber Gateway

The Publisher Node evaluates claims on the publisher's infrastructure. The Subscriber Gateway serves the consumer's backend. Both Linux programs come in the verified image. The kit includes a Helm chart to install one role at a time. The operator hosts the Console, Claim Studio and beneficiary consent pages and gives you the URLs. Open those URLs in your browser.

1. Ask your infrastructure team for a Kubernetes cluster, approved namespace, registry repository, scoped cluster access (a **kubeconfig**), and the registry and secret-store permissions for the role you deploy. A **context** names a cluster and identity in your kubeconfig. Install the tools below on your deployment workstation. Local signing and offline receipt verification need no cluster.
2. Use `kubectl config get-contexts` to list the contexts your team issued. Confirm the intended cluster and namespace with them. Use `helm version --short` to check Helm. If your team deploys workloads for you, give them the chart, selected values file and approved digests instead.
3. Follow [release installation](RELEASE_AND_NODE_INSTALLATION.md#run-a-container-or-mirror-the-image) to mirror the verified archive to the registry and compare the manifest digest. Your cluster must be able to pull that image. Review the [required configuration files and Secret mappings](RELEASE_AND_NODE_INSTALLATION.md#configure-the-files-each-role-reads) with your infrastructure team before deployment.

| Third-party tool | Why and when you need it | Official installation or setup |
| --- | --- | --- |
| kubectl | Read cluster contexts, inspect your namespace and check deployment readiness | [Install kubectl on Linux](https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/) |
| Helm | Render and install the role chart | [Install Helm](https://helm.sh/docs/intro/install/) |
| Skopeo | Copy the signed image into your registry while preserving its digest. On Debian/Ubuntu, install with `sudo apt-get install -y skopeo` and check with `skopeo --version`. | [Skopeo installation](https://github.com/containers/skopeo/blob/main/install.md) |
| Podman | Optional local container run using `podman load` and `podman run`. On Debian/Ubuntu, install with `sudo apt-get install -y podman` and check with `podman --version`. | [Podman installation](https://podman.io/docs/installation) |
| External Secrets Operator (ESO) | Projects values from your approved secret provider into namespaced Kubernetes Secrets. A cluster administrator installs ESO and configures an authenticated SecretStore. | [Install ESO](https://external-secrets.io/latest/introduction/getting-started/) · [AWS SecretStore example](https://external-secrets.io/latest/provider/aws-secrets-manager/) · [Vault-compatible SecretStore](https://external-secrets.io/latest/provider/hashicorp-vault/) |
| Terraform | Optional publisher deployment route for teams that already manage Kubernetes with Terraform | [Install Terraform](https://developer.hashicorp.com/terraform/install) · [OpenCheque module instructions](../deploy/terraform/publisher-node/README.md) |

Generate an **offline preview** of the supplied chart with Helm. Choose your role, then run the commands in the same Bash shell. These commands write a working copy of the example values and render a local YAML file. No cluster credential is needed for a preview.

~~~bash
read -r -p 'Role (publisher-node or subscriber-gateway): ' ROLE
(
  set -eu
  case "$ROLE" in publisher-node|subscriber-gateway) ;; *) echo 'Choose one of the two role names.' >&2; exit 1;; esac
  work=$(mktemp -d "$HOME/opencheque-deploy-XXXXXXXX")
  cp "$CUSTOMER_KIT/deploy/$ROLE.example.yaml" "$work/values.yaml"
  helm lint "$CUSTOMER_KIT/charts/opencheque" -f "$work/values.yaml"
  helm template "$ROLE" "$CUSTOMER_KIT/charts/opencheque" -f "$work/values.yaml" > "$work/rendered.yaml"
  printf 'Edit your role values here: %s/values.yaml\nPreview: %s/rendered.yaml\n' "$work" "$work"
)
~~~

Have the cluster owner review the registry digest, namespace, Secret names, file mounts, network routes and persisted state in your values. In the role guide, set `PUBLISHER_VALUES` or `GATEWAY_VALUES` to the **absolute path of that reviewed file**, `KUBE_CONTEXT` to the approved context and the namespace variable to its assigned name. Only then run `helm upgrade --install`. A chart installed without the enrolled service identity, signed configuration and required credentials cannot serve traffic.

## Connect a source or a consumer application

| Task | What you can run from the kit | External software or handoff |
| --- | --- | --- |
| Map publisher records | `oc connect init` creates the binding and mapping files. The [record-source walkthrough](RECORD_SOURCE_CONTRACT.md) shows how to run the included HTTPS reference adapter with `oc connect serve`, validate it and test the mapping. | For native database access obtain a scoped account, CA certificates and a supported driver for your database. [Supported databases and connection routes](DATABASE_CONNECTIONS.md) · [Driver setup and validation](DRIVER_MOUNT.md) · [PostgreSQL ODBC](https://odbc.postgresql.org/) · [Microsoft ODBC driver for SQL Server on Linux](https://learn.microsoft.com/en-us/sql/connect/odbc/linux-mac/installing-the-microsoft-odbc-driver-for-sql-server) |
| Consumer Python backend | Install the bundled SDK and run `first_answer.py --help` in [Linux installation, step 4](LINUX_INSTALL.md#4-install-what-your-role-uses). Try the [offline sample](../examples/consumer/offline-receipt/README.md) before using funds. | Python 3.11 or newer with venv. Your consumer engineer provides the private Gateway URL, an application-token file and its trusted CA for a live request. |
| Consumer JavaScript or TypeScript backend | Build the kit's SDK with npm and install the resulting package into your application. The consent component and receipt verifier are exports of that package. [SDK install and import checks](SDK_BUILD.md#typescript) | Use Node.js 22 or newer with npm. [Node.js downloads](https://nodejs.org/en/download) · [npm installation](https://docs.npmjs.com/downloading-and-installing-node-js-and-npm) |
| Verify a publisher request-audit export | Run `python3 "$CUSTOMER_KIT/tools/verify-request-audit.py" --help` for the required export, witnessed checkpoint and pinned public key inputs. This tool checks the publisher audit record. Consumer answer receipts use `first_answer.py check`. | Python and OpenSSL. [OpenSSL](https://openssl-library.org/) |
