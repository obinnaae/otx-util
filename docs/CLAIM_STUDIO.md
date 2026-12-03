# Claim Studio and the executable claim contract

For a first installation, [set up the OpenCheque CLI on Linux](LINUX_INSTALL.md). Check the [tools and inputs for your role](ONBOARDING_TOOLS.md) before running the commands below.

Studio is available to publisher ADMIN, PRODUCT_OWNER and DATA_ENGINEER members. Open **Claim Studio**, start from a reference template or load a saved draft, edit integer columns, named parameters, enum outputs and ordered CEL rules, then run **Lint**, **Analyze** and **Simulate**. Reference templates deliberately start with the ordinary negative; define positive rules and synthetic cases. Saving is not publication.

A draft contains the `offering` you intend to sign and a `record_schema` that maps each integer input column to `int`. Review the price, permitted purposes and consent policy before signing. A saved draft stays private to your organisation.

## Permitted purposes

The vocabulary lists purposes available on the platform. The policy for the publisher’s country and the offering’s sector determines which of them you can offer. An assigned sector takes precedence over the draft’s sector. The **Permitted purposes** field shows the allowed values when a sector policy is available. Check the active policy again when editing an older draft.

For example, to publish a Utility residential address check in the Nigeria pilot sandbox, choose `KYC_ADDRESS_VERIFICATION`. A consumer must also declare this purpose in its workspace. `LAB_VERIFICATION` is a sandbox vocabulary entry and is outside the Utility sector’s allowed purposes in this pilot. If the draft already includes it, remove it and save again. Other sectors, countries and installations can use different policies.

A `REGIME_FLOOR_VIOLATION` on `purpose` means at least one selected use is outside the allowed set. Editing the beneficiary notice does not change that set. When policy and a stale draft disagree, review the reported selections before signing. [Workspace help](WORKSPACE_HELP.md)

## Shared CLI and API

Run these commands on your publisher workstation with the verified CLI and analyzer installed.

```sh
oc claim lint --draft draft.json
oc claim analyze draft.json
oc claim simulate draft.json synthetic-vectors.json
```

The [worked occupancy example](../examples/publisher/occupancy/README.md) includes a draft and three simulation vectors. Each command writes a structured result. Correct any lint errors, incomplete analysis or failed simulations before submitting the draft.

Tenant endpoints:

- GET `/v1/orgs/{org}/studio/templates`: reference starting documents.
- GET `/v1/orgs/{org}/studio/claims`: latest saved drafts.
- GET/PUT `/v1/orgs/{org}/studio/claims/{id}`: current document or `{expected_revision, document}` publication to the private draft registry.
- GET the same resource's `/history`: up to 100 immutable versions.
- POST `/v1/orgs/{org}/studio/lint` or `/analyze` with `{document}`.
- POST `/v1/orgs/{org}/studio/simulate` with `{document, vectors}`.

A vector has `name`, `record` (all declared integer fields, or null), `param_set` and `expected` (an enum output map). Use synthetic values only. Vectors remain request-local and never enter draft history or the audit log. The response contains outputs and pass/mismatch results, not input records.

Save using the current draft revision. If Studio reports HTTP 409, reload the draft and review any intervening changes before saving again. Only authorised members of your publisher organisation can access the draft or its history.

## Types, reachability and failure behavior

The claim expression language supports signed 64-bit integer comparisons and checked arithmetic, boolean operators and conditionals, record/null checks and named integer parameter sets. String/bytes literals in predicates, floating point, unsigned arithmetic, unknown columns/parameters, comprehensions, arbitrary function calls and I/O are refused. Enum outputs are explicit maps; express a conditional output using ordered rules with constant enum maps. Integer and field diagnostics include the rule, line and column.

Limits include eight rules, eight parameter sets, 32 declared integer columns, 128 AST nodes per predicate, depth 32, preparse token/nesting/unary limits, four output keys and the existing 64-byte enum output gate. The engine retains its iteration/deadline bounds. Missing or ineligible contacts must produce the ordinary negative; lint checks the null-record result for every parameter set.

Analysis translates the allowed AST to checked 64-bit bit-vector constraints, including overflow, division/remainder errors, short-circuit validity and ordered-rule precedence. It proves each output reachable or unreachable across all signed 64-bit record values and every named parameter set. It also rejects any reachable evaluation failure with `CLAIM_MAY_FAIL`; a data-dependent arithmetic error cannot bypass the enum entropy budget. Unreachable rules do not consume entropy. An over-budget report includes the reachable output set and required whole bits.

If analysis times out or reports incomplete results, simplify the rule and rerun it. For native CLI analysis, set `OPENCHEQUE_ANALYZER` to the matching verified Z3 executable. [Install the runtime and analyzer](RELEASE_AND_NODE_INSTALLATION.md)

The signed Linux amd64 runtime includes the Z3 analysis executable and its license. Run Studio analysis in this image if the standalone CLI host lacks the corresponding Z3 runtime.
