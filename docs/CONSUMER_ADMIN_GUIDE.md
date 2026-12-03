# Consumer administrator guide

Use **Help** in the upper-right corner of the Console to browse topics, or open the **Help** link beside a form for its fields and actions. [Workspace help](WORKSPACE_HELP.md)


**First time here?** Follow [Get your first verified answer](CONSUMER_CONTAINER.md). The guided container lets you check a practice receipt, connect a Gateway access directory and request a real answer. The steps below cover creating the workspace and the native CLI and SDK route for integration teams.

This walkthrough ends with your backend receiving one consented answer, checking its receipt and finding the corresponding USD charge. Use a **Consumer** organisation separate from the counterparty following the [publisher guide](PUBLISHER_ADMIN_GUIDE.md). An administrator owns workspace setup, a developer owns the private Gateway, Finance owns the wallet and the beneficiary decides whether to share an answer.

## Start here on Linux

To find the installer fingerprint, sign in to the Console URL your organisation uses and select your **Consumer** workspace. Go to **Settings → Onboarding → Release-signing key**. Confirm the environment is **Sandbox** and select **Copy fingerprint**. You can do this in a browser before installing any tools. The [Linux install guide lists the public sandbox fingerprint](LINUX_INSTALL.md#3-verify-and-install-the-cli) and explains what to do if the panel is unavailable. For a production installation, use the fingerprint displayed in your production Console.

1. On the Linux machine that will verify receipts, [install and verify the OpenCheque CLI](LINUX_INSTALL.md). Confirm `oc claim templates` lists templates. In step 4 of that guide, install the bundled Python SDK and run the first-answer example's help. Repeat these steps on the authorised backend if it is a different machine.
2. [Verify a signed sample receipt offline](../examples/consumer/offline-receipt/README.md). This checks your local installation before you need an account, credentials or funds.
3. Collect the sandbox Console URL and identities from the [onboarding handoff](BEFORE_YOU_BEGIN.md#collect-the-handoff-for-your-installation). Your infrastructure team can use the [Gateway deployment tools](ONBOARDING_TOOLS.md#deploy-a-publisher-node-or-subscriber-gateway) to prepare the private service.

## 1. Open and verify the sandbox account

1. Obtain the sandbox Console origin, country, trusted CA and designated consumer-owned Gateway origin from the installation operator. Use the invitation and HTTPS origins supplied for your own workspace. Set `CUSTOMER_KIT` to this repository’s absolute path. Register with your work email, verify it, enrol MFA and sign in. For an invitation, sign in with the exact invited address and accept. A founder registers one organisation and can activate **Consumer** under **Settings → Organisation accounts**. Select it and record its organisation ID and environment.
2. Use **Settings → Users** to invite the developer/integration owner and finance owner using their exact work addresses on the registered domain. Open **Settings → Onboarding → Verify your domain**. Request the TXT challenge, publish its displayed name and value, wait for DNS, then verify before expiry. Use the active challenge after reloading. Record the verified domain.
3. In **Verify the business**, enter the legal identity, country, domain, regulator/reference if applicable, business privacy email and class. Use the synthetic business identity provided for your sandbox. Select the incorporation document type, use **Attach sample PDF** when offered, and wait for a ready document before submitting. Follow field-level corrections or the additional-checks review. Have the authorised signatory open and accept the exact current agreement and notice versions. Check **Settings → Onboarding** for completed tasks.
4. In the Consumer integrations workspace, open **purpose declarations**, choose an allowed purpose and save. The example uses `KYC_ADDRESS_VERIFICATION`. Confirm the operator-approved buyer class and country match the publisher's terms. A clean test KYB result can still have an ineligible class. Use an offering open to that class or ask the authorised reviewer to establish the correct classification from evidence.

## 2. Configure the private Gateway and fund the workspace

1. The consumer platform engineer provisions the signed Subscriber Gateway release and the service TLS identity, signing/DPoP key, app-to-Gateway credential, CA bundle and private vault credential in the consumer's secret store. Mount the required files into the Gateway through ESO. Obtain its raw Ed25519 public key from the controlled signer. Confirm the environment, organisation ID, configured Switchboard/Consent Service origins and publisher trust entry with the operator. Distribute only the Gateway URL, app credential and CA to the authorised backend. [Release verification](RELEASE_AND_NODE_INSTALLATION.md) · [Independent publisher trust](PUBLISHER_TRUST.md)
2. Confirm the sandbox Gateway public key with the consumer engineer. In **Integrations → API clients**, create a sandbox `API_CLIENT` with the enrolled key and a daily spend cap. Save the one-time client secret immediately in the consumer's secret provider. Configure `oauth.token_endpoint`, `oauth.client_id` and `oauth.client_secret_file` on the Gateway. Save the returned secret as its exact value without a trailing newline. The Gateway signs its DPoP requests. Applications authenticate separately with the app-to-Gateway token. [Client configuration and rotation](API_CLIENTS.md)

3. Configure the consumer-owned HTTPS vault resolver. It accepts a fixed authenticated lookup with `subject_ref` and `publisher_id` and returns the matching opaque IDs, contact kind/value and the permitted secondary inputs. For sandbox, prepare one synthetic subject with the publisher's positive fixture, one negative and one unknown reference. For the occupancy example both parties use the same synthetic contact and compatible normalized address. Configure the Consent Service sandbox inbox or the controlled synthetic SMS/email route so the **test beneficiary** can receive the invitation and code. Verify the unknown subject returns `SUBJECT_REF_UNKNOWN` before trying the funded case. [Vault request/response example](VAULT_RESOLVER.md) · [Beneficiary sandbox inbox](SANDBOX_INBOX.md)
4. Open the wallet under **Funds** in the selected Consumer account. Check the USD available balance. Use the sandbox funding action available to Finance, or the operator-assisted test top-up, and verify the **posted** credit. If using hosted card/bank funding, finish the provider flow and wait for a matched settlement. Returning to the Console alone does not credit the wallet. Check client caps and cover the price of all requested answers **plus** any applicable consent-session fee. Use the price shown on your offering and the fee schedule for your account. [Funding and reconciliation](GO_LIVE_AND_RECEIPTS.md#wallets-and-usage)

For Kubernetes, follow the [deployment tool installation and chart preview](ONBOARDING_TOOLS.md#deploy-a-publisher-node-or-subscriber-gateway) first. For the commands below, enter the context from `kubectl config get-contexts`, the assigned namespace, and the absolute path to your reviewed Gateway values. Use the operator-reviewed Gateway values for this Consumer and environment. They identify the signed Gateway image, protected service identity and configuration mounts, the app credential, OAuth secret, trust bundle, vault binding and permitted network routes. Once the operator has provisioned ESO and the namespace, the consumer engineer can render the chart, deploy and confirm readiness before handing the HTTPS origin to the application team. Start from the [Gateway Helm values](../deploy/subscriber-gateway.example.yaml).

~~~bash
read -r -p 'Approved Kubernetes context: ' KUBE_CONTEXT
read -r -p 'Assigned consumer namespace: ' CONSUMER_NAMESPACE
read -r -p 'Reviewed Gateway values file (absolute path): ' GATEWAY_VALUES
helm --kube-context "$KUBE_CONTEXT" template subscriber-gateway "$CUSTOMER_KIT/charts/opencheque" \
  --namespace "$CONSUMER_NAMESPACE" -f "$GATEWAY_VALUES" > /dev/null
helm --kube-context "$KUBE_CONTEXT" upgrade --install subscriber-gateway "$CUSTOMER_KIT/charts/opencheque" \
  --namespace "$CONSUMER_NAMESPACE" -f "$GATEWAY_VALUES" --wait --timeout 5m
kubectl --context "$KUBE_CONTEXT" -n "$CONSUMER_NAMESPACE" rollout status deployment/subscriber-gateway --timeout=5m
~~~

## 3. Obtain the first answer

Run these commands on the **authorised consumer backend** using its private mounts. Your application must associate the case and any result with the authenticated person or workflow authorised to request it. Set `CUSTOMER_KIT` to the customer kit directory. Use the consumer engineer’s Gateway HTTPS origin, app-token mount and trusted CA file for the three `OC_GATEWAY_*` variables below. Copy `PUBLISHER_ID` and `OFFERING_ID` from the publisher handoff and set `SUBJECT_REF` to the opaque identifier returned by the consumer’s vault team. Start with one required offering. Use the sandbox subject reference established in step 2. Keep the state directory private and use a fresh directory per case.

~~~bash
set -euo pipefail
cd "$CUSTOMER_KIT"
PY="$HOME/oc-admin-venv/bin/python"
EXAMPLE="$CUSTOMER_KIT/examples/admin/first_answer.py"
read -r -p 'Private Gateway HTTPS address from your consumer engineer: ' CONSUMER_GATEWAY_HTTPS_ORIGIN
read -r -p 'Absolute path to the mounted application-token file: ' APP_TOKEN_MOUNT
read -r -p 'Absolute path to the trusted Gateway CA file: ' TRUSTED_CA_FILE
test -r "$APP_TOKEN_MOUNT"
test -r "$TRUSTED_CA_FILE"
export OC_GATEWAY_URL="$CONSUMER_GATEWAY_HTTPS_ORIGIN"
export OC_GATEWAY_TOKEN_FILE="$APP_TOKEN_MOUNT"
export OC_GATEWAY_CA="$TRUSTED_CA_FILE"

umask 077
CASE_DIR=$(mktemp -d "$HOME/oc-case-XXXXXXXX")
"$PY" "$EXAMPLE" catalogue > "$CASE_DIR/catalogue.json"
jq . "$CASE_DIR/catalogue.json"
~~~

1. Find the publisher and exact offering from the publisher handoff. If missing, check tenant class, jurisdiction, purpose, healthy heartbeat, G3, environment and Gateway/Consent trust. In production also check G4. Inspect the price and currency. A listed offering says nothing about any particular person.
2. Open the case, save the returned ID, and request the hosted invitation once. The request contains the opaque vault reference. Use the same authorised backend when resuming.

~~~bash
read -r -p 'Publisher ID from your catalogue: ' PUBLISHER_ID
read -r -p 'Offering ID from that publisher: ' OFFERING_ID
read -r -p 'Opaque subject reference from your authorised backend: ' SUBJECT_REF
"$PY" "$EXAMPLE" open --publisher "$PUBLISHER_ID" --offering "$OFFERING_ID" \
  --subject-ref "$SUBJECT_REF" --purpose KYC_ADDRESS_VERIFICATION > "$CASE_DIR/case-id"
CASE_ID=$(cat "$CASE_DIR/case-id")
"$PY" "$EXAMPLE" invite "$CASE_ID"
"$PY" "$EXAMPLE" status "$CASE_ID"
~~~

3. The **beneficiary** opens the private link, reviews the named requester, purpose, offerings and notice, adjusts optional selections, confirms the contact and chooses **Send approval code**. They enter the received code and choose **Approve selected answers**, or decline. The Consumer admin can poll status. Continue only after `APPROVED`. If declined or expired, stop this case. Handle withdrawal and delivery failures through the documented human flow. Keep links, codes and contact values out of support messages, logs and agent transcripts.
4. Persist one idempotency key for this verification before the first call. Run the following in the same private directory context. After an uncertain response, use the same case, same request and same key. Preserve the response for the authorised application and immediately export the receipt evidence for each answered item.

~~~bash
test -s "$CASE_DIR/idem" || "$PY" -c 'import uuid; print(uuid.uuid4())' > "$CASE_DIR/idem"
"$PY" "$EXAMPLE" verify "$CASE_ID" --idem "$(cat "$CASE_DIR/idem")" > "$CASE_DIR/answer.pending" && mv "$CASE_DIR/answer.pending" "$CASE_DIR/answer.json"
jq '{charged_minor,items:[.items[] | {offering_id,status,receipt_id}]}' "$CASE_DIR/answer.json"
RECEIPT_ID=$(jq -er '.items[] | select(.status=="ANSWERED") | .receipt_id' "$CASE_DIR/answer.json")
"$PY" "$EXAMPLE" evidence "$RECEIPT_ID" > "$CASE_DIR/evidence.json"
~~~

5. **Success:** the item is `ANSWERED`, has the agreed bounded output and a signed receipt, and `charged_minor` matches the price. A valid negative answer is billable. An `UNAVAILABLE` item has no answer charge. Verify the evidence against an independently trusted publisher organisation root, Switchboard log root and signed release-manifest digest. Keep the bundle and receipt in access-controlled storage before restarting the Gateway. Compare the transaction in **Activity** and **Funds** to the expected USD amount. Give the publisher the receipt reference through an authorised channel. [Receipt evidence contract](GO_LIVE_AND_RECEIPTS.md#offline-receipt-evidence)

Place the verified `oc` executable on PATH. Supply the raw Ed25519 public roots and the release-manifest digest from the installation record. Set the three trust variables before exporting them. The offline command verifies the bundle, checks the expected publisher and offering, and reads the bounded outputs from the authenticated receipt. The authorised application can now use the result for the original case and purpose.

~~~bash
export OC_ENVIRONMENT=sandbox
read -r -p 'Trusted publisher public root from your installation record: ' PUBLISHER_ROOT
read -r -p 'Trusted Switchboard log public root: ' SWITCHBOARD_LOG_ROOT
read -r -p 'Approved release-manifest digest (sha256:...): ' RELEASE_DIGEST
export PUBLISHER_ROOT SWITCHBOARD_LOG_ROOT RELEASE_DIGEST
"$PY" "$EXAMPLE" check --bundle "$CASE_DIR/evidence.json" --receipt-id "$RECEIPT_ID" \
  --publisher "$PUBLISHER_ID" --offering "$OFFERING_ID" > "$CASE_DIR/verified-answer.json" &&
  jq '{status,offering_id,outputs}' "$CASE_DIR/verified-answer.json"
~~~

In the worked sandbox case, the verified output is `{"OCCUPANCY":"ACTIVE_RESIDENTIAL","CONFIDENCE":"HIGH"}` and the wallet capture is USD 0.25.

A 402 means the operation lacked funds. Inspect funding and capture before retrying. For a 429, check client caps and session limits. For an unknown outcome, reconcile the original case, idempotency key and statement before taking another action. [Gateway errors](GATEWAY_ERRORS.md)

## 4. Move the Consumer account to production

Install the independently verified production executable on the authorised machine using the [production release commands](RELEASE_AND_NODE_INSTALLATION.md#production-and-upgrades). Run `command -v oc` there before signing.

1. Export the Consumer setup file from sandbox **Settings → Onboarding**. Select the **production** installation, same domain/country and Consumer account, then preview and confirm the import. Recheck declared purposes against the target vocabulary. Verify domain control, real KYB evidence, current agreements and country activation there. The import fills untouched forms. Provision credentials and funds in production and obtain fresh consent and approvals there.
2. Provision the real vault endpoint, production Gateway signer, app credential, IdP configuration and production service trust. Register the production Gateway key using a fresh challenge. Submit an authorised runner's signed report for all six sandbox scenarios: approval, decline, expiry, exact retry, insufficient funds and receipt verified. Bind it to the target organisation and Gateway public key. The report must be current and verifiable by the platform's configured runner key. Reports from a mocked provider cannot unlock production. [Challenge and scenario proof contract](GO_LIVE_AND_RECEIPTS.md#consumer-go-live)
   In **Consumer go-live**, request the five-minute challenge with the production Gateway public key. Save the returned `claims` object as `gateway-challenge.json`. On the authorised signing workload, run the following with the production Gateway signer and a new output file. Submit the returned signed challenge and this proof for the same organisation, key and admin session. If it expires, start with a fresh challenge.

On that workload, obtain the absolute path to the signer configuration for the enrolled production Gateway key from its custodian. The [signer setup](ONBOARDING_TOOLS.md#publisher-signing) describes the supported adapters. The public key of this signer must match the Gateway key in the challenge.

~~~bash
read -r -p 'Production Gateway signer configuration (absolute path): ' GATEWAY_SIGNER
oc admin sign "$GATEWAY_SIGNER" oc-go-live-gateway+jwt gateway-challenge.json gateway-proof.jws
~~~

3. After verified onboarding, agreements and country activation, Finance can initiate approved real funding with the configured provider. Wait for settlement and a funded USD wallet. Check the Consumer **go-live** checklist until every required check passes. An **ADMIN** then creates the production API client with the registered key, configures the one-time secret in the production Gateway and sets spend limits. A rotated Gateway key requires fresh proof and scenario evidence.
4. Select the publisher's **ACTIVE** production offering. Obtain approval for the counterparty, amount and beneficiary transaction, then repeat step 3 with production origins, credentials, `OC_ENVIRONMENT=production` in the offline verifier, and a new case directory. The beneficiary makes a fresh decision. Retain a production-valid receipt and reconcile the capture on the consumer statement. If a prerequisite fails, use the individual checklist result to identify the responsible admin, finance owner or platform operator.
