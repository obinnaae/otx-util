# Test an occupancy offering on your own Linux machine

First [install the OpenCheque CLI on Linux](../../../docs/LINUX_INSTALL.md). Complete step 4 for your role before starting this exercise.

Use these synthetic files to check the Publisher Node’s claim rules and your signing setup before connecting a workspace. The example returns an affirmative answer when an active account has at least 60 days of occupancy in the observation period. A missing record or insufficient activity returns the ordinary negative answer.

## Validate the draft

Install the [verified CLI and matching analyzer](../../../docs/RELEASE_AND_NODE_INSTALLATION.md). Set `CUSTOMER_KIT` to your customer kit directory. Run the commands in Bash with `jq` installed.

~~~bash
set -euo pipefail
umask 077
SAMPLE="${CUSTOMER_KIT:?set the path to otx-util}/examples/publisher/occupancy"
WORK=$(mktemp -d "$HOME/occupancy-check-XXXXXXXX")
cd "$WORK"
oc claim lint --draft "$SAMPLE/draft.json" | jq -e '.valid'
oc claim analyze "$SAMPLE/draft.json" | jq -e '.valid and .complete'
oc claim simulate "$SAMPLE/draft.json" "$SAMPLE/vectors.json" > simulation.json
jq -e '.passed and (.vectors | length == 3) and all(.vectors[]; .passed)' simulation.json
~~~

The three cases cover an eligible account, insufficient activity and no matching account. Vector names use identifiers such as `eligible_account`. Spaces in names return `SYNTHETIC_VECTOR_INVALID`. The [sample record-source snapshot](source.example.json) uses the same positive record and a reserved example contact. Use it only with your local [record-source service](../../../docs/RECORD_SOURCE_CONTRACT.md).

## Test the record mapping

With the [sample snapshot](source.example.json) running behind your TLS-protected record-source service, set `SOURCE_BINDING` to your configured binding file. The four checks exercise the same contact and occupancy lookups the Node uses.

~~~bash
oc connect test --canaries "${SOURCE_BINDING:?set your binding path}" "$SAMPLE/mapping-canaries.json" \
  | jq -e '.canaries_passed == 4 and .schema_invalid_rows == 0'
~~~

## Sign the sample

Create a sandbox signer under your control. The [publisher guide](../../../docs/PUBLISHER_ADMIN_GUIDE.md#3-connect-the-organisation-key-and-publisher-node) covers OpenBao, PKCS#11 and ordinary Linux with SoftHSM2. Set `ORG_SIGNER` to the absolute path of your signer configuration. If you use SoftHSM2, keep `SOFTHSM2_CONF` set to the configuration for your test token.

~~~bash
jq '.offering' "$SAMPLE/draft.json" > "$WORK/offering.json"
oc admin sign "${ORG_SIGNER:?set the signer configuration path}" oc-offering+jwt \
  "$WORK/offering.json" "$WORK/offering.jws"
test -s "$WORK/offering.jws"
~~~

The CLI checks the signature before writing the JWS. Keep the signing configuration and key on the publisher machine. The signed document and public JWK set can be shared with your test reviewer.

For a live publication, use the **exact approved export** from your own Studio workspace and its assigned publisher and offering IDs. A locally signed example is a signing check. A consumer receives a receipt after an admitted offering answers a funded, authorised case. [Publish an offering](../../../docs/PUBLISHER_ADMIN_GUIDE.md#4-author-publish-and-prove-one-answer) · [Verify the first receipt](../../../docs/CONSUMER_ADMIN_GUIDE.md#3-obtain-the-first-answer)
