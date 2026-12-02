# Publisher node deployment

Use this module to install your Publisher Node in an existing Kubernetes namespace with the Helm chart in this kit. Terraform does not provision a database, an identity provider, a signing key or a secret value. Use the publisher's existing cluster and secret provider; install ESO and reconcile required files first.

1. Verify the release image and SBOM against the independently trusted release key using the release verification workflow. Pin the resulting image manifest digest in the workload values. A tag or image config digest is not sufficient.
2. Prepare a publisher namespace, a SecretStore and ExternalSecrets for TLS, the node's signer/HPKE material, its signed registration, configuration and database credentials. Keep secret values outside chart values and Terraform state.
3. Adapt deploy/publisher-node.example.yaml. Supply the complete service configuration from the onboarding workflow, including the publisher-signed SourceBinding digest and synthetic canaries. Use oc connect driver add for a licensed driver mount if needed.
4. From this directory run terraform init, terraform validate, then terraform plan with kubeconfig, kube_context, namespace and values_path. Review the planned resources and use terraform apply in your deployment pipeline. Pin and commit the generated .terraform.lock.hcl.
5. Readiness succeeds only after node source admission. Inspect the node's content-free status and heartbeat, then continue the documented sandbox gates. This deployment does not itself publish an offering or authorize production traffic.

Use an encrypted, access-controlled remote Terraform state backend selected by the publisher. The example leaves backend selection to deployment configuration. Do not add secret values to Terraform variables, Helm values, shell arguments or Git.
