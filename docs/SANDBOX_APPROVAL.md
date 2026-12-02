# Automatic sandbox approval

Policy checks operate on a saved, immutable Studio draft. ADMIN or PRODUCT_OWNER requests an assessment; no governance reviewer is required for an in-policy sandbox offering. An assessment is not publication or a canary pass. Production remains locked.

The assessment validates resolved consent/regime/sector policy, controlled buyer terms and currency, complete claim analysis, translated notice coverage and the reference claim profile. It requires a reachable positive answer as well as the ordinary negative; a placeholder claim that always returns the negative cannot pass. Required consent, single use and the STANDARD/private profile remain enforced.

Within the reference claim's sector, integer source columns and output enums, an offering is automatically APPROVED if it also fits the current sandbox_max_entropy_bits setting. That setting defaults to three bits and is bounded at six; GOVERNANCE/OPERATIONS can publish it through the existing audited settings registry. Requested budgets above that automatic limit, novel claim types, changed output vocabularies and non-reference schemas produce EXCEPTION_REQUIRED for that offering. Structural or policy failures and incomplete solver analysis produce REFUSED. Neither exception nor refusal grants execution permission.

## Revision integrity

Every result records the exact draft revision/digest, canonical publishable offering digest (including the analyzer-derived closed output set), settings/regime/vocabulary revisions, analysis and reasons. The server computes analysis itself; the caller cannot submit a claimed successful report. At commit it locks and compares the draft and policy registry revisions using the same locks as registry publication, then records the assessment and tenant audit event atomically. Concurrent draft or policy changes return APPROVAL_INPUT_CHANGED or the draft revision conflict instead of approving mixed inputs.

GET rechecks draft and policy revisions and reports STALE when they have changed. An old result is retained for audit, but it cannot authorize a newer manifest. Sandbox publication must revalidate both this binding and current delivery/canary evidence. The Studio clears old displayed checks after edits and refuses to assess unsaved changes.

## APIs and exception visibility

- POST /v1/orgs/{org}/studio/claims/{id}/approval takes {expected_revision} for the saved draft.
- GET the same path returns the latest decision with current/status fields, or NOT_ASSESSED.
- GET /v1/governance/offering-exceptions lists up to 100 latest per-offering exception records for a separately granted GOVERNANCE operator.

Exception records are independent: one novel offering cannot pause another offering or its publisher. This is the R1 exception handoff; it does not enable the R2 human exception disposition or production approval workflow. DPO and DATA_ENGINEER can inspect the draft/assessment, but cannot request offering approval without ADMIN or PRODUCT_OWNER.
