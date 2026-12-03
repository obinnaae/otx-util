# Install OpenCheque on Linux

## Guided container setup

For the shortest path, use a 64-bit Intel/AMD Linux account with a working container engine. On Ubuntu or Debian, an administrator can install the prerequisites with the commands below. Run the version and environment checks as your own unprivileged account.

~~~bash
sudo apt-get update
sudo apt-get install -y podman uidmap slirp4netns fuse-overlayfs bash curl ca-certificates coreutils tar gzip util-linux
uname -sm
podman info --format '{{.Host.Security.Rootless}}'
~~~

The first check should show Linux x86_64 and the second should print true. On other supported Linux installations, follow the engine’s installation instructions. An existing Docker Engine is also supported by the launcher. Use your organisation’s approved engine access policy. [Podman installation](https://podman.io/docs/installation) · [Docker Engine installation](https://docs.docker.com/engine/install/)

Sign in to your trusted Console, select your organisation and environment and open **Settings → Onboarding**. Download the workspace file and use **Copy Linux setup command**. That command verifies an exact kit archive before it runs. On first use, the launcher needs HTTPS access to the public kit, signature verifier, container registry and package sources. The guided setup supplies the OpenCheque CLI, language runtime and signer clients. [Publisher walkthrough](PUBLISHER_CONTAINER.md) · [Consumer walkthrough](CONSUMER_CONTAINER.md)

## Native CLI installation


Start here on the machine where you will sign an offering or verify a receipt. `oc` is the OpenCheque command-line program. It comes inside the signed OpenCheque release. A Git checkout alone gives you the guides, examples and installation tools.

The commands below target **64-bit Intel/AMD Linux** with Bash, on Debian 13 or Ubuntu 24.04 LTS. You need a normal Linux account with a home directory, outbound HTTPS to GitHub and your distribution's package servers, and permission to install system packages. If your account cannot use `sudo`, give **step 1** to the Linux administrator. Run the remaining steps as the account that will use OpenCheque. The public package is for the sandbox. A production operator must supply the approved production release and its independent verification key. [Production installation](RELEASE_AND_NODE_INSTALLATION.md#production-and-upgrades)

## 1. Prepare the machine

Open a terminal and run the following. `uname -m` must print `x86_64`. The distribution and version appear in `/etc/os-release`. If the architecture differs, request a matching release from the installation operator. For another Linux distribution, ask its administrator to supply the equivalent libraries and tools below and check binary compatibility before proceeding.

~~~bash
uname -m
cat /etc/os-release
~~~

Install the base tools with the system package manager. Bash runs the examples. Git downloads the customer kit. curl and the CA certificates provide HTTPS, jq reads JSON, and coreutils includes `sha256sum`, `install` and `mktemp`. Python runs the release verifier and SDK. unixODBC supplies the shared library loaded by the CLI, including for commands that do not connect to a database.

~~~bash
sudo apt-get update
sudo apt-get install -y bash ca-certificates coreutils curl git jq python3 python3-venv libodbc2
bash --version | head -1
git --version
curl --version | head -1
jq --version
python3 -c 'import sys; print(sys.version); sys.exit(sys.version_info < (3, 11))'
~~~

These are third-party tools. [Debian packages](https://packages.debian.org/) · [Ubuntu package management](https://documentation.ubuntu.com/server/how-to/software/package-management/) · [Bash](https://www.gnu.org/software/bash/) · [Coreutils](https://www.gnu.org/software/coreutils/) · [Git](https://git-scm.com/downloads/linux) · [curl and CA trust](https://curl.se/docs/sslcerts.html) · [jq](https://jqlang.org/download/) · [Python virtual environments](https://docs.python.org/3/library/venv.html) · [unixODBC](https://www.unixodbc.org/)

## 2. Get the public kit and signature verifier

Start Bash by entering `bash` in the terminal. Run the remaining numbered steps in that same shell. Each `$` name in a command refers to a value set earlier. This example keeps OpenCheque tools in a dedicated directory, so another program named `oc` elsewhere on the machine can coexist. Store credentials and case files outside the checkout.

~~~bash
export CUSTOMER_KIT="$HOME/otx-util"
export OC_TOOLS="$HOME/.local/share/opencheque/sandbox/bin"
umask 077
install -d -m 700 "$OC_TOOLS"
git clone --depth 1 https://github.com/obinnaae/otx-util.git "$CUSTOMER_KIT"
git -C "$CUSTOMER_KIT" rev-parse HEAD
~~~

If you already cloned the kit, set `CUSTOMER_KIT` to that directory instead of repeating `git clone`. Confirm that `git -C "$CUSTOMER_KIT" remote get-url origin` identifies the public `obinnaae/otx-util` repository.

Install Cosign, the third-party program that checks release signatures. The following pins the Linux amd64 binary and checks its SHA-256 against the published Cosign 3.1.6 checksum before installation. Download errors and a mismatched checksum stop the install. [Official installation](https://docs.sigstore.dev/cosign/system_config/installation/) · [Cosign 3.1.6 release and checksums](https://github.com/sigstore/cosign/releases/tag/v3.1.6)

~~~bash
(
  set -eu
  tmp=$(mktemp -d)
  trap 'rm -f "$tmp/cosign"; rmdir "$tmp"' EXIT
  cd "$tmp"
  curl --fail --show-error --location --proto '=https' --proto-redir '=https' \
    https://github.com/sigstore/cosign/releases/download/v3.1.6/cosign-linux-amd64 -o cosign
  printf '%s  cosign\n' 318a99ade4156a0c4113aa983b46c0a0830fa7896a096c63121ee47b610a94c6 | sha256sum --check -
  install -m 0755 cosign "$OC_TOOLS/cosign"
)
export PATH="$OC_TOOLS:$PATH"
"$OC_TOOLS/cosign" version
~~~

## 3. Verify and install the CLI

**Public OpenCheque sandbox · release-signing public-key fingerprint (SHA-256)**

~~~text
f2d846389a0dd419df7dcde69a32adc3485615e20417c49e872d2de33d9842d6
~~~

This value identifies the public sandbox CLI signing key distributed with this kit. To confirm it for your installation, sign in to the **Console URL supplied by your organisation**. Select the **Publisher** or **Consumer** workspace, open **Settings → Onboarding**, and find **Release-signing key** above the setup checklist. Check that the environment says **Sandbox**, then choose **Copy fingerprint**. If the browser cannot write to the clipboard, the Console selects the value so you can copy it manually. The Console is a web page and works before you install the CLI.

Compare the Console value to the published value above when installing the public sandbox release. If they differ, check the Console URL and release with the installation operator before proceeding. Independently operated installations and production releases can have their own signers. For production, use the fingerprint labelled **Production** in your production Console and the [production installation commands](RELEASE_AND_NODE_INSTALLATION.md#production-and-upgrades).

If the panel is absent, shows that the fingerprint is unconfigured, or you do not yet have workspace access, request the value through a known operator contact or authenticated onboarding ticket. The operator can run `sha256sum` on the approved release public-key file. Calculating a fingerprint solely from the checkout you are about to verify does not authenticate the key. The **Verified key fingerprint** in the organisation key task identifies the publisher's own offering signer.

Copy the block into Bash. At the prompt paste **only the confirmed 64-character release fingerprint**. The program checks that it matches the kit's release key, verifies the signed artifacts, then installs `oc`. A wrong fingerprint stops the block before installation. It refuses to overwrite an existing CLI.

~~~bash
(
  set -eu
  cd "$CUSTOMER_KIT"
  read -r -p 'Operator-provided sandbox release key SHA-256: ' fingerprint
  [[ "$fingerprint" =~ ^[0-9A-Fa-f]{64}$ ]] || { echo 'Expected 64 hexadecimal characters.' >&2; exit 1; }
  keydir=$(mktemp -d "$OC_TOOLS/../release-trust-XXXXXXXX")
  trap 'rm -f "$keydir/release.pub"; rmdir "$keydir"' EXIT
  install -m 0600 trust/sandbox-release.pub "$keydir/release.pub"
  printf '%s  %s\n' "${fingerprint,,}" "$keydir/release.pub" | sha256sum --check -
  python3 tools/verify-release.py releases/sandbox-linux-amd64 \
    --key "$keydir/release.pub" --channel sandbox --install-oc "$OC_TOOLS/oc"
  install -m 0600 "$keydir/release.pub" "$OC_TOOLS/../release.pub"
)
~~~

Continue after the verifier prints JSON containing `release_manifest_digest` and `image_manifest_digest`. Save those public identifiers in your installation record. The sandbox package uses offline signature verification. Cosign prints a transparency-log warning in that mode. Production admission has its own verification policy.

~~~bash
command -v oc
oc help
oc claim templates
~~~

The first command should print your `$OC_TOOLS/oc` path. The second lists OpenCheque commands, and the third lists supported claim templates without signing in. If Bash finds a different `oc`, run `export PATH="$OC_TOOLS:$PATH"; hash -r` and check again. Use the following to **reopen a terminal** for the same installation. Adjust the first path if you chose a different checkout.

~~~bash
export CUSTOMER_KIT="$HOME/otx-util"
export OC_TOOLS="$HOME/.local/share/opencheque/sandbox/bin"
export PATH="$OC_TOOLS:$PATH"
umask 077
~~~

## 4. Install what your role uses

**Publisher authoring rules.** Z3 checks the offering rules when you run `oc claim analyze`. Install the exact analyzer distributed in the same signed image after completing step 3. For a fresh shell, set `OPENCHEQUE_ANALYZER` again before analysis. No container engine is required for this step. [Z3 project](https://github.com/Z3Prover/z3)

~~~bash
python3 "$CUSTOMER_KIT/tools/verify-release.py" "$CUSTOMER_KIT/releases/sandbox-linux-amd64" \
  --key "$OC_TOOLS/../release.pub" --channel sandbox --install-z3 "$OC_TOOLS/z3"
export OPENCHEQUE_ANALYZER="$OC_TOOLS/z3"
"$OPENCHEQUE_ANALYZER" --version
oc claim analyze "$CUSTOMER_KIT/examples/publisher/occupancy/draft.json" | jq -e '.valid and .complete'
~~~

**Consumer using the Python example.** The kit includes the Python SDK and a command-line example called `first_answer.py`. Install the SDK into an isolated environment in your home directory, then run the example's help. It lists commands to open a case, fetch evidence and check a receipt. To run the [offline receipt exercise](../examples/consumer/offline-receipt/README.md), first activate the environment with `source "$HOME/oc-admin-venv/bin/activate"` so `python` uses the installed SDK. In a new shell, repeat the PATH settings in step 3 and activate the environment again.

~~~bash
python3 -m venv "$HOME/oc-admin-venv"
"$HOME/oc-admin-venv/bin/python" -m pip install "$CUSTOMER_KIT/sdk/python"
"$HOME/oc-admin-venv/bin/python" -c 'from opencheque import GatewayClient, verify_receipt'
"$HOME/oc-admin-venv/bin/python" "$CUSTOMER_KIT/examples/admin/first_answer.py" --help
~~~

**Administrator checking DNS or publisher using a local signing token.** `dig` reads DNS TXT records. OpenSC's `pkcs11-tool` talks to the token, `softhsm2-util` manages the software token, and OpenSSL generates the public key identifier used in the example. Install the utilities for your route. The signer and its Python dependencies are set up in the publisher guide after you choose custody. [BIND dig](https://bind9.readthedocs.io/en/stable/manpages.html#dig-dns-lookup-utility) · [OpenSC](https://github.com/OpenSC/OpenSC/wiki) · [SoftHSM2](https://github.com/softhsm/SoftHSMv2) · [OpenSSL](https://openssl-library.org/)

~~~bash
sudo apt-get install -y dnsutils
dig -v
# For the SoftHSM2 signing route:
sudo apt-get install -y softhsm2 opensc openssl
softhsm2-util --version
command -v pkcs11-tool
openssl version
~~~

**Deploying a Node or Gateway, using other SDKs, or choosing a different signer?** Use the [role-specific tools and installation inputs](ONBOARDING_TOOLS.md). Browser-only tasks use the installation operator’s Console URL. Once your CLI checks pass, continue with the [publisher guide](PUBLISHER_ADMIN_GUIDE.md) or [consumer guide](CONSUMER_ADMIN_GUIDE.md).
