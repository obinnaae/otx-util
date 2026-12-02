# Claim Studio and the executable claim contract

Studio is available to publisher ADMIN, PRODUCT_OWNER and DATA_ENGINEER members. Open **Claim Studio**, start from a reference template or load a saved draft, edit integer columns, named parameters, enum outputs and ordered CEL rules, then run **Lint**, **Analyze** and **Simulate**. Reference templates deliberately start with the ordinary negative; define positive rules and synthetic cases. Saving is not publication.

A draft contains `offering` (the canonical executable Offering used by all services) and `record_schema` (column name → `int`). Reusing the runtime representation avoids a separate Studio evaluator or an unsigned translation step. Review the offering price and policy before signing. A zero price in a draft template grants no routing authority.

## Shared CLI and API

On the authorised SSH host:

```sh
oc claim lint --draft draft.json
oc claim analyze draft.json
oc claim simulate draft.json synthetic-vectors.json
```

The existing `oc claim lint pack.json` remains available for seed packs. Commands print structured results and exit nonzero on invalid analysis or failed vectors.

Tenant endpoints:

- GET `/v1/orgs/{org}/studio/templates`: reference starting documents.
- GET `/v1/orgs/{org}/studio/claims`: latest saved drafts.
- GET/PUT `/v1/orgs/{org}/studio/claims/{id}`: current document or `{expected_revision, document}` publication to the private draft registry.
- GET the same resource's `/history`: up to 100 immutable versions.
- POST `/v1/orgs/{org}/studio/lint` or `/analyze` with `{document}`.
- POST `/v1/orgs/{org}/studio/simulate` with `{document, vectors}`.

A vector has `name`, `record` (all declared integer fields, or null), `param_set` and `expected` (an enum output map). Use synthetic values only. Vectors remain request-local and never enter draft history or the audit log. The response contains outputs and pass/mismatch results, not input records.

Ownership is bound to the authenticated organisation, independently of submitted publisher IDs. Browser mutations require CSRF. Saves recheck membership under the organisation lock, publish an immutable optimistic revision and append an organisation-scoped audit event in the same transaction. Conflicts return 409; reload before resubmitting. A different tenant cannot read a draft or its history.

## Types, reachability and failure behavior

The shipping bounded CEL profile supports signed 64-bit integer comparisons and checked arithmetic, boolean operators and conditionals, record/null checks and named integer parameter sets. String/bytes literals in predicates, floating point, unsigned arithmetic, unknown columns/parameters, comprehensions, arbitrary function calls and I/O are refused. Enum outputs are explicit maps; express a conditional output using ordered rules with constant enum maps. Integer and field diagnostics include the rule, line and column.

Limits include eight rules, eight parameter sets, 32 declared integer columns, 128 AST nodes per predicate, depth 32, preparse token/nesting/unary limits, four output keys and the existing 64-byte enum output gate. The engine retains its iteration/deadline bounds. Missing or ineligible contacts must produce the ordinary negative; lint checks the null-record result for every parameter set.

Analysis translates the allowed AST to checked 64-bit bit-vector constraints, including overflow, division/remainder errors, short-circuit validity and ordered-rule precedence. It proves each output reachable or unreachable across all signed 64-bit record values and every named parameter set. It also rejects any reachable evaluation failure with `CLAIM_MAY_FAIL`; a data-dependent arithmetic error cannot bypass the enum entropy budget. Unreachable rules do not consume entropy. An over-budget report includes the reachable output set and required whole bits.

Z3 5.3.3 runs as a separate process with a 128 MB budget, a three-second solver limit and a four-second parent deadline. The API permits at most two concurrent analyses/simulations per process. Timeout, unknown, malformed output or missing tooling produces incomplete analysis and blocks approval. Synthetic simulation uses the same oc-core CEL interpreter as Publisher Nodes.

The signed Linux amd64 runtime includes the Z3 analysis executable and its license. Run Studio analysis in this image if the standalone CLI host lacks the corresponding Z3 runtime.
