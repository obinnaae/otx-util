# Signed source and claim canary reports

For a first installation, [set up the OpenCheque CLI on Linux](LINUX_INSTALL.md). Check the [tools and inputs for your role](ONBOARDING_TOOLS.md) before running the commands below.

`oc connect report <node-config.json> <private-synthetic-cases.json> <new-report.json>` exercises the publisher's real admitted source binding. It verifies the organisation-signed node registration and offering manifest, checks the dedicated read-only database role and mapping canaries, then evaluates contact eligibility, secondary matching and the claim using the live node's shared host procedure. The command writes a new private file and never overwrites an existing report.

The report is signed by the registered node key and binds the publisher, node, environment, exact registration, source binding, offering, private mapping and claim fixture digests, nonce and time window. It contains only fixed scenario identifiers, parameter-set names, sample counts, response timing and fixed failure codes. Contacts, secondary inputs, record identifiers and actual/expected answer values stay inside the publisher environment. The JSON summary is for operator display; verifiers authenticate the signed `report` field.

## Private fixtures

A fixture file has `version: 1`, `synthetic: true`, `offering_id` and `cases`. Each case specifies `scenario`, `param_set`, `contact_kind`, `contact`, `secondary` and the complete expected enum tuple. Use custodian-provided synthetic rows in the actual mapping, with timestamps appropriate for the current consent policy. The file remains private to the publisher and is never uploaded to Switchboard.

Required scenarios for each named parameter set:

| Scenario | What the real source must demonstrate |
| --- | --- |
| HOLDER_POSITIVE | One eligible record, correct secondary match and the expected positive tuple |
| HOLDER_NEGATIVE | One eligible matching record that evaluates to the ordinary negative |
| NOT_FOUND | No contact-index row; the same ordinary negative |
| AUTHORIZED_USER | Nonempty authorised-user rows excluded by holder policy |
| RECENT_CONTACT | Holder contact tenure below the effective floor; ordinary negative |
| UNVERIFIED | Holder rows without verification or delivery evidence; ordinary negative |
| AMBIGUOUS | More than one eligible matching record; ordinary negative |
| SIM_SWAPPED | Required for telco PHONE offerings; recent SIM change excludes the holder |

Expected tuples must satisfy the signed output contract. Any schema-invalid source row makes the signed report fail, including rows folded into an otherwise ordinary negative. The fixture set must cover every tuple in a published manifest's closed output set. A missing synthetic row cannot masquerade as a successful non-holder or recent-contact check: the runner checks the source scenario as well as the final uniform answer.

Each case runs three times with the node's response floor. Every sample must remain below 250 ms. Inputs are capped at 64 KiB, fixtures at 64 cases, and total evaluation at 50 seconds (enough for 64 × 3 samples below 250 ms). CLI reports use the configured publisher floor; the automatic node gate additionally uses the current runtime policy. Failed checks produce a signed failing report and a nonzero exit status. Malformed fixtures, missing coverage, an untrusted registration or changed binding are refused before claim execution.

## Admission boundary

Review the report locally with the publisher’s data owner. To make the offering discoverable, follow the [automatic sandbox canary gate](AUTOMATIC_CANARY_GATE.md). The running node must answer a fresh challenge with the admitted configuration and a current delivery test. Production has its own admission checks.
