# Verify a sample receipt offline

First [install the OpenCheque CLI on Linux](../../../docs/LINUX_INSTALL.md). Complete step 4 for your role before starting this exercise.

Use this exercise to check your consumer machine before you enrol a Gateway or open a case. It needs the verified `oc` executable on PATH, the [Python SDK](../../../sdk/python/README.md) installed in your active Python environment, and `jq`. No sign-in, DNS change or funding is required.

The [evidence bundle](evidence.json) contains a signed example answer, publisher-signed Node registration and signed release-log checkpoint. The [expected inputs](expected.json) contain the public test roots, release digest and receipt ID for this example only. The signatures were created with disposable sandbox keys. The example represents a synthetic occupancy answer and records no beneficiary decision or charge.

Set `CUSTOMER_KIT` to the absolute path of your `otx-util` checkout. Run the following in Bash. The parentheses keep the example trust settings in a subshell.

~~~bash
(
  set -euo pipefail
  sample="${CUSTOMER_KIT:?set the path to otx-util}/examples/consumer/offline-receipt"
  first_answer="$CUSTOMER_KIT/examples/admin/first_answer.py"
  expected="$sample/expected.json"
  export PUBLISHER_ROOT SWITCHBOARD_LOG_ROOT RELEASE_DIGEST OC_ENVIRONMENT
  PUBLISHER_ROOT=$(jq -er .publisher_root "$expected")
  SWITCHBOARD_LOG_ROOT=$(jq -er .log_root "$expected")
  RELEASE_DIGEST=$(jq -er .release_digest "$expected")
  OC_ENVIRONMENT=$(jq -er .environment "$expected")
  publisher=$(jq -er .publisher "$expected")
  offering=$(jq -er .offering "$expected")
  receipt_id=$(jq -er .receipt_id "$expected")

  python "$first_answer" check --bundle "$sample/evidence.json" \
    --receipt-id "$receipt_id" --publisher "$publisher" --offering "$offering"
)
~~~

Expect `status` to be `VALID`, `offering_id` to be `sample-occupancy-v1`, and the signed outputs to be `OCCUPANCY=ACTIVE_RESIDENTIAL` and `CONFIDENCE=HIGH`. To test rejection, run the same block with `--offering different-offering`. The command should exit with an error and withhold the answer.

For a case from your own Gateway, obtain the publisher root, Switchboard log root and approved release digest through your installation's independent trust channels. Supply the receipt ID, expected publisher and offering from your own case. [Verify your first answer](../../../docs/CONSUMER_ADMIN_GUIDE.md#3-obtain-the-first-answer)
