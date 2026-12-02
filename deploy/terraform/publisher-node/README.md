# Publisher node deployment

Start with [the deployment tools and cluster handoff](../../../docs/ONBOARDING_TOOLS.md#deploy-a-publisher-node-or-subscriber-gateway). [Install Terraform on Linux](https://developer.hashicorp.com/terraform/install) and run `terraform version` to check the executable.

Use this module to install your Publisher Node in an existing Kubernetes namespace with the Helm chart in this kit. Terraform does not provision a database, an identity provider, a signing key or a secret value. Use the publisher's existing cluster and secret provider; install ESO and reconcile required files first.

1. Verify the release image and SBOM against the independently trusted release key using the release verification workflow. Pin the resulting image manifest digest in the workload values. A tag or image config digest is not sufficient.
2. Prepare a publisher namespace, a SecretStore and ExternalSecrets for TLS, the node's signer/HPKE material, its signed registration, configuration and database credentials. Keep secret values outside chart values and Terraform state.
3. Adapt deploy/publisher-node.example.yaml. Supply the complete service configuration from the onboarding workflow, including the publisher-signed SourceBinding digest and synthetic canaries. Use oc connect driver add for a licensed driver mount if needed.
4. From this directory run terraform init, terraform validate, then terraform plan with kubeconfig, kube_context, namespace and values_path. Review the planned resources and use terraform apply in your deployment pipeline. Pin and commit the generated .terraform.lock.hcl.
5. Readiness succeeds only after node source admission. Inspect the node's content-free status and heartbeat, then continue the documented sandbox gates. This deployment does not itself publish an offering or authorize production traffic.

Use an encrypted, access-controlled remote Terraform state backend selected by the publisher. The example leaves backend selection to deployment configuration. Do not add secret values to Terraform variables, Helm values, shell arguments or Git.


## Validate the supplied module

Run this local check after cloning the kit. It downloads the locked Helm provider and checks the module without connecting to a cluster or applying a change.

~~~bash
terraform -chdir="${CUSTOMER_KIT:?set the checkout path}/deploy/terraform/publisher-node" init -backend=false -lockfile=readonly
terraform -chdir="$CUSTOMER_KIT/deploy/terraform/publisher-node" validate
~~~

For deployment, have your infrastructure team configure the approved state backend and initialise it in their deployment workspace. Set the four inputs with the values from the cluster handoff and review the plan there.

~~~bash
read -r -p 'Absolute path of the approved kubeconfig: ' TF_VAR_kubeconfig
read -r -p 'Approved Kubernetes context: ' TF_VAR_kube_context
read -r -p 'Assigned publisher namespace: ' TF_VAR_namespace
read -r -p 'Absolute path of the reviewed publisher values file: ' TF_VAR_values_path
export TF_VAR_kubeconfig TF_VAR_kube_context TF_VAR_namespace TF_VAR_values_path
terraform -chdir="$CUSTOMER_KIT/deploy/terraform/publisher-node" plan
~~~
