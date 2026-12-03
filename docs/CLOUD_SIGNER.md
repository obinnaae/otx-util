# Connect a cloud signing key

Use this route if your organisation already has a signing key in AWS Key Management Service (KMS) or Google Cloud KMS. Ask the person who manages the key to connect the signing workload once. Give the publisher administrator the public fingerprint when it is ready. Daily publishing uses the same organisation key until the custodian rotates it.

## What to ask the key custodian for

| Provider | Key to select | Permissions for the signing workload |
| --- | --- | --- |
| AWS KMS | An asymmetric `ECC_NIST_EDWARDS25519` key with usage `SIGN_VERIFY`. Copy the full key ARN, including region, account and key ID. | Grant `kms:GetPublicKey` and `kms:Sign` for that key. Authorise plain `ED25519_SHA_512` with `MessageType=RAW`. |
| Google Cloud KMS | An enabled `ASYMMETRIC_SIGN` key version with algorithm `EC_SIGN_ED25519`. Copy the full version resource name ending in a number. | Grant `cloudkms.cryptoKeyVersions.viewPublicKey` and `cloudkms.cryptoKeyVersions.useToSign` on the selected key. |
| Local hardware HSM | A non-exportable Ed25519 signing key accessible through your vendor’s Linux PKCS#11 module. | Follow the [hardware HSM guide](PKCS11_SIGNER.md) to connect a token and supply its login securely. |

OpenCheque signs the original document using pure Ed25519. AWS accepts a maximum of 4,096 bytes for the complete encoded JWS signing input (header, dot and encoded payload). For larger offerings or registrations choose a provider that accepts the required size, such as the Google adapter within its provider and OpenCheque limits. Pre-hashing the document would produce a different signature. Confirm algorithm and protection-level availability for your region with the custodian. [AWS key specifications](https://docs.aws.amazon.com/kms/latest/developerguide/asymmetric-key-specs.html) · [AWS signing limits](https://docs.aws.amazon.com/kms/latest/APIReference/API_Sign.html) · [Google signing algorithms](https://cloud.google.com/kms/docs/algorithms) · [Google key access permissions](https://cloud.google.com/kms/docs/reference/permissions-and-roles)

Use the provider's workload identity for the dedicated signing process. On AWS this can be the workload’s IAM role. On Google Cloud use an attached service account or workload identity federation with Application Default Credentials. Keep provider credentials out of the onboarding file, Console, logs, and Publisher Node. The adapter needs outbound HTTPS to KMS and the selected identity provider. [AWS workload credentials](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/credentials.html) · [Google Application Default Credentials](https://cloud.google.com/docs/authentication/application-default-credentials)

On a shared cloud VM, the VM identity must have no permission to use the organisation signing key. A container that can reach the instance metadata endpoint may obtain credentials for that identity. Assign the KMS signing grant to a workload identity available only to the short-lived signing container, and restrict access to its token and metadata route. If your cloud setup only supports a VM-wide signing identity, place the signing workload on a separate host with access restricted to authorised approvers. Have the cloud administrator check which identity the running Publisher Node can obtain and verify that it has no signing grant for this key.

## Enter the provider settings

Use these settings in the cloud signer configuration. Replace the example identifier with your custodian’s value, then mount the file into the signing workload. The identifier pins the key. Keep sandbox and production identities and keys separate.

**AWS**

~~~json
{"provider":"aws-kms","key":"arn:aws:kms:us-east-1:111122223333:key/12345678-1234-1234-1234-123456789abc"}
~~~

**Google Cloud**

~~~json
{"provider":"google-cloud-kms","key":"projects/example/locations/us-east1/keyRings/org/cryptoKeys/publisher/cryptoKeyVersions/3"}
~~~

The adapter opens an existing key during onboarding. Provision the key using your cloud account’s approved process first. Rotation requires a new immutable key reference and the publisher’s normal public-key rotation and verification. [AWS asymmetric keys](https://docs.aws.amazon.com/kms/latest/developerguide/create-asymmetric-cmk.html) · [Google Cloud asymmetric signing](https://cloud.google.com/kms/docs/create-validate-signatures)


## Check the connection from your own signer

For a Linux custodian workstation using the public kit directly, complete [Linux installation](LINUX_INSTALL.md), then save the chosen JSON above as a file named `provider.json` in a private directory. In the following commands, run in that directory and use the cloud workload identity that owns signing access. The virtual environment contains the official cloud SDKs and the Ed25519 verifier. [AWS KMS public key API](https://docs.aws.amazon.com/kms/latest/APIReference/API_GetPublicKey.html) · [Google Cloud KMS signing API](https://cloud.google.com/kms/docs/reference/rest/v1/projects.locations.keyRings.cryptoKeys.cryptoKeyVersions/asymmetricSign)

~~~bash
set -e
umask 077
python3 -m venv signer-venv
signer-venv/bin/python -m pip install --require-hashes -r "${CUSTOMER_KIT:?set your kit path}/tools/cloud-signer-requirements.lock"
python3 "$CUSTOMER_KIT/tools/configure-signer.py" cloud "$PWD/provider.json" "$PWD/org-signer.json" \
  --python "$PWD/signer-venv/bin/python"
printf '%s\n' '{"v":1,"operation":"public"}' | \
  signer-venv/bin/python "$CUSTOMER_KIT/tools/cloud-signer.py" "$PWD/provider.json"
~~~

A successful connection prints the public key in base64url and its adapter version. AWS uses version 1 for each immutable key ARN. Google returns the selected KMS key version. To confirm signing permission, create a local signature over the public sample offering. This operation makes a provider signing request and may incur a KMS charge. It leaves your catalogue unchanged.

~~~bash
read -r -p 'Publisher domain registered for this workspace: ' ORG_DOMAIN
oc admin init-org-key "$PWD/org-signer.json" "$ORG_DOMAIN" "$PWD/org-public"
jq .offering "$CUSTOMER_KIT/examples/publisher/occupancy/draft.json" > sample-offering.json
oc admin sign "$PWD/org-signer.json" oc-offering+jwt sample-offering.json sample-offering.jws
~~~

Expect `sample-offering.jws` to be created. The adapter checks the provider's returned signature locally, and the CLI independently verifies the signature. Continue with [publisher onboarding](PUBLISHER_ADMIN_GUIDE.md) to publish your public key under your own domain and sign the approved offering for your workspace. If the public lookup fails, check the key identifier, algorithm, workload identity and permission to read the key. If only signing fails, check signing permission, message size, and the key's enabled state.

**Testing your integration.** Run `signer-venv/bin/python "$CUSTOMER_KIT/tests/test_cloud_signer.py" -v` to exercise both provider contracts with fresh Ed25519 keys and synthetic API responses. Having `oc` on PATH also runs the CLI signature round trip. This local test uses no cloud account. A real lookup and sample signature with your workload identity, as above, verify your tenant’s IAM policy, network path and key.
