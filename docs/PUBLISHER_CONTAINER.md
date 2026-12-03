# Connect your publisher

Use a Linux amd64 machine your organisation controls and a trusted OpenCheque Console address. The launcher uses Podman or Docker, Bash, curl and the system checksum tools. It installs the verified OpenCheque CLI inside each short-lived tool container. [Install Podman](https://podman.io/docs/installation) · [Install Docker Engine](https://docs.docker.com/engine/install/)

On your first visit, sign in to the Console address supplied by your installation operator. Select your publisher workspace and open **Settings → Onboarding**. Choose **Download workspace file**, then **Copy Linux setup command**. Paste the command into a Bash terminal on your Linux machine. It checks and opens the customer kit for this environment. Complete setup using the numbered steps below. [Install the Linux prerequisites](LINUX_INSTALL.md#guided-container-setup)

If you use the Console on a different computer, transfer the workspace download to your own Linux account using your organisation’s approved private file transfer, such as SFTP. Enter its full Linux path at the prompt, for example `/home/alex/Downloads/opencheque-publisher-workspace.json`. Use the same private transfer for the short-lived Studio signing request. Keep that file out of email, shared drives, logs and support tickets. Delete both copies of the signing request after Studio acknowledges submission or the request expires.

## Try an offline sample

From the verified customer kit directory, run the practice command:

~~~bash
./opencheque publisher practice
~~~

The first run verifies the release and prepares its tools. The practice creates a local software signing key, signs the supplied occupancy offering and verifies its signature. Repeat the command to check that the key survives a container restart. Practice has its own local storage, uses synthetic records and makes no publication or charge.

## Connect your real sandbox workspace

1. Sign in to the Console address supplied by your installation operator, select **Publisher** and open **Settings → Onboarding**. Download the publisher workspace file and compare the release fingerprint with the one for your installation. Confirm the exact registered domain with your workspace owner.
2. The copied Linux setup command starts the guided publisher setup. To resume it later, change to the verified customer kit directory and run `./opencheque publisher`. At the prompts, enter the path to the workspace file, press Enter for the local signer, supply the registered domain, and enter the independently confirmed Console address. If your operator supplied a private HTTPS CA, set `OC_CONSOLE_CA` to that certificate file before setup. Use `OC_PROFILE` to give separate organisations separate workspaces on the same Linux account.
3. Give the printed public key file and DNS record to the person who manages your organisation’s website and DNS. In **Settings → Onboarding** verify the organisation key. Keep your signing token and credentials with your organisation.
4. If this is your first Node, use the approved service bundle and run `./opencheque publisher enrol`, then start the enrolled service. [Register and start your Node](LINUX_SERVICE_BUNDLE.md#register-a-new-publisher-node) In **Claim Studio**, review the offering, complete its approval and download the publication action. Use the second command below, check the displayed offering, price, purposes and revision, then type `PUBLISH`. The helper gets the approved contents directly from the trusted Console, checks the digest and submits the organisation signature. Return to Studio for the publication and canary status.

~~~bash
./opencheque publisher
~~~

~~~bash
./opencheque publisher sign "$HOME/Downloads/opencheque-publisher-action.json"
~~~

`PENDING_CANARIES` means the Switchboard accepted the signed offering. It becomes available to consumers once the required Node registration, data-source, delivery and offering checks pass. [Publisher Node setup and checks](PUBLISHER_ADMIN_GUIDE.md)

When Studio accepts the signature, activate that revision from the workspace that signed it. Have the publisher’s source owner supply synthetic source cases for the offering in `canaries/<offering-id>.json` inside the enrolled service bundle, or at its configured path under `/run/canaries/`. The checks exercise the deployed source. The Studio simulation uses a separate set of cases.

~~~bash
./opencheque publisher activate
./opencheque publisher node restart
~~~

Check the publisher, environment, Node, offering and digest before typing `ACTIVATE`. Activation imports the accepted manifest with the verified CLI, checks the previous signed offering and preserves the previous service configuration. Running it again for the installed revision reuses the existing signature. Kubernetes owners roll out the updated catalogue and registration through their approved deployment process. In Studio request the Node canary for this revision and check admission before inviting a consumer to try it. If the Node registration has expired, ask the deployment owner for a current custodian-signed registration. AWS KMS limits the complete registration signing input to 4,096 bytes. Larger catalogues need a compatible signer capable of signing their complete registration. [Cloud signing limits](CLOUD_SIGNER.md)

A Studio action is a short-lived credential bound to a particular publisher and revision. Keep it in your private downloads and sign while your issuing Console session is active. If it expires or the revision changes, get another action from Studio. If a response is interrupted, retry with the same action. The helper retains the exact signature and can recover an already submitted result. Declining the final prompt produces no new signature. The status command shows the last result saved on this machine:

~~~bash
./opencheque publisher status
~~~

## Use your existing signer

Choose this route if your security team already operates a signing service or a hardware security module. Ask its custodian for a dedicated directory containing `provider.json` and only the key references, libraries or short-lived authentication files this publisher needs. Enter the directory at the signer prompt, or set `OC_SIGNER_DIR` before setup. The helper remembers the directory for subsequent signing. Inside the container the directory is mounted read-only at `/provider`. Provider file paths must use that location, including mounted PIN or JWT paths. Keep the dedicated directory in the same location. The public key must match the original organisation key.

| Custody option | What to provide |
| --- | --- |
| AWS KMS or Google Cloud KMS | A supported Ed25519 key reference in `provider.json` and the provider’s workload identity. The image contains the SDK and adapter. Use `/provider/...` for projected identity file paths. [Cloud signing setup](CLOUD_SIGNER.md) |
| PKCS#11 hardware token | Your module and its runtime dependencies, token serial, key ID and private PIN file in the [adapter configuration](PKCS11_SIGNER.md). For a directly attached device set `OC_PKCS11_DEVICE` to the device node assigned by your HSM administrator. The driver must support the container’s Linux amd64 userspace. |
| OpenBao Transit | HTTPS origin, issuing CA, Kubernetes auth role, projected JWT file and Transit key name in the [OpenBao provider configuration](PUBLISHER_ADMIN_GUIDE.md#3-connect-the-organisation-key-and-publisher-node). Arrange credential renewal with the custodian. |

Set provider identity variables on the signing host according to your provider documentation. The launcher forwards Google application credentials and AWS web identity file and role variables to the signer. The long-running Publisher Node uses its own identity, deployment files and persistent storage. On a shared cloud VM, give the VM identity and Node identity no permission to sign with the organisation key. Give that permission only to the signing workload. Use a dedicated signing host if your provider exposes a VM-wide signing identity to its containers. [Cloud workload identity requirements](CLOUD_SIGNER.md)

## Restore or update Console trust

If a private Console certificate fails validation, ask the installation operator for the trusted PEM CA file and its SHA-256 file fingerprint over your authenticated support channel. On the signing machine, compare the checksum before applying it. From the same kit, environment and workspace profile, run:

~~bash
read -r -p 'Full Linux path to your trusted Console CA file: ' OC_CONSOLE_CA
sha256sum -- "$OC_CONSOLE_CA"
OC_CONSOLE_CA="$OC_CONSOLE_CA" ./opencheque publisher setup
~~

The helper displays the configured Console address, the current trust source and the new file fingerprint when changing an existing workspace. Enter `TRUST CA` only if the new value matches what your operator supplied. Re-running setup with the same certificate retains the organisation key and existing approvals.

## Protect and recover the signing identity

The local signer uses a persistent SoftHSM2 token containing a non-exportable Ed25519 key. The container also generates an officer PIN and a signing PIN. A software token depends on the security of the host and its backups. A person with access to the token store and PINs can operate the key.

The default publisher state is `$HOME/.local/share/opencheque/sandbox/default/publisher`. The matching PIN directory is `$HOME/.config/opencheque/sandbox/default/publisher`. `XDG_DATA_HOME` and `XDG_CONFIG_HOME` can place them on separate protected storage. Use a dedicated account, keep the permissions owner-only, and back up the two locations separately with encryption. The `public` subdirectory contains the public website file and DNS instructions. Share those with the domain administrator. Keep the rest of the workspace private. Test recovery on an isolated host by restoring both locations, running setup and comparing the generated public fingerprint to your verified domain record. Missing key material requires restoration or an authorised key rotation.

For production, use the operator’s signed production package and independent production public key, set `OC_CHANNEL=production`, and use a distinct profile and custody decision. The launcher asks for `OC_RELEASE_DIR`, `OC_RELEASE_PUBLIC_KEY` and `OC_RELEASE_KEY_SHA256`. Local software custody in production requires explicit approval by your organisation. Your production approvals, service routes and readiness gates apply. [Release verification and production setup](RELEASE_AND_NODE_INSTALLATION.md#production-and-upgrades)
