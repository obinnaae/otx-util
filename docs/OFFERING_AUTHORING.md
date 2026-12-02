# Offering authoring and commercial admission

Claim Studio can turn a saved claim into an offering draft. The author chooses an exact integer price in ISO currency minor units, permitted purpose codes, buyer classes and buyer jurisdictions. Private delivery and STANDARD publisher-signed assurance are supported for signed offerings. ATTESTED requests fail with ASSURANCE_UNAVAILABLE.

The price preview uses the current audited settings revision and the same integer rounding rule as receipt capture: publisher royalty is floor(price × royalty_bps / 10000); the platform receives the remainder. The response includes all three integer amounts, formatted currency amounts, vocabulary/settings revisions and an explicit per-answer basis. Consent charges are separate. A preview is not a quote lock: an admitted exchange freezes its own current revision as described in [wallet and admission rules](MONEY_AND_ADMISSION.md).

## Signed contract and ownership

Commercial terms are part of the canonical Offering, so changing a class, jurisdiction, delivery or assurance changes the publisher-signed offering digest. New offering saves require complete nonempty class/jurisdiction selections and validate current controlled vocabularies and configured currencies. A private claim draft can remain incomplete until offering configuration.

ADMIN and PRODUCT_OWNER may save commercial drafts. DATA_ENGINEER may author and simulate claims but cannot save an offering's commercial terms. Every save uses the existing tenant checks, browser CSRF, optimistic revision, immutable history and audit transaction. Drafts do not appear in the discovery catalog.

- POST /v1/orgs/{org}/studio/offerings/preview: {document, locale}.
- GET/PUT /v1/orgs/{org}/studio/offerings/{id}: the canonical Studio document and {expected_revision, document} update.
- Claim and offering drafts share the same revision history. An old claim tab cannot overwrite a new offering revision.

## Buyer classification and runtime enforcement

Ask your installation operator to confirm the consumer class assigned to your organisation. A consumer administrator can then declare the purposes its members may use. Review the class, jurisdiction and purpose on the proposed offering before opening a case.

Discovery reports eligibility against the buyer's assigned classes and registered country. Pre-delivery consent authorization and new exchange admission enforce the same signed restrictions and current vocabulary. At least one assigned class must match, the buyer country must be explicitly permitted, and the node assurance must meet the minimum. Unclassified buyers are denied. This check precedes the synthetic-country sandbox regime exception, so fixtures cannot bypass commercial policy. Exact completed retries retain their saved response and original billing.

This is sandbox authoring/admission infrastructure. through add consent configuration, policy checks and publisher-signed gated publication; this page does not mark those gates complete.
