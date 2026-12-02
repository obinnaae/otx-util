# Locales, formats and currencies

The same validated presentation pack serves the console, sandbox inbox, beneficiary controls and public formatting endpoints in all four services. Configure the absolute pack path with ServiceConfig.presentation. Missing configuration retains the complete English baseline. An explicit pack must contain every required message and matching named parameters for every enabled locale; startup rejects partial packs instead of silently mixing languages. Signed offering notices remain separate immutable artifacts.

Set `PRESENTATION_FILE` to a new file in your private working directory, for example `PRESENTATION_FILE="$PWD/presentation.json"`. Create a private, non-overwriting pack with oc presentation init "$PRESENTATION_FILE" en,fr en; validate it with oc presentation validate "$PRESENTATION_FILE". Shipped catalogues are English and French. Additional canonical ICU locale identifiers require complete translated catalogues. Pack size, locale count, messages and substitutions are bounded. Templates substitute plain text once; browser rendering uses textContent, while server HTML escapes rendered text. Protocol identifiers and publisher-authored prose are not automatically translated.

Browser locale selection is local to each origin. Hosted consent uses the frozen signed notice locale and ignores browser preferences. Gateway case creation freezes its configured default when REST or MCP omits locale; an explicit locale survives subsequent requests. Legacy direct consent protocol requests that omit locale retain their English interpretation. Publication requires a signed notice and purpose labels for every enabled locale. Already signed manifests are never edited in place. The shipped notice-base@2 adds French; production translations still require the later DPO approval gate.

## Normalization contracts

formats.phone_region is optional: national phone entry requires an explicit region and shared libphonenumber metadata; canonical E.164 is accepted without country assumptions. Hosted human confirmation uses this normalizer before comparing the existing contact commitment. It cannot change the bound contact or reset attempt limits.

formats.address_normalizer selects address_v2: Unicode NFC, Unicode whitespace collapse, lowercase, then NFC. Inputs and results are bounded to 4096 bytes; empty values and non-whitespace controls are refused. This is a deterministic comparison representation, not postal deliverability validation.

formats.account_ref explicitly defines minimum/maximum length, an ASCII alphabet, preserve/upper/lower case, and removable separators. Leading zeroes are preserved. The default is case-preserving with no implicit separator removal. Consumers must provide canonical secondary values; Gateway rejects an inconsistent vault response before sending requests downstream.

oc presentation normalize "$PRESENTATION_FILE" reads one bounded JSON object from stdin, with kind and value, and writes its canonical normalized value. Kinds are e164_v1, email_v1, address_v2 and account_ref_v1. Operators must treat input and output as private data. PostgreSQL 18 UTF8 reference functions in normalizers/postgres.sql use pg_unicode_fast full Unicode case mapping. Shared vectors in catalog/normalizers/vectors.json check Rust/SQL equivalence, including decomposed accents, nonbreaking spaces, Greek case mapping and leading zeroes. Source ingestion must run the shared phone normalizer; SQL does not pretend to replace libphonenumber.

## Exact amounts and dates

Money stays integer minor units through APIs, forms and persisted drafts. Browser JSON parsing preserves integers beyond JavaScript's safe range as BigInt and serializes exact decimal JSON numbers using JSON.rawJSON. Unsupported engines fail closed instead of rounding. Shared server formatting uses the existing ISO currency exponent and ICU locale implementation, including zero- and three-decimal currencies and explicit XTS minor units. New wallets, offering prices, client limits and policy amounts use USD in every country. Locale changes presentation only. Generic ISO formatting remains available for historical records and library conformance; it does not enable country-specific wallets. Browser dates use the selected locale and the viewer's timezone.

Public /ui/locale and /ui/money expose only validated public presentation data. They do not carry customer records, session credentials or keys. Application responses containing private data retain their existing authorization and no-store behavior.
