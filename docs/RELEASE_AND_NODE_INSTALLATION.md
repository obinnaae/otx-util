# Install the customer runtime

The Linux amd64 OCI archive contains the Publisher Node, Subscriber Gateway and OpenCheque CLI. The shared CLI provides signing, source configuration, offering checks, receipt verification and the Record Source Contract reference adapter. Its help also lists local synthetic lab commands. Customer onboarding uses the commands in the two administrator guides. The image includes the Z3 analyzer, unixODBC, the PostgreSQL driver and third-party notices. Switchboard, Studio and hosted consent are accessed at the origins issued to your organisation.

## Verify a release

For a first installation, follow the [complete Linux commands](LINUX_INSTALL.md). They install the operating-system dependencies and Cosign, obtain the trusted key fingerprint, check it, and use the kit's verifier to install and test `oc`. Publisher rule authors can also install the authenticated Z3 executable through the same verifier. Use this procedure on each machine that runs the CLI.

The verifier checks the release, image and SPDX signatures, signed artifact hashes, OCI layer content addresses, platform and executable hashes before installing. Record the **release manifest digest** for publisher registration and offline evidence policy. Record the **image manifest digest** for Kubernetes workload images. Your installation must admit the release before it can serve traffic.

## Run a container or mirror the image

Install the tools for your chosen route using the [official downloads and installation commands](ONBOARDING_TOOLS.md#deploy-a-publisher-node-or-subscriber-gateway). After verification, the following runs a local CLI check with the packaged runtime. Podman and a container registry are optional for a client that uses only the Gateway SDK.

~~~bash
RELEASE="${CUSTOMER_KIT:?set the checkout path}/releases/sandbox-linux-amd64"
podman load -i "$RELEASE/image.oci.tar"
IMAGE_ID=$(jq -r .image_config_digest "$RELEASE/release.json")
podman run --rm --network none --entrypoint /usr/local/bin/oc "$IMAGE_ID" claim templates
~~~

For Kubernetes, copy the verified image into the organisation's registry with digest preservation. Set `DESTINATION` to a registry repository and tag you own. Check the destination before installing.

~~~bash
RELEASE="${CUSTOMER_KIT:?set the checkout path}/releases/sandbox-linux-amd64"
read -r -p 'Destination registry/repository:tag approved by your cluster administrator: ' DESTINATION
skopeo copy --preserve-digests "oci-archive:$RELEASE/image.oci.tar" "docker://${DESTINATION:?}"
expected=$(jq -r .image_manifest_digest "$RELEASE/release.json")
actual="sha256:$(skopeo inspect --raw "docker://$DESTINATION" | sha256sum | cut -d' ' -f1)"
test "$actual" = "$expected"
~~~

Use `registry/repository@sha256:…` in the reviewed values. Select `deploy/publisher-node.example.yaml` or `deploy/subscriber-gateway.example.yaml`. The Helm chart installs the selected role into its own namespace. Terraform users can use `deploy/terraform/publisher-node`. Supply namespace-scoped TLS, protected configuration, trust roots, source/vault bindings, authorisation and egress routes. The example hostnames, namespace selectors and digest are placeholders. Each role needs its organisation-specific ServiceConfig and its installation's trust material before it can become ready. [Publisher setup](PUBLISHER_ADMIN_GUIDE.md) · [Consumer setup](CONSUMER_ADMIN_GUIDE.md)

Install External Secrets Operator and a ready namespace-scoped SecretStore first if using external projection. Map remote secret properties to Kubernetes Secret names and file paths used in your values. ESO can project credentials and TLS material. Keep the organisation signer behind the custodian’s signing adapter.

### Configure the files each role reads

Use the installation operator’s enrolment handoff to assemble the ServiceConfig for your role. It contains protected fields. Project it as a Secret named `publisher-configuration` or `gateway-configuration`, with a `config.json` property. The chart passes `/run/config/config.json` to the selected executable. Match every file path in the configuration to a volume mount in the values. Keep the complete configuration and all credentials in your own secret store.

| Role | Required handoff and customer inputs |
| --- | --- |
| Both | Environment, role identity, approved release-manifest digest, HTTPS listener and TLS files under `/run/tls`, enrolled peer identities and routes, authenticated catalogue and independently trusted public keys. |
| Publisher Node | Publisher and node IDs, service signing and HPKE material, signed registration, source binding and scoped read-only credentials, mapping and offering canaries, delivery binding and provider credentials where applicable. Point writable state at the persistent volume. |
| Subscriber Gateway | Consumer and Gateway identities, service signing material, application credential, OAuth client configuration and its mounted secret, vault binding and credential, publisher and receipt trust policy, and the authorised backend ingress. |

For ESO, map each remote property into the named Secret using the exact file name read by your configuration. The [provider example](../deploy/aws-provider.example.yaml) projects the three publisher TLS files. Supply corresponding mappings for the remaining referenced Secrets. The publisher example also mounts the `publisher-public` ConfigMap for approved nonsecret documents. Confirm all referenced resources exist in the workload namespace. Review the egress list with the installation operator, including your actual DNS, peer, source, delivery, identity, trust and vault routes as applicable. The example selectors assume in-cluster peers. For external services use your cluster's approved egress controls.

The customer archive has its own release-manifest digest. Ask your installation operator to enrol that digest for this sandbox before registering a node or allowing its receipts. The `image_manifest_digest` pins the image in your container registry. The `release_manifest_digest` printed by the verifier identifies the signed release for registration and receipt policy.

## Production and upgrades

Ask the production installation operator for the authorised customer-format package directory, its public-key file and the transparency-verification policy. In the production Console, select your workspace, open **Settings → Onboarding → Release-signing key**, confirm **Production**, and copy the SHA-256 fingerprint. If it is unavailable, confirm the value through an authenticated operator channel. Obtain the production service origins and enrolled identities separately. If the operator distributes another format, use that format's signed installation instructions.

For a production package in this kit's format, install Git, Python, unixODBC and Cosign from [Linux setup](LINUX_INSTALL.md#1-prepare-the-machine). Keep the production executable in its own directory. Run in Bash as the production deployment account:

~~~bash
(
  set -eu
  umask 077
  read -r -p 'Absolute path of the approved production package directory: ' release
  read -r -p 'Absolute path of its production public key file: ' key
  read -r -p 'Independently supplied production key SHA-256: ' fingerprint
  [[ "$fingerprint" =~ ^[0-9A-Fa-f]{64}$ ]] || { echo 'Expected 64 hexadecimal characters.' >&2; exit 1; }
  bin="$HOME/.local/share/opencheque/production/bin"
  install -d -m 700 "$bin"
  tmp=$(mktemp -d)
  trap 'rm -f "$tmp/release.pub"; rmdir "$tmp"' EXIT
  install -m 0600 "$key" "$tmp/release.pub"
  printf '%s  %s\n' "${fingerprint,,}" "$tmp/release.pub" | sha256sum --check -
  python3 "${CUSTOMER_KIT:?set the checkout path}/tools/verify-release.py" "$release" \
    --key "$tmp/release.pub" --channel production --install-oc "$bin/oc"
  "$bin/oc" help
)
~~~

After successful verification, use `export PATH="$HOME/.local/share/opencheque/production/bin:$PATH"` in the production shell and check `command -v oc`. Record both digests and the previous release. Roll out one node at a time, retaining its persistent state. Re-sign its registration with the approved release digest, refresh its enrolment token where required, and confirm heartbeat, delivery and canary admission before routing traffic. A release change can require updated consumer receipt allowlists.
