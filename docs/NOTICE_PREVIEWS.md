# Notice previews

Claim Studio and oc notice preview use the same deterministic renderer. Every preview uses synthetic requester/publisher names, a synthetic six-digit code, masked sample inputs and example.invalid links. No contact, secondary input or real code is accepted by the preview API. The template body is plain text; it cannot execute HTML, JavaScript or template expressions.

## Template contract

An optional notice bundle lives in the canonical Offering and therefore changes its signed digest. It contains a versioned id, locale-specific SMS/email/hosted templates, translated purpose labels and explicit SMS variable limits. Have your privacy owner review the supplied template and translations for your offering. DPO may edit notice fields on an existing draft; it cannot change the claim, sector, price or buyer restrictions.

Supported substitutions are consumer, publisher, purpose, offerings, masked_inputs, code, details, withdraw, validity and anti_sharing, delimited with braces. Substitution is one pass: a consumer name containing {code} remains literal text. Unknown variables, unmatched braces and missing required fields are refused. Hosted templates must not contain the code variable. All declared locales must include labels for every offering purpose. Missing selected translations return NOTICE_TRANSLATION_MISSING or NOTICE_PURPOSE_TRANSLATION_MISSING.

SMS must name the consumer, publisher and purpose, include code/validity/anti-sharing text and a full-notice link. Email and hosted text include the offering scope, masked inputs and withdrawal link. Template wording remains an author/DPO responsibility; structural validation does not certify legal adequacy or approve a translation.

## Longest-variable checks

sms_variable_units bounds each dynamic SMS value in encoded GSM septets, or UTF-16 units when the value needs Unicode. GSM extension characters consume two septets. Runtime rendering refuses an overlong value and never truncates an organisation name or purpose. The template lint evaluates both the longest ASCII-value case and the longest Unicode-value case; the full encoded message must fit one GSM-7 segment or at most three UCS-2 segments. Unsupported supplementary-plane characters are refused by the shared SMS encoder. Preview reports the actual encoding/segments and both longest-case segment counts.

The base limits are deliberately explicit. A deployment must review them against its names, translated purpose labels and actual public notice URL; exceeding a bound cannot silently produce more charged segments.
