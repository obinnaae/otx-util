# Automatic sandbox canary gate

Publication is immutable; admission is live. Switchboard schedules a separate check for each published offering. It does not expose that offering for new planning until its gate is `CANARY_PASSED`. A heartbeat only reports availability. Production remains `LOCKED`.

## Custodian setup

Install the exported, publisher-signed offering with `oc claim import`, then issue a fresh organisation-signed node registration containing its exact manifest and source-binding digest. Configure the node with its admitted SourceBinding, startup mapping canaries and a private synthetic claim fixture file for each offering:

```json
{
  "source_binding": "/run/config/SourceBinding.json",
  "source_canaries": "/run/canaries/mapping.json",
  "offering_canaries": {
    "utility-occupancy-v1": "/run/canaries/utility-occupancy-v1.json"
  }
}
```

This is a fragment of ServiceConfig, not a complete credential-bearing configuration. The fixture format and coverage requirements are in [CANARY_REPORTS.md](CANARY_REPORTS.md). Fixtures and source credentials stay in the publisher environment. Mount the files read-only through the existing chart's `secretMounts`; ESO may source them from OpenBao or the custodian's chosen provider. They are not public ConfigMaps, image layers or Switchboard uploads.

Complete the existing `oc connect delivery test` SMS code-back with the publisher's own synthetic test number. G3 requires a current Consent Service-signed delivery receipt even for an email-only offering, as required by . Changing the delivery binding requires another real delivery test. Operators may run `oc connect report` for diagnosis; uploading a report or clicking approval is not required to run G3.

## Automatic protocol

Switchboard verifies the current registered node and organisation root, installed manifest, source binding, resolved policy and SMS delivery receipt. It issues a signed, single-use, 60-second challenge bound to the offering and registration. The node accepts it only on the authenticated relay API, with a current settings lease and exact installed identities.

The node opens a separate read-only, TLS-verified source worker, rechecks effective privileges and startup mapping canaries, and evaluates the configured synthetic claim/contact cases through the same eligibility and CEL pipeline as live requests. A one-job semaphore bounds operator work; the live exchange mutex is not held during this work. Each case has three samples under the effective runtime response floor and the 250 ms limit. Source schema errors cannot pass as an ordinary negative.

Switchboard independently verifies the node signature, challenge nonce/freshness, registration, source and offering digests, every required scenario/parameter-set, sample counts, schema counter and timing bounds. A self-reported `passed` flag is insufficient. Policy revisions, registration and delivery receipt are locked and checked again before admission commits.

A successful admission lasts no longer than its registration or delivery receipt. Report expiry is its freshness window at admission, not permission to reuse that report for another challenge. Registration and delivery-test changes invalidate gates and schedule new checks. Runtime catalog selection also checks current registration/source/delivery identities, so mismatched stored evidence cannot become routable. The explicit local R0 seed path remains separate; deployed catalogs require publication and G3.

## Failure and recovery

Pending work retries automatically, at most once per minute per offering. A failing offering does not place other offerings into its failure state. `SMS_DELIVERY_NOT_TESTED`, missing fixtures and signed scenario/timing failures remain non-routable. A suspended offering is not automatically reopened.

The publisher's existing publication status view shows the gate, fixed failure code and failed canary number. Its tenant-authorized API returns up to 20 immutable signed report records and attempt timestamps. Reports contain scenario identifiers, counts, timings and artifact digests; they contain no contacts, record identifiers, source rows or answer values. Audit and notification events use only these content-free references. Exact completed exchange retries retain their original response and charge after a gate later closes.
