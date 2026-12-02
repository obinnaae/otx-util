# Install the customer runtime

The Linux amd64 OCI archive contains the Publisher Node, Subscriber Gateway and OpenCheque CLI. The shared CLI provides signing, source configuration, offering checks, receipt verification and the Record Source Contract reference adapter. Its help also lists local synthetic lab commands. Customer onboarding uses the commands in the two administrator guides. The image includes the Z3 analyzer, unixODBC, the PostgreSQL driver and third-party notices. Switchboard, Studio and hosted consent are accessed at the origins issued to your organisation.

## Verify a release

The directory `releases/sandbox-linux-amd64` is a signed sandbox distribution. Obtain the authorised SHA-256 fingerprint of the sandbox release public key from your installation operator over an independent channel. Compare it to `sha256sum trust/sandbox-release.pub` before using this copy. The release key is distinct from your organisation key and service TLS keys.

With Python 3.11+ and Cosign 3 on PATH, run from the checkout:

~~~bash
install -d "$HOME/.local/bin"
python3 tools/verify-release.py releases/sandbox-linux-amd64 \
  --channel sandbox --key trust/sandbox-release.pub --install-oc "$HOME/.local/bin/oc"
export PATH="$HOME/.local/bin:$PATH"
oc claim templates
~~~

The verifier checks the release, image and SPDX signatures, signed artifact hashes, OCI layer content addresses, platform and executable hashes before installing the CLI. The output path must be new. Sandbox verification uses the independently pinned signing key in offline mode. Use the printed **release manifest digest** for publisher registration and offline evidence policy. Use the **image manifest digest** for Kubernetes workload images. Your installation must admit this release before it serves traffic.

The native CLI needs a compatible Linux amd64 userspace and unixODBC. Studio analysis uses Z3. The included image supplies the matching libraries and executable. On a different host architecture, obtain a supported release from the installation operator.

## Run a container or mirror the image

After verification, the following runs a local CLI check with the packaged runtime. Podman and a container registry are optional for a client that uses only the Gateway SDK.

~~~bash
RELEASE=releases/sandbox-linux-amd64
podman load -i "$RELEASE/image.oci.tar"
IMAGE_ID=$(jq -r .image_config_digest "$RELEASE/release.json")
podman run --rm --network none --entrypoint /usr/local/bin/oc "$IMAGE_ID" claim templates
~~~

For native CLI operations that perform local SMT analysis, use the Z3 executable from the same verified image. From the shell above, copy it into a new private directory and set the analyzer path before running the native CLI. The container already has this path configured internally.

~~~bash
(
  set -eu
  cid=$(podman create --network none "$IMAGE_ID")
  trap 'podman rm "$cid" >/dev/null' EXIT
  install -d -m 0700 "$HOME/.local/lib/opencheque"
  test ! -e "$HOME/.local/lib/opencheque/z3"
  podman cp "$cid:/usr/local/libexec/opencheque/z3" "$HOME/.local/lib/opencheque/z3"
) && export OPENCHEQUE_ANALYZER="$HOME/.local/lib/opencheque/z3"
"$OPENCHEQUE_ANALYZER" --version
~~~

For Kubernetes, copy the verified image into the organisation's registry with digest preservation. Set `DESTINATION` to a registry repository and tag you own. Check the destination before installing.

~~~bash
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

Obtain the installation's approved production package, independent production trust key, attestation/transparency policy and enrolled identities. The sandbox key and archive establish sandbox provenance only. For production packages matching this customer format, use `--channel production`; Cosign's transparency verification is enabled. For other release formats use the verification instructions issued with the production package. Record both digests and the previous release. Roll out one node at a time, retaining its persistent state. Re-sign its registration with the approved release digest, refresh its enrolment token where required, and confirm heartbeat, delivery and canary admission before routing traffic. A release change can require updated consumer receipt allowlists.
