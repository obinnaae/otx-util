# Consent policy authoring

Configure the permitted consent levels and delivery media in the offering. Lawful-basis processing requires a separately approved, dual-control authorisation. [Governed operations](CUSTOMER_OPERATIONS.md)

## Resolution and signed policy

POST /v1/orgs/{org}/studio/consent/resolve accepts a Studio {document}. It returns the resolved document and regime ID/revision. A blank consent level, empty media or zero approval validity inherits the publisher country's current regime and selected sector. Unmapped and synthetic countries use the strict family for new authored offerings. Media sets resolve in PHONE, EMAIL order. Signed offerings always contain resolved values; later regime changes do not rewrite their signatures.

The offering retains its canonical consent_level, consent_media and approval_valid_seconds fields. Optional consent_options adds required, methods, max_uses, subject_source and tighter eligibility. Omitted fields preserve legacy seed digests. The OTP profile requires required=true, methods=[OTP], max_uses=1 and subject_source=CONSENT_CONTACT. A supplied sector must exist in the regime and permit every purpose. A governance-assigned sector is authoritative; an author cannot override it with a different, weaker sector. The offering resolver and runtime regime enforcement use the same shared checks.

A no-consent request forbidden by the regime returns REGIME_FLOOR_VIOLATION. For lawful-basis processing, a permitted purpose and basis also require a volume cap, contact budget and two designated approvers. A lawful-basis approval is never inferred from a vocabulary entry.

## Eligibility and delivery

Standard CB1 consent uses the phone number or email the beneficiary confirmed. Exactly one active holder or joint holder must match before the publisher reads the claim. Historical verification, delivery and contact start dates can all be absent. Telco phone checks retain a 72-hour SIM-swap cooling period. CB2 requires 90 days of tenure, verification within 365 days and a 168-hour telco cooling period. Explicit CB1 history policies retain their 30-day minimum tenure and accept recent verification or successful delivery. Lawful-basis calls retain their independent eligibility checks. An author may increase tenure/cooling and shorten proof age. Validation returns BASELINE_VIOLATION with the field and exact constraint. Runtime combines all requested offerings with the strictest level, maximum tenure/cooling, shortest proof age/approval lifetime and media intersection. The publisher applies that combined eligibility to every requested claim; data-dependent failures still fold to ordinary negative answers.

For OTP offerings, PHONE cannot be saved without a current verified publisher node and an unexpired Consent Service signed code-back receipt for the exact node and delivery-binding digest. Missing, forged, expired or changed bindings return SMS_DELIVERY_NOT_BOUND. A changed route must pass a new code-back test. This is a real delivery check through the publisher-owned route; it is not a checkbox in Studio.

## Roles and persistence

ADMIN and PRODUCT_OWNER configure offering policy. DPO can read/analyze drafts and change only consent fields of an existing draft. It cannot create a claim or alter price, buyer restrictions, sector, claim source or output enums. Every save retains optimistic revision protection, tenant isolation, CSRF and transactional role revalidation/audit. The server returns the resolved document so the browser's next edit uses the values actually saved.
