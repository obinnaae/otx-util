# Named programs

A program is an immutable Opencheque-signed definition of up to three claim
interfaces under one purpose. Each item has an identifier, a SemVer range and
a required/optional flag. A publisher runs it when its admitted offerings satisfy
the required items. One call always names one publisher.

## Publish through governance

A fresh MFA/CSRF-protected governance session posts:

~~~http
POST /v1/governance/programs/utility-trust-v1
~~~

~~~json
{
  "publisher_id": "chosen-publisher",
  "document": {
    "id": "utility-trust-v1",
    "name": "Utility trust",
    "purpose": "KYC_ADDRESS_VERIFICATION",
    "items": [
      {"id": "occupancy", "claim": "UtilityOccupancyV1", "version": "^1", "required": true}
    ]
  }
}
~~~

Publication must resolve to an admitted sandbox publisher and a nonempty consent
media intersection. Consumer and publisher tenant roles do not grant Opencheque
governance authority. The Switchboard signs the definition with its configured
control-plane signing key using oc-core and oc-program+jwt; the immutable registry
and audit record retain that exact signature. Reusing an identifier is refused.
Use a new versioned identifier for a changed definition. Production remains locked.

Definitions name claim interfaces, never a collection of publisher routes.
If multiple offerings match an item, resolution fails until the caller specifies
the intended offering in offering_ids (or the publishing operator in offerings).
There is no hidden cheapest-provider choice or cross-publisher fan-out.

## Discover and call through REST or MCP

GET /v1/catalog/programs exposes the signed definitions at the Switchboard.
The Gateway's existing list_offerings REST/MCP response also includes programs.
The Gateway verifies their signatures when resolving a call.

~~~json
{
  "subject_ref": "existing-private-reference",
  "publisher_id": "chosen-publisher",
  "program_ids": ["utility-trust-v1"],
  "purpose": "KYC_ADDRESS_VERIFICATION"
}
~~~

POST this to /v1/cases, or pass the same arguments to MCP open_case.
Existing direct offering_ids calls keep working. One case may combine up to
three programs and direct offerings, with at most three distinct answers in total.
The response selection lists the resolved offerings and which are optional.
An item required by any selected program cannot be demoted by another program
or by optional_offering_ids.

The consumer or beneficiary can deselect optional items during the existing
consent flow. The remaining scope determines the strictest consent level,
eligibility floors, shortest validity and intersection of delivery media.
Deselected items are absent from the signed ticket, receipts and charges.
A missing required item, incompatible version, ambiguity or empty media
intersection returns PROGRAM_UNAVAILABLE_AT_PUBLISHER before consent.

Use request_consent and verify_program with the same idempotency key rules as
direct batches. A single program uses the existing ticket program_id field;
multiple definitions use program_ids. Both are committed by the Gateway
signature and the sealed request's ticket binding. The Switchboard revalidates
required items against the actual ticket before reserving funds. Each node
evaluates only its own selected offerings and returns one receipt per answer.
Unavailable answers remain uncaptured; successful siblings are charged normally.
Program definitions supply no composite score or additional beneficiary fields.

Version constraints exclude prereleases unless explicitly requested. [Sector programs and adoption](SECTOR_PROGRAMS.md)
