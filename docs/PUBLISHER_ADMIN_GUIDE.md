# Publisher administrator guide

Use **Help** in the upper-right corner of the Console to browse topics, or open the **Help** link beside a form for its fields and actions. [Workspace help](WORKSPACE_HELP.md)


**First time here?** Use the [guided publisher setup](PUBLISHER_CONTAINER.md) to practise, connect your organisation signer and sign an approved offering from the Console. The container includes the CLI and signing tools. The steps below also cover workspace approval, deployment and the native CLI route for administrators managing their own tools.

Use this guide to take a Publisher workspace from first sign-in to a signed answer that an eligible Consumer can actually buy. The worked example is an occupancy check. The publisher keeps the contact index and usage records, evaluates a rule locally, and returns a bounded answer such as `ACTIVE_RESIDENTIAL` with `HIGH` confidence.

## Start here on Linux

To find the installer fingerprint, sign in to the Console URL your organisation uses and select your **Publisher** workspace. Go to **Settings → Onboarding → Release-signing key**. Confirm the environment is **Sandbox** and select **Copy fingerprint**. You can do this in a browser before installing any tools. The [Linux install guide lists the public sandbox fingerprint](LINUX_INSTALL.md#3-verify-and-install-the-cli) and explains what to do if the panel is unavailable. For a production installation, use the fingerprint displayed in your production Console.

1. On the Linux account you will use for signing, [install and verify the OpenCheque CLI](LINUX_INSTALL.md). The instructions include Git, Python, Cosign, jq and the shared libraries. Check that `oc claim templates` lists templates, then install the publisher's Z3 analyzer and DNS utilities in step 4 of that guide.
2. Start in the sandbox. Ask the installation operator for the Console URL, pilot country, service origins and trusted certificate authority (CA). Use your own work identity. Before creating any key, choose your [signer and deployment tools](ONBOARDING_TOOLS.md) with the key custodian. The [onboarding handoff](BEFORE_YOU_BEGIN.md#collect-the-handoff-for-your-installation) names who supplies each input.
3. For a rehearsal before sign-in, follow [test and sign a sample offering](../examples/publisher/occupancy/README.md). For your organisation's onboarding, continue below.

## 1. Establish your workspace and designate owners

1. Open the Console, register or sign in with your work email, finish email verification and enrol MFA. If invited, open the current invitation and accept with the exact invited address. A founder registers one organisation. In **Settings → Organisation accounts**, activate or select **Publisher** for that organisation. A consumer counterparty should use its own organisation.
2. Record the environment, country, organisation ID and registered domain in your deployment record. The signed registrations, node configuration and Studio offering must use that same publisher ID. Use **Settings → Users** to invite the platform engineer for the node and DNS, data engineer for source mapping, product owner for price and terms, DPO for notices, and finance owner for payout. Invites use the exact registered email domain. A signed-in administrator can review each person's effective roles there.
3. Open **Settings → Onboarding → Verify your domain**. Request the challenge and copy the displayed record **name, type, value and expiry** into your authoritative DNS zone. If your DNS editor appends the zone, enter only the relative name. After [installing dig](LINUX_INSTALL.md#4-install-what-your-role-uses), run `read -r -p "Full DNS record name displayed by the Console: " CHALLENGE_FQDN` in Bash. Check the published TXT value with `dig +short TXT "$CHALLENGE_FQDN"`, then use the Console verification action. Proceed when the domain shows verified. Reloading the page retains a valid challenge. Request a replacement if it expires.

## 2. Verify the business, agreements and payout destination

1. From **Settings → Onboarding**, open **Verify the business**. Enter the registered legal name, registration number, country, exact registered domain, business privacy email, and applicable regulator, reference and class. In a sandbox, obtain the synthetic business identity and test documents for your account from your installation operator. When **Attach sample PDF** is offered, select the document type, attach the supplied sample and wait for it to appear as ready before submitting. A filename on your computer does not establish a scanned document reference.
2. Submit, return to the task, and inspect the outcome. **Business checks complete · Agreements required** lets you continue. For additional checks, wait for the authorised reviewer. For a rejection, correct the indicated fields or replace the rejected document and resubmit against the current revision.
3. Under **Accept the agreements**, have an authorised signatory open the displayed Rulebook, DPA and applicable notices, confirm their authority and sign the current versions. Retain the acceptance receipt. In **Earnings**, have Finance start payout setup, complete the provider-hosted flow, then check account verification. Confirm the masked destination and status. Production payouts use real provider evidence. The sandbox uses synthetic payout details.

## 3. Connect the organisation key and publisher node

Set `CUSTOMER_KIT` to your copy of the customer kit and `ORG_DOMAIN` to the exact DNS-verified domain. Run publisher commands in a private directory on the custodian-controlled Linux host with the verified `oc` CLI. Use a fresh output path for each signed artifact. Choose a signer for **this organisation and environment**. Its configuration names the signing adapter and arguments. [Signer configuration](../deploy/signer.example.json)

**Plain Linux with SoftHSM2.** The [plain Linux walkthrough](#plain-linux-signer-walkthrough) covers a new publisher’s token, verified domain, signed offering and production custody decision. After verifying the key, return here at step 2 for the node setup.

**PKCS#11 HSM.** Follow [Use a publisher-owned PKCS#11 HSM](PKCS11_SIGNER.md) to select or provision the non-exportable Ed25519 pair, install the adapter, and set `ORG_SIGNER`. After creating the public files, resume at step 1 below to publish and verify the fingerprint. Keep using that signer configuration for node enrolment and offering publication.

**OpenBao Transit.** Use [bao-signer.py](../tools/bao-signer.py). Its configuration takes the HTTPS OpenBao URL, CA file, Kubernetes auth role, projected workload JWT file and Transit key name. Obtain the URL, role, trust bundle and JWT mount from the custodian operator. Run the following on the authorised signing workload. It creates configuration references in a private directory. The adapter creates the non-exportable Ed25519 key in Transit when authorised. Keep this key dedicated to the publisher organisation.

The [signer JSON example](../deploy/signer.example.json) shows the provider command format using paths relative to the kit root. The command below records absolute paths from your installation, so `oc` can invoke the signer from any working directory.

~~~bash
umask 077
SIGN_WORK=$(mktemp -d "$HOME/opencheque-signing-XXXXXXXX")
cd "$SIGN_WORK"
read -r -p 'Verified workspace domain, without https://: ' ORG_DOMAIN
read -r -p 'OpenBao HTTPS URL: ' BAO_ADDRESS
read -r -p 'Absolute path to the trusted OpenBao CA file: ' BAO_CA_FILE
read -r -p 'OpenBao Kubernetes auth role: ' BAO_ROLE
read -r -p 'Absolute path to the mounted workload JWT file: ' WORKLOAD_JWT_FILE
read -r -p 'Dedicated Transit key name assigned by your custodian: ' ORG_TRANSIT_KEY
jq -n --arg url "$BAO_ADDRESS" --arg ca "$BAO_CA_FILE" --arg role "$BAO_ROLE" \
  --arg jwt "$WORKLOAD_JWT_FILE" --arg key "$ORG_TRANSIT_KEY" \
  '{url:$url,ca_file:$ca,role:$role,jwt_file:$jwt,key:$key}' > bao-org.json
python3 "$CUSTOMER_KIT/tools/configure-signer.py" bao bao-org.json org-signer.json
ORG_SIGNER="$PWD/org-signer.json"
~~~

~~~bash
umask 077
oc admin init-org-key "$ORG_SIGNER" "$ORG_DOMAIN" ./org-public
jq '.dns' ./org-public/publication.json
~~~

1. Serve `org-public/opencheque-keys.json` directly at `https://<registered-domain>/.well-known/opencheque-keys.json`. Publish the separate TXT record `_opencheque-key.<registered-domain>` with the exact value in `publication.json`. This is the Ed25519 JWK thumbprint. In **Settings → Onboarding → Verify the organisation signing key**, run verification and compare **Verified key fingerprint** with `jq -r '.dns.value' ./org-public/publication.json`. Keep the private key in the signer.
   From a client using the same DNS and CA trust as the verifier, compare the served public key with the generated one. For the first key, the TXT answer should display the same fingerprint as `publication.json`. For a private sandbox CA, set `CURL_CA_BUNDLE` to the installation CA file. The Console verifies both records.

~~~bash
curl --fail --silent --show-error --proto '=https' --max-time 10 \
  "https://$ORG_DOMAIN/.well-known/opencheque-keys.json" -o served-keys.json
jq -e --slurpfile local org-public/opencheque-keys.json \
  'any(.keys[]; . == $local[0].keys[0])' served-keys.json
dig +short TXT "_opencheque-key.$ORG_DOMAIN"
jq -r '.dns.value' org-public/publication.json
~~~

2. Under **Connections → Plan your connection**, choose your contact system, the system that holds your claim data, and where you will host the node. Save the plan to see the recommended connector for each system. When you configure a standard consent-based offering, the beneficiary confirms their contact and your node looks for one active holder. Your contact view may return null for historical dates. PostgreSQL has a bundled ODBC driver. Oracle and SQL Server use publisher-supplied vendor drivers. Db2, MySQL/MariaDB, Snowflake and other ODBC systems use HTTPS today while native driver and privilege validation is outstanding. SQLite is for local lab data. [Driver and readiness matrix](DATABASE_CONNECTIONS.md)
3. For the **mapped HTTPS example**, set `MAPPING_CANARIES` to your private mapping fixture JSON file. Scaffold the files below. Edit the generated binding for your own TLS origin, mounted trust and authentication files, contact lookup and claim lookup. Map the holder role, verification dates, stable local record ID and integer claim columns. Create a private synthetic dataset and matching canaries, including unknown, ambiguous, unverified and recent contacts. Run the tests from the node's network and runtime. For **native ODBC**, use the alternative scaffold shown below, have the DBA implement the generated views over local data and provision a dedicated SELECT-only principal. Run the privilege test before the mapping canaries. [HTTPS mappings](HTTP_RECORD_SOURCE.md) · [Private fixture formats](CANARY_REPORTS.md) · [ODBC installation and grants](DATABASE_CONNECTIONS.md)

For the shipped occupancy snapshot you can use the [worked mapping checks](../examples/publisher/occupancy/mapping-canaries.json). For your own source, have the data owner supply the matching file. Define that path in the shell before choosing either source route:

~~~bash
read -r -p 'Absolute path to your synthetic mapping-checks JSON file: ' MAPPING_CANARIES
test -r "$MAPPING_CANARIES"
~~~

~~~bash
oc connect init --http --claims UtilityOccupancyV1 --out ./http-source
# After editing the binding and preparing synthetic records in the test source:
oc connect validate ./http-source/SourceBinding.json
oc connect test --canaries ./http-source/SourceBinding.json "$MAPPING_CANARIES"
~~~

~~~bash
# Alternative PostgreSQL path
oc connect init --dialect postgres --claims UtilityOccupancyV1 --out ./pg-source
# Complete views.sql, grants.sql, SourceBinding.json and the credential/CA mounts first.
oc connect validate ./pg-source/SourceBinding.json
oc connect test --privileges ./pg-source/SourceBinding.json
oc connect test --canaries ./pg-source/SourceBinding.json "$MAPPING_CANARIES"
~~~

4. Have the platform engineer verify the signed release and SBOM against the independent release key. Start with the [publisher Helm values](../deploy/publisher-node.example.yaml). Set the verified image manifest digest, persistent node state, service DNS/TLS, environment and publisher ID. Mount node signing and HPKE keys, source binding and canaries, approved catalogue, service trust, and delivery configuration using the publisher's secret provider and ESO. Keep the **release manifest file digest** for the signed registration and receipt allowlist. The OCI image digest identifies the container separately. Ask the platform and consumer operators to configure the publisher ID and independently verified domain in both Consent Service and Gateway trust. [Installation](RELEASE_AND_NODE_INSTALLATION.md) · [Publisher trust](PUBLISHER_TRUST.md)

For a first node, create a publisher catalogue on the custodian host. Set the four variables below from the workspace and operator installation record. Use the stable node ID assigned to this publisher by its custodian. The example is a non-telco publisher in the Nigeria sandbox (use `COUNTRY=NG`). Set the node configuration's `catalog` path to this file. No consumer records or dummy offering are needed.

~~~bash
read -r -p 'Publisher organisation ID from the Console: ' PUBLISHER_ID
read -r -p 'Publisher display name: ' PUBLISHER_NAME
read -r -p 'Node ID assigned by the custodian: ' NODE_ID
read -r -p 'Two-letter country code from the installation record: ' COUNTRY
jq -n --arg org "$PUBLISHER_ID" --arg name "$PUBLISHER_NAME" --arg node "$NODE_ID" --arg country "$COUNTRY" \
  '{version:1,environment:"sandbox",country:$country,region:null,consumers:[],
    publishers:[{id:$org,name:$name,node_id:$node,telco:false}],offerings:[]}' > initial-catalog.json
~~~

5. Use `NODE_CONFIG` for the path to the publisher ServiceConfig JSON. Use `DELIVERY_BINDING` for the provider binding JSON, `DELIVERY_KEY_FILE` for its mounted signing key and `CONSENT_ORIGIN` for the trusted HTTPS Consent Service origin. Configure the publisher-owned SMS HTTP or SMPP route, sender, test destination, cap, provider credentials and separate delivery key. Generate its public binding. Sign the initial node configuration on the custodian host. Put the compact JWS in the node's `registration` field. Request a fresh one-time token in **Settings → Onboarding → Enrol a publisher node**, project it at `enrolment_token_file` and deploy the configured release. The enrolling client's certificate DNS names must belong to the verified publisher domain. Keep the node's service TLS name and the platform's trusted route consistent. Look for a fresh healthy node heartbeat. Run code-back with a synthetic test phone controlled by your team, enter the received code in the CLI and check the receipt. Preserve the node state volume on restart. A changed signed registration requires a fresh enrolment token. Refresh the signed registration before expiry. [Route fields, bind and status](PUBLISHER_DELIVERY.md)

Run on the signing workload where the custodian has mounted those files. Enter paths to the files when prompted. The protected ServiceConfig comes from service enrolment and your own workload configuration. See [required Node files](RELEASE_AND_NODE_INSTALLATION.md#configure-the-files-each-role-reads) and the [example delivery bindings](../deploy/examples/delivery).

~~~bash
read -r -p 'Absolute path to the Publisher Node ServiceConfig: ' NODE_CONFIG
read -r -p 'Absolute path to the delivery provider binding JSON: ' DELIVERY_BINDING
read -r -p 'Absolute path to its mounted delivery signing key: ' DELIVERY_KEY_FILE
read -r -p 'Consent Service HTTPS origin from the operator: ' CONSENT_ORIGIN
oc connect delivery bind --http "$DELIVERY_BINDING" "$DELIVERY_KEY_FILE" ./delivery-public.json
oc admin node-config "$ORG_SIGNER" "$NODE_CONFIG" ./initial-registration.jws
# After enrolment and node startup:
oc connect delivery test "$NODE_CONFIG" "$CONSENT_ORIGIN" ./sandbox-delivery.jws
~~~

For Kubernetes, the operator supplies the approved context and a dedicated namespace with a working ESO SecretStore. Prepare a protected values file from the publisher example. Populate the provider references, signed configuration and digests before requesting the token. After projecting the token and registration, use these commands for the deployment part of step 5. Update the values and configuration revision when installing the first offering. Run the delivery test above once the node is ready.

Use the [cluster tool installation and chart preview](ONBOARDING_TOOLS.md#deploy-a-publisher-node-or-subscriber-gateway) to prepare the reviewed values file and identify the correct cluster context.

~~~bash
read -r -p 'Approved Kubernetes context: ' KUBE_CONTEXT
read -r -p 'Assigned publisher namespace: ' PUBLISHER_NAMESPACE
read -r -p 'Reviewed Publisher Node values file (absolute path): ' PUBLISHER_VALUES
helm --kube-context "$KUBE_CONTEXT" template publisher-node "$CUSTOMER_KIT/charts/opencheque" \
  --namespace "$PUBLISHER_NAMESPACE" -f "$PUBLISHER_VALUES" > /dev/null
helm --kube-context "$KUBE_CONTEXT" upgrade --install publisher-node "$CUSTOMER_KIT/charts/opencheque" \
  --namespace "$PUBLISHER_NAMESPACE" -f "$PUBLISHER_VALUES" --wait --timeout 5m
kubectl --context "$KUBE_CONTEXT" -n "$PUBLISHER_NAMESPACE" rollout status deployment/publisher-node --timeout=5m
~~~

## 4. Author, publish and prove one answer

1. In **Offerings → Claim Studio**, start from `UtilityOccupancyV1`, give your offering a unique ID, and map the claim fields to the binding. For the example, the positive rule requires a record, `service_status_code == 1` and `active_occupancy_days_90d >= 60`. Emit the declared occupancy/confidence tuple. Keep the ordinary negative for all other eligible evaluations. Simulate a positive, a below-threshold record and missing/ambiguous data. Lint, analyse, simulate and save the revision. [Studio](CLAIM_STUDIO.md)
2. Configure a USD 0.25 **per-answer** sandbox price (25 minor units in the API), purpose `KYC_ADDRESS_VERIFICATION`, permitted consumer class and jurisdiction, private delivery and STANDARD assurance. Choose a class the actual sandbox consumer has and a jurisdiction enabled on your installation. Set consent level, permitted media, email fallback when phone is offered, and complete notices for the supported locales. Preview what the beneficiary will read. Obtain the required DPO/policy approvals. A save conflict means someone changed the revision. Reload and review it. [Offering terms](OFFERING_AUTHORING.md) · [Consent policy](CONSENT_POLICY_AUTHORING.md)
3. Request sandbox assessment. When the **current revision** is approved, export the approved offering JSON from Studio. Use the organisation signer to sign the approved export and upload the resulting JWS in Studio. Keep the offering ID, revision and published digest. For a new node, start with its registered publisher identity and a catalogue containing only claims this source can serve. A demo catalogue can include unrelated claims. The heartbeat probes every installed claim and can report an unavailable source even after the new offering passes its canaries. On an existing node, retain and validate every offering the publisher already serves. Import the signed offering and point the node configuration at the resulting catalogue. Add its private synthetic offering canaries under the same ID. Re-sign and set the new compact JWS in the node configuration. Request a fresh one-time token, project it and roll out the updated configuration with the same persistent state. [Publication](SANDBOX_PUBLICATION.md)

~~~bash
oc admin sign "$ORG_SIGNER" oc-offering+jwt ./offering.json ./manifest.jws
oc claim import "$NODE_CONFIG" ./manifest.jws ./catalog-with-offering.json
# Set catalog, source_binding, source_canaries and offering_canaries in NODE_CONFIG.
oc admin node-config "$ORG_SIGNER" "$NODE_CONFIG" ./offering-registration.jws
~~~

4. Refresh publication status until **CANARY_PASSED** (G3). If it stays pending, inspect the failure code, exact offering/binding digests, live registration, delivery test and scenario coverage. Then have the consumer admin discover the ID in their Gateway, complete consent and return the receipt ID for one answered case. Match usage and the publisher royalty to the same transaction. A healthy heartbeat alone cannot demonstrate this handoff. [Automatic canary gate](AUTOMATIC_CANARY_GATE.md) · [Consumer walkthrough](CONSUMER_ADMIN_GUIDE.md)

## 5. Repeat in production

Install the independently verified production executable on the authorised machine using the [production release commands](RELEASE_AND_NODE_INSTALLATION.md#production-and-upgrades). Run `command -v oc` there before signing.

1. Export the Publisher setup file under sandbox **Settings → Onboarding**. In the separate production installation, register or select the matching country, domain and Publisher account. Import the file, preview and confirm. It can fill untouched business and connection fields. Recheck verified-date availability against the live source. Use the production IdP, KMS, ESO references, service origins, approved image and independent trust roots. Record the production organisation ID, node ID and configured region. When repeating the empty-catalogue step, set `environment` to `production`, use the production identities and set `region` to the target installation’s configured value. Apply the same environment and identity to the ServiceConfig, source and delivery bindings before signing.
2. Repeat domain and organisation-key proof, genuine KYB/document scans, current agreements and payout verification with the authorised parties. The operator must have activated the country with current trusted provider evidence. Use a read-only production source account and approved synthetic canary rows. Complete production enrolment, route code-back and notice approvals for every required locale. Confirm the actual sender domain and required delivery authentication policy with the operator.
3. Publish the production offering and inspect each G4 check: production environment, verified domain, approved non-synthetic KYB, current agreements, DPO approval by locale, active country, current G1–G3, tested production route and current policy. Wait for **ACTIVE**. On failure, address the named check and refresh. A changed digest, expired registration or withdrawn approval can remove eligibility. [Production gates](GO_LIVE_AND_RECEIPTS.md)
4. For the first authorised live answer, the paired Consumer needs a funded production wallet, eligible client and freely consenting beneficiary. Reconcile the receipt, USD charge and publisher royalty. Finance closes the statement and records/reconciles the actual payout and remittance reference when due. Keep customer data and private receipts within the authorised systems. [Settlement and disputes](CUSTOMER_OPERATIONS.md)



## Plain Linux signer walkthrough

Use this path for a publisher with a regular Linux server and no OpenBao or hardware HSM. It uses SoftHSM2, a file-backed software token. Start with the publisher's own workspace from section 1. Record its organisation ID, environment and exact verified domain. The same organisation must own the public key, the offering in Studio and the signing token. Use a separate token, PIN and signing directory for each organisation and environment.

### Decide whether software custody is acceptable

The private key is generated inside the software token. The adapter checks the key's non-extractable attributes and proves possession before the first public export. The host is the security boundary. A root user, compromised signing account or host administrator with access to the token files and PIN can copy the store or authorise signatures. Publishing the key proves control of a domain and possession of the key. It does not attest hardware custody.

For production, the publisher's security owner must decide whether this meets its KMS, recovery and audit requirements. Use a dedicated signing account on a hardened host, restrict who can request a signature, and retain the approver, offering revision, digest and signing time. Keep the token on encrypted persistent storage. Protect its backup and PIN separately and test a restore by reproducing the published fingerprint. If policy requires hardware-enforced custody or protection from host administrators, choose an approved remote KMS or hardware HSM. Record the custody decision before production admission and complete the normal publisher go-live gates. After suspected compromise, involve the platform operator to revoke the key and follow the publisher's replacement and publication process.

### 1. Create the token and key once

Use the [Linux package commands](LINUX_INSTALL.md#4-install-what-your-role-uses) for SoftHSM2, OpenSC, OpenSSL and DNS utilities. The base installation includes jq, curl and Python with venv. On Debian or Ubuntu the relevant packages include `softhsm2 opensc openssl jq curl dnsutils python3-venv`. Install the **OpenCheque** `oc` on the signing account's PATH from your [verified release](RELEASE_AND_NODE_INSTALLATION.md) and use a reviewed checkout containing `tools/pkcs11-signer.py` and its dependency lock. Run the following in **one new Bash shell** as the dedicated signing account. The shell exits on an error. A pre-existing signer directory also stops first-time setup. Use the reopening instructions in step 4 for an existing key.

~~~bash
set -euo pipefail
umask 077
read -r -p 'Verified workspace domain: ' ORG_DOMAIN
read -r -p 'Workspace environment (sandbox or production): ' OC_ENVIRONMENT
read -r -p 'Directory containing your copy of otx-util: ' CUSTOMER_KIT
# A custodian can supply the directory. For a local sandbox, create one under
# the login account's private runtime directory if available.
if [[ -n "${XDG_RUNTIME_DIR:-}" && -d "$XDG_RUNTIME_DIR" && -O "$XDG_RUNTIME_DIR" ]]; then
  install -d -m 700 "$XDG_RUNTIME_DIR/opencheque-pins"
  printf 'Available private PIN directory: %s/opencheque-pins\n' "$XDG_RUNTIME_DIR"
fi
read -r -p 'Absolute private directory for the operational PIN, outside the token backup: ' PIN_BASE
[[ "$ORG_DOMAIN" =~ ^[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$ ]]
[[ "$OC_ENVIRONMENT" == sandbox || "$OC_ENVIRONMENT" == production ]]
[[ "$CUSTOMER_KIT" == /* && -r "$CUSTOMER_KIT/tools/pkcs11-signer.py" ]]
[[ "$PIN_BASE" == /* && -d "$PIN_BASE" && -O "$PIN_BASE" ]]
pin_dir_mode=$(stat -Lc %a -- "$PIN_BASE")
(( (8#$pin_dir_mode & 077) == 0 ))
SIGNER_DIR="$HOME/.local/share/opencheque-signers/$OC_ENVIRONMENT/$ORG_DOMAIN"
install -d -m 700 "$(dirname "$SIGNER_DIR")"
mkdir -m 700 "$SIGNER_DIR"
cd "$SIGNER_DIR"
mkdir -m 700 tokens
export SOFTHSM2_CONF="$SIGNER_DIR/softhsm2.conf"
printf 'directories.tokendir = %s\nobjectstore.backend = file\n' "$SIGNER_DIR/tokens" > "$SOFTHSM2_CONF"
python3 -m venv signer-venv
signer-venv/bin/python -m pip install --require-hashes -r "$CUSTOMER_KIT/tools/pkcs11-requirements.lock"
~~~

Use an existing owner-only directory for `PIN_BASE`, such as one provisioned for this account by the host credential manager. Keep the same PIN-file path on restart. If the directory is in memory, arrange for the credential manager or an authorised operator to supply the PIN there again after boot.

The following commands prompt for a **security-officer PIN**, used for token administration, and a **user PIN**, used for signing. Escrow the officer PIN with the custodian. Enter the user PIN at the OpenSC login prompt. Set `PKCS11_MODULE` to the installed module's absolute path if your distribution uses a different location. Initialisation and key generation are one-time operations.

~~~bash
PKCS11_MODULE=/usr/lib/softhsm/libsofthsm2.so
test -r "$PKCS11_MODULE"
softhsm2-util --init-token --free --label publisher-org
softhsm2-util --show-slots
PKCS11_KEY_ID=$(openssl rand -hex 16)
pkcs11-tool --module "$PKCS11_MODULE" --token-label publisher-org --login \
  --keypairgen --key-type EC:edwards25519 --usage-sign --sensitive \
  --id "$PKCS11_KEY_ID" --label organisation-signing
PKCS11_TOKEN_SERIAL=$(signer-venv/bin/python -c \
  'import pkcs11,sys; print(pkcs11.lib(sys.argv[1]).get_token(token_label="publisher-org").serial.decode("ascii"))' \
  "$PKCS11_MODULE")
~~~

### 2. Connect the signer and export the public key

In the same shell, enter the user PIN once more at the hidden prompt to supply the operational login. The example writes an owner-only file and refuses to overwrite an existing credential. A credential manager may provision the same file directly. When the manager has already supplied the PIN at that exact path with mode `0400` or `0600`, skip the parenthesised PIN-entry block. The signer configuration records its path. It also binds the adapter to this specific token store so later CLI commands work in a new shell.

~~~bash
PKCS11_PIN_FILE="$PIN_BASE/$OC_ENVIRONMENT-$ORG_DOMAIN.pin"
( set +x
  set -o noclobber
  read -r -s -p 'User PIN for signing: ' pin
  printf '\n' >&2
  test -n "$pin"
  printf '%s\n' "$pin" > "$PKCS11_PIN_FILE"
)
jq -n --arg m "$PKCS11_MODULE" --arg s "$PKCS11_TOKEN_SERIAL" \
  --arg id "$PKCS11_KEY_ID" --arg p "$PKCS11_PIN_FILE" \
  '{module:$m,token_serial:$s,key_id:$id,pin_file:$p}' > pkcs11-org.json
python3 "$CUSTOMER_KIT/tools/configure-signer.py" pkcs11 pkcs11-org.json org-signer.json \
  --python "$SIGNER_DIR/signer-venv/bin/python" --softhsm-config "$SOFTHSM2_CONF"
ORG_SIGNER="$SIGNER_DIR/org-signer.json"
oc admin init-org-key "$ORG_SIGNER" "$ORG_DOMAIN" ./org-public
jq '{https,dns}' ./org-public/publication.json
~~~

If first-time setup stops midway, keep the existing directory. Use `softhsm2-util --show-slots` and `pkcs11-tool --module "$PKCS11_MODULE" --token-label publisher-org --list-objects --type pubkey` with this directory’s `SOFTHSM2_CONF` to locate an existing public key and its ID. Resume at the first incomplete step using that key.

Record the token serial, key ID, domain, environment and fingerprint in the publisher's key inventory. The outputs are a public JWK set (`opencheque-keys.json`) and the exact DNS publication instructions (`publication.json`).

### 3. Publish and verify the key

Use the publisher's normal web deployment to serve **only `org-public/opencheque-keys.json`** at the `https` URL printed above. Return HTTP 200 and the JSON body directly, without a redirect or login, using a certificate trusted by the installation. For a static web server, transfer the public JWK set to the web administrator. On that server, with `WEB_ROOT` set to the verified domain's document root and `PUBLIC_JWK` to the transferred file, a first publication can use:

~~~bash
( set -eu
  : "${WEB_ROOT:?set the document root}" "${PUBLIC_JWK:?set the public JWK file}"
  install -d -m 0755 "$WEB_ROOT/.well-known"
  dest="$WEB_ROOT/.well-known/opencheque-keys.json"
  stage=$(mktemp "$WEB_ROOT/.well-known/.opencheque-XXXXXX")
  trap 'rm -f -- "$stage"' EXIT
  install -m 0644 "$PUBLIC_JWK" "$stage"
  ln -T -- "$stage" "$dest"
)
~~~

For a domain already serving keys, use its existing rotation process to preserve active keys. At the authoritative DNS provider create the **TXT** record using `.dns.name` and `.dns.value` from `publication.json`. If the editor appends the zone, enter the relative record name. This key-fingerprint record is separate from the earlier workspace ownership challenge.

Back in the signing directory, check that HTTPS serves the generated key and that DNS contains the exact fingerprint. For a private sandbox CA, set `CURL_CA_BUNDLE` to the installation's trusted CA. After DNS propagation, open **Settings → Onboarding → Verify the organisation signing key**. Compare the Console's verified fingerprint with the value printed here.

~~~bash
curl --fail --silent --show-error --proto '=https' --max-time 10 \
  "https://$ORG_DOMAIN/.well-known/opencheque-keys.json" -o served-keys.json
jq -e --slurpfile generated org-public/opencheque-keys.json \
  'any(.keys[]; . == $generated[0].keys[0])' served-keys.json
fingerprint=$(jq -er '.dns.value' org-public/publication.json)
dig +short TXT "$(jq -er '.dns.name' org-public/publication.json)" | grep -Fx "\"$fingerprint\""
~~~

### 4. Sign an approved offering

Complete the node setup in section 3 and the authoring and approval steps in section 4 of this guide. In the publisher's own **Offerings → Claim Studio**, export the **current approved offering**, then copy that JSON to the signing host. Confirm the organisation, environment, offering ID and approval revision against Studio.

In a new Bash shell use the same `ORG_DOMAIN` and `OC_ENVIRONMENT` as step 1. Set `PUBLISHER_ID` to the organisation ID from **Settings → Organisation accounts**, `OFFERING_ID` to the approved offering's ID, `APPROVED_EXPORT` to the exported file and `SIGNED_MANIFEST` to a **new** output path for this revision. The key, PIN-file path and token configuration established above are reused.

~~~bash
set -euo pipefail
umask 077
ORG_SIGNER="$HOME/.local/share/opencheque-signers/${OC_ENVIRONMENT:?}/${ORG_DOMAIN:?}/org-signer.json"
jq -e --arg pub "${PUBLISHER_ID:?}" --arg id "${OFFERING_ID:?}" \
  '.publisher_id == $pub and .id == $id' "${APPROVED_EXPORT:?}"
oc admin sign "$ORG_SIGNER" oc-offering+jwt "$APPROVED_EXPORT" "${SIGNED_MANIFEST:?}"
~~~

Upload that JWS for the same revision in Studio. Compare the published digest with the approved export's digest. The API state `PENDING_CANARIES` confirms acceptance of the signed publication. Follow section 4 to import the offering, re-sign the node registration and pass its canaries before a consumer can buy an answer.
