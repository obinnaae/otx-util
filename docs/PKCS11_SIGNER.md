# Use a publisher-owned PKCS#11 HSM

For a first installation, [set up the OpenCheque CLI on Linux](LINUX_INSTALL.md). Check the [tools and inputs for your role](ONBOARDING_TOOLS.md) before running the commands below.

A publisher can use its existing HSM to sign the organisation key proof, offering manifests and node registrations. OpenCheque calls a local adapter that opens a read-only user session with the vendor's PKCS#11 module. The HSM performs pure Ed25519 signing with `CKM_EDDSA`. The adapter returns the public key and signatures to the CLI. The node's answer-signing, HPKE and TLS keys have separate roles.

## 1. Identify the signing workload and token

Use the custodian-controlled Linux workload where the OpenCheque `oc` CLI will run. Install the vendor's trusted PKCS#11 shared library and any client or network configuration it requires. The workload needs CPython 3.11 or newer, a private working directory, and a dedicated HSM user with permission to use the organisation key. The adapter supports PIN-file login. Confirm that the token supports pure Ed25519, exposes the required key attributes, and permits signing after a user-session login. Use distinct keys and PIN mounts for each organisation and environment.

Set `CUSTOMER_KIT` to your copy of otx-util. Ask your HSM administrator for the installed module path and the path where your signing account receives its PIN. The secret manager or host custodian supplies the PIN as a single UTF-8 line in an owner-only regular file, with mode `0400` or `0600`, readable by the signing process. A newline at the end is optional. In Kubernetes the vendor client and PIN mount must be accessible in the signing workload.

~~~bash
set -euo pipefail
umask 077
export CUSTOMER_KIT="${CUSTOMER_KIT:-$HOME/otx-util}"
read -r -p 'Absolute path to your installed PKCS#11 module: ' PKCS11_MODULE
read -r -p 'Absolute path to your protected user-PIN file: ' PKCS11_PIN_FILE
export PKCS11_MODULE PKCS11_PIN_FILE
test -r "$CUSTOMER_KIT/tools/pkcs11-signer.py" && test -r "$PKCS11_MODULE" && test -r "$PKCS11_PIN_FILE"
python3 -m venv "$PWD/signer-venv"
"$PWD/signer-venv/bin/python" -m pip install --require-hashes \
  -r "$CUSTOMER_KIT/tools/pkcs11-requirements.lock"
~~~

## 2. Provision or identify the organisation key

Have the HSM administrator inventory the slots and mechanisms using the vendor utility or these OpenSC commands. Record the **token serial**, **current slot ID**, and **key object ID in hexadecimal**. The adapter uses the serial and object ID on every invocation, so it also works when slot numbering changes.

~~~bash
pkcs11-tool --module "$PKCS11_MODULE" --list-slots
# Set PKCS11_SLOT to the slot ID of the confirmed token.
pkcs11-tool --module "$PKCS11_MODULE" --slot "$PKCS11_SLOT" --list-mechanisms
~~~

For an existing pair, use its current ID. For initial provisioning, generate one persistent public/private Ed25519 pair **inside** the HSM. Reserve a new ID, record it in the organisation's key inventory, and use it for that pair only. The following OpenSC example was exercised with SoftHSM2. Run it once, under the provisioning identity. OpenSC prompts for the PIN. Follow the vendor's signing-key template and ceremony for a physical HSM.

~~~bash
PKCS11_KEY_ID=$(openssl rand -hex 16)
pkcs11-tool --module "$PKCS11_MODULE" --slot "$PKCS11_SLOT" --login \
  --keypairgen --key-type EC:edwards25519 --usage-sign --sensitive \
  --id "$PKCS11_KEY_ID" --label opencheque-publisher-org
~~~

Both objects must have the same `CKA_ID`, be persistent and have type `CKK_EC_EDWARDS`. The public object must identify Ed25519. The private key must report `CKA_LOCAL`, `CKA_PRIVATE`, `CKA_SIGN`, `CKA_SENSITIVE`, `CKA_ALWAYS_SENSITIVE` and `CKA_NEVER_EXTRACTABLE` as true and `CKA_EXTRACTABLE` as false. Give the operational signing identity access to this pair. Provisioning privileges are only needed for the separate key-generation ceremony.

## 3. Configure and check the signer

In the private directory from step 1, set `PKCS11_TOKEN_SERIAL` to the exact printed token serial, preserving case and leading zeros. For a pre-existing pair, set `PKCS11_KEY_ID` to its recorded hexadecimal ID without a prefix or separators. Set `ORG_DOMAIN` to the verified workspace domain. Run in the same shell:

~~~bash
: "${PKCS11_TOKEN_SERIAL:?set the exact token serial}" "${PKCS11_KEY_ID:?set the hex object ID}"
: "${PKCS11_MODULE:?set the absolute module path}" "${PKCS11_PIN_FILE:?set the absolute PIN file path}"
: "${CUSTOMER_KIT:?set the approved checkout}" "${ORG_DOMAIN:?set the verified domain}"
umask 077
jq -n --arg module "$PKCS11_MODULE" --arg serial "$PKCS11_TOKEN_SERIAL" \
  --arg id "$PKCS11_KEY_ID" --arg pin "$PKCS11_PIN_FILE" \
  '{module:$module,token_serial:$serial,key_id:$id,pin_file:$pin}' > pkcs11-org.json
python3 "$CUSTOMER_KIT/tools/configure-signer.py" pkcs11 pkcs11-org.json org-signer.json \
  --python "$PWD/signer-venv/bin/python"
ORG_SIGNER="$PWD/org-signer.json"

# This initialisation checks possession and prints only the public response.
printf '%s\n' '{"v":1,"operation":"create"}' | \
  "$PWD/signer-venv/bin/python" "$CUSTOMER_KIT/tools/pkcs11-signer.py" "$PWD/pkcs11-org.json"
~~~

The protocol's `create` operation resolves the pre-provisioned pair and verifies a challenge signature against its public key. A repeated call uses the same key. Missing, duplicate, mismatched or exportable keys fail the check. If login fails, check the token serial, PIN mount and vendor lockout policy before another attempt. A direct adapter invocation reports the failure category on stderr without printing the PIN.

## 4. Publish and use the key

~~~bash
oc admin init-org-key "$ORG_SIGNER" "$ORG_DOMAIN" ./org-public
jq '.dns' ./org-public/publication.json
~~~

Use a fresh output directory. Serve `org-public/opencheque-keys.json` at `https://<verified-domain>/.well-known/opencheque-keys.json`, publish the TXT value, and compare the Console fingerprint to `publication.json`. Continue with the [publisher guide](PUBLISHER_ADMIN_GUIDE.md#3-connect-the-organisation-key-and-publisher-node) for enrolment, signed publication, a first answer and receipt verification. Pass this same `ORG_SIGNER` to the CLI for each publisher signing command. Keep the recorded ID stable across restarts. A new ID represents a different key and requires the organisation's key-change and publication process.

Qualify the vendor module, key policy, session permissions and signing flow on the intended hardware before production use.
