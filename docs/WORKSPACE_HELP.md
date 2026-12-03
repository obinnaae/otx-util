# Workspace help

Open **Help** at the top right to search by task or field. The **Help** link beside a form opens its guide and lists the controls currently on that form. Use **Close** or **Escape** to return to your work. Opening help preserves your entries.

Options depend on the account type, role, environment and current state. Check the selected organisation and environment before acting. When a revision conflict is reported, review the latest saved version before resubmitting.

- [Getting started](#getting-started)
- [Publishing answers](#publishing-answers)
- [Consuming answers](#consuming-answers)
- [Programs, reporting and oversight](#programs-reporting-and-oversight)
- [Field and action reference](#field-and-action-reference)

## Getting started

### Workspace navigation

Choose the organisation and account type first. The badge identifies the environment. Open a task card or use the side menu. On a narrow screen use the destination selector. Your roles determine which tasks appear.

### Sign-in and workspace access

Sign in with your verified work email and complete multi-factor authentication. If a workspace is unavailable, check the selected account and ask an organisation administrator to confirm your membership.

### Create an organisation

Enter the organisation name, first account type and country. Use a company domain you can verify. Request the email code, then enter its six digits using the same signed-in account.

### Accept an invitation

Sign in with the verified address on the invitation. Confirm the organisation before accepting. If a different address is signed in, use the account switch link.

### Organisation details

Check the organisation name and verified domain before working with keys, agreements or credentials. Switch accounts from the workspace menu if these belong to another organisation.

### Account activation and switching

Open workspace switches to an existing account. Activate adds the displayed account type to this organisation. Check your role in that account before inviting people or setting up integrations.

### Workspace setup

Follow each step under Settings → Onboarding. Download the workspace file for the displayed account and environment. Use the copied Linux setup command on the machine that will run the Node or Gateway. The release fingerprint identifies the software distributor’s key.

### Prove domain ownership

Request the DNS challenge. At your DNS provider, create the displayed record with its exact name, type and value. Verify after DNS propagation and before the displayed expiry. Request a new challenge if it expired.

### Business verification

Use the organisation’s registered details. Supply the requested document type and review the status after submission. For sandbox exercises use the sample where the form offers it.

### Review agreements

Open the applicable version and review the full text before accepting with an authorised account. Check the recorded version and acceptance status when returning to onboarding.

### Verify the organisation signing key

Publish the public key document at the exact HTTPS path on your verified domain and publish its fingerprint in the specified DNS TXT record. Verify the key here. A connection error calls for checking HTTPS, TLS and firewall access; a mismatch calls for comparing the document and TXT record.

### Enrol a Node

Start the publisher setup on the machine that will host the Node. Use an enrolment token during its validity period, then check registration and Node health in the workspace.

### Users, invitations and roles

Invite someone using the email they will sign in with. Select the roles needed for this workspace. Review the organisation and roles before sending the invitation or saving changes. Refresh lists pending invitations and current memberships.

### Profile and permissions

Check your sign-in identifier and workspace roles. Refresh access after an administrator changes your membership. If a task is missing, confirm the account type and ask an administrator to check the assigned role.

### Notifications and webhooks

Enter your HTTPS receiving endpoint, add it, then send a test event. Verify its signature at the receiver. Use delivery history to distinguish an unreachable endpoint from an HTTP rejection. Store any newly issued secret in your secret manager.

### Tasks needing attention

Open a listed task to see the affected account, current state and next action. Tasks and counts are scoped to your roles and the selected workspace.

## Publishing answers

### Plan the data connection

Contact system is where the Node can resolve a beneficiary contact. Fact system is where it reads the fields for the check. Choose each independently, then choose the hosting model. Read the support note under each selection for native ODBC, driver validation or HTTPS. Save the plan before configuring a data source.

### Publisher Node health

Refresh after enrolling or updating the Node. Check registration, connectivity and the latest canary status before making an offering discoverable. Investigate a failing source or mapping on the publisher machine.

### Publisher consent delivery

Use the HTTPS address of your enrolled Node and the delivery credential issued for that Node. Read delivery activity to inspect the result. An offering that uses SMS needs a valid delivery test and email fallback.

### Author and publish an offering

Start with a reference template or load a saved draft. Review the price, permitted purposes, consent, beneficiary notices, outputs and rules. Lint the structure, analyze possible answers and simulate synthetic examples. Save, check the sandbox policy, review approved terms and sign the approved version before publication.

### Offering purposes and sector policy

Permitted purposes defines why buyers may request this answer. The publisher’s country policy and the offering’s sector narrow the vocabulary. For a Utility residential address check, choose KYC_ADDRESS_VERIFICATION if allowed. Remove conflicting selections from older drafts and save again. Use Ctrl or Command to change individual selections in a multiple-choice list.

### Offering consent settings

Select Beneficiary code for a one-time code, or Two designated approvers when your policy permits a lawful basis. Resolve consent policy fills in inherited values for this draft. Review them before saving. Phone delivery for beneficiary codes requires a tested route and email fallback.

### What the beneficiary sees

For each language, enter a short check name and explain exactly what the requester will learn. Keep the placeholders in the versioned SMS and email templates. Preview every language and review the rendered text before signing.

### Rules, outputs and test vectors

Declare input columns and the possible values of each output. Each CEL condition maps to declared output values. Supply the ordinary negative answer and synthetic examples for positive, negative and boundary cases. Analyze reachable outputs and compare the simulation with the expected answer.

### Sign and publish

Review the approved version. Download its signing request, sign it with your organisation’s configured signer, then select the signed manifest and publish. Refresh publication status and check the Node canary before expecting discovery.

### Policy changes

Refresh to see policy notices affecting your offerings. Review the changed requirement and its effective date, then open the affected offering to prepare a compliant revision.

### Program coverage

Choose a completed UTC month. Refresh to see which program requirements your published offerings cover. Check the claim interface and version when an offering does not match.

### Publisher production readiness

Open each incomplete gate to see the required evidence and responsible role. Select the published offering being assessed. Recheck the list after completing a task. Sandbox publication and production approval are separate steps.

### Publisher payout setup

Open the payment provider setup for your organisation and complete its verification. Return here and check account verification to see whether payouts are enabled.

### Royalty history

Review publisher earnings and payout records for the displayed account. Use the settlement reference and billing period when reconciling a payment.

## Consuming answers

### Declare consumer purposes

Select the purposes for which your organisation will request answers and save the declaration. A request must also use a purpose permitted by its offering and applicable policy. Declaring a purpose alone does not grant access.

### Gateway clients and credentials

Name the integration, use its Gateway public signing key and set spending limits in the displayed currency. After creation, securely store the issued secret. Rotating a secret requires updating the integration. Revoking a client ends its access.

### Hosted beneficiary consent

Direct the beneficiary to the consent session for their request. They review the requester, purpose and answers before approving. For sandbox testing, use the sandbox inbox and synthetic contacts.

### Choose your provider

Select your country, then choose the company that holds the relevant account. Check the selection before continuing. Availability depends on the country and request.

### Respond to a consent request

Read the requester, purpose, publisher and requested check. Review what the requester will learn. Only approve a request you recognise and intend to authorise. Use the supplied details or withdrawal link when you need to review the request later.

### Sandbox beneficiary inbox

Select the sandbox organisation. Refresh to see new test messages, then open the consent link for the request you initiated. Use older messages to page back. Test codes and links belong to the beneficiary session.

### Bank transfer instructions

Enter the amount in the displayed currency and request transfer instructions. Use the exact reference when arranging the transfer. Check the wallet transaction history for the posted credit.

### Card checkout

Enter the amount and open checkout. Complete payment at the provider, then return to the wallet and verify the posted balance before starting another payment.

### Wallet, limits and transactions

Check the environment and currency first. Sandbox credits fund test requests. Organisation and client caps limit spending; an alert threshold only triggers a notification. Review reservations for amounts held and transactions for posted charges.

### Consumer production readiness

Review domain, agreements, declared purposes, wallet, Gateway key and scenario results. Open an incomplete task to identify the next step or its owner. Production checks require evidence for the production account.

### Designated approvers and private programs

Use an existing member’s sign-in identifier to designate an approver. For a private program, set a versioned identifier, name, publisher and declared purpose. For each item, specify its claim interface, compatible versions and whether it is required before publishing.

## Programs, reporting and oversight

### Claim catalogue

Open a claim to inspect its interface, version and required publisher view. Match those identifiers to an offering or program when configuring a request.

### Programs and brand claims

Browse a program and inspect its requirements before subscribing. A brand claim needs the public brand name, identifier, country and domain you can prove. Follow the verification instructions before relying on a brand association.

### Usage reports

Set the reporting period in days. Narrow results with an offering, program, client, actor type or sponsor identifier. Run the report before downloading the CSV so the export matches your filters.

### Monthly statements

Select the billing month and run the report. Check the organisation, period and currency before using a statement for reconciliation. Use the displayed download actions for available formats.

### Disputes and supporting evidence

Start from the relevant transaction or receipt. Review its identifier, describe the discrepancy and supply only the evidence requested. Refresh the dispute to see its current state and available actions.

### Organisation audit trail

Load the audit trail to review recorded organisation actions. Compare the actor, time and action when investigating a change. The displayed history depends on your permissions.

### Request audit

Refresh to retrieve request activity. Use Load more for earlier records. Use the request identifier when correlating entries with your own records.

### Publisher consent log

Use the authorised log credential on the publisher Node. Narrow the time range and select a search field and matching value. Search, then load more for the next page. Keep credentials and beneficiary identifiers on the authorised machine.

### Administration and reviews

Check the selected queue, organisation, item and current revision. Inspect the evidence and any required reference before approving, rejecting or applying a change. Refresh after a decision to see the recorded state.

### Configuration and governance

Read the active version before editing. Check scope, effective dates and the fields changed. Use the review or validation controls offered for this configuration. If the revision has changed, reload the current version and review your edits again.

## Field and action reference

Use the control’s displayed units, range and file type. Your Console includes the active sector policy, current control availability and any validation guidance provided by the form.

**Activate Consumer account**

Activate this account type for the current organisation. Review the account type and your permissions before continuing.

**Activate Publisher account**

Activate this account type for the current organisation. Review the account type and your permissions before continuing.

**Active users**

Use the member’s verified email and review the selected roles. Saving roles changes what that member can do in this account.

**Actor type**

Choose the category that matches the actor or integration you are configuring or filtering.

**Add an item**

Specify the program purpose and each required claim interface and version. Review the full item list before publishing this program.

**Add free sandbox credits**

Add or inspect test funds in the sandbox wallet. Confirm the environment badge and review the resulting balance.

**Add rule**

Change the ordered list of rules in this draft. After adding or removing one, rerun lint, analysis and simulation.

**Add webhook**

Register the HTTPS receiver, then use delivery history to review attempts and responses for that endpoint.

**Admin**

Select to grant this workspace role to the member. Clearing it removes the role when you save. Review the full set before applying changes.

**Agent consent sessions per UTC day**

Review the scope and time period of each limit. A client limit applies to one integration; an organisation limit applies across the account. Save and reload to confirm changes.

**Allow a sponsored agent to request review**

Enable only if the offering permits an authorised sponsored agent to initiate this review.

**Amount**

Enter the amount to fund in the displayed currency. Use the precision shown and check it before requesting payment or transfer instructions.

**Analyst**

Select to grant this workspace role to the member. Clearing it removes the role when you save. Review the full set before applying changes.

**Analyze reachable outputs**

Determine which answers the rules can produce. Review unreachable rules and the required information budget.

**API client ID**

Use the exact identifier from the corresponding offering, program, client, publisher, sponsor or receipt. Preserve punctuation and case.

**Approval validity seconds (0 inherits)**

Enter the approval lifetime in seconds. Zero uses the policy default.

**Assigned role**

Choose the permissions the invited person needs in this account. The organisation administrator can review membership after acceptance.

**Attach sample PDF**

Attach the supplied synthetic evidence for this sandbox exercise. Review the displayed document status before submitting the business check.

**Authorization method**

Choose beneficiary approval or the authorised dual-control workflow. The policy can require beneficiary approval for this purpose.

**Available-balance threshold**

Enter the available balance that should trigger the notification, in the wallet’s currency.

**Billing month**

Choose the calendar month for the statement in the format shown.

**Brand domain**

Use the public identity, country and domain of the brand you are authorised to represent. Follow the ownership verification shown.

**Brand ID**

Use the public identity, country and domain of the brand you are authorised to represent. Follow the ownership verification shown.

**Browse programs**

Review a program’s requirements and eligibility before submitting a request. Check its recorded status afterwards.

**Business category**

Choose the category that describes the organisation being verified. Match it to the evidence you submit.

**Business privacy contact email**

Enter the monitored address for your organisation’s privacy contact.

**CEL predicate**

Enter the condition for this rule using the declared record columns and parameters. Run lint and simulation after editing.

**Check account verification**

Complete the linked provider’s account verification, then return here to check its recorded status.

**Check name**

Use a short beneficiary-facing label, for example Residential occupancy check.

**Check production publication**

Review the approved revision and its publication state for the selected environment. Production requires its own approval and readiness checks.

**Check sandbox policy**

Assess the saved draft against sandbox policy. Review each reason before exporting an approved revision.

**Claim a brand**

Use the public identity, country and domain of the brand you are authorised to represent. Follow the ownership verification shown.

**Claim ID and version**

Use the claim interface and version from the catalogue that describe the answer you will publish.

**Claim interface**

Choose or enter the published identifier and version for the item requested. Use the catalogue to check a claim interface before adding it to a program.

**Client name**

Use a name that identifies the application and environment for the people who will rotate its credentials.

**Client type**

Choose the category that matches the actor or integration you are configuring or filtering.

**Compatible version range**

Specify the accepted versions of the claim interface so compatible offerings can match.

**Completed month (UTC)**

Choose a month that has ended in UTC so coverage can be calculated for the entire month.

**Compliance**

Select to grant this workspace role to the member. Clearing it removes the role when you save. Review the full set before applying changes.

**Configure this claim as an offering**

Enable commercial terms when you want buyers to discover and purchase this answer.

**Consent delivery preference**

Choose the delivery order for approvals. SMS requires email fallback and a verified delivery binding.

**Consumer class**

Choose the category that matches the actor or integration you are configuring or filtering.

**Consumer price**

Enter the amount the consumer pays per answer, in the displayed currency. Preview the price split before saving.

**Contact system**

Choose where the publisher locates the beneficiary’s contact details for consent delivery.

**Copy fingerprint**

Copy the release-signing fingerprint for the displayed environment to verify the software distribution during setup.

**Copy Linux setup command**

Use the file and command for the same organisation, account type and environment. Run setup on the machine hosting the Node or Gateway.

**Country code**

Choose the registered country of the organisation or brand named on this form.

**Create a private program**

Specify the program purpose and each required claim interface and version. Review the full item list before publishing this program.

**Create checkout**

Review the amount and currency, then follow the provider checkout or bank transfer details. Check wallet history before repeating a payment.

**Create node enrolment token**

Create a short-lived token for the intended publisher Node. Enter it in that Node’s setup and check registration before it expires.

**Create sandbox client**

Create a credential for this sandbox integration using its Gateway public key and configured limits. Store any issued secret immediately.

**CREDIT_UNDERWRITING_AFFORDABILITY**

Choose the actual reason for the request. It must agree with the consumer declaration, offering and applicable policy.

**Daily organisation cap**

Set the combined spending limit for this organisation for the stated period, in the displayed currency.

**Daily spend cap**

Set the spending limit for this individual client and the indicated period. Organisation limits still apply.

**Data engineer**

Select to grant this workspace role to the member. Clearing it removes the role when you save. Review the full set before applying changes.

**Declared output enums**

List each output and its allowed values in JSON. Every rule result and the negative answer must use declared values.

**Declared purpose**

Choose the actual reason for the request. It must agree with the consumer declaration, offering and applicable policy.

**Designate approver**

Review the member’s identifier before assigning or removing approval responsibility. Refresh the designated list after changing it.

**Designated approvers**

Review the member’s identifier before assigning or removing approval responsibility. Refresh the designated list after changing it.

**Developer**

Select to grant this workspace role to the member. Clearing it removes the role when you save. Review the full set before applying changes.

**Display name (optional)**

Enter a recognisable name for the invitation, or leave this field blank.

**Document type**

Choose the kind of evidence you intend to attach. Check that the document belongs to this organisation.

**Download CSV**

Apply your period and filters, then review the report or download its rows for reconciliation.

**Download setup file**

Use the file and command for the same organisation, account type and environment. Run setup on the machine hosting the Node or Gateway.

**Download signing challenge**

Download the challenge for the entered Gateway public key. Use the matching Gateway signing key to produce the signed proof file.

**Download signing request**

Download the request for this approved version and send it to your configured organisation signer.

**Download workspace file**

Use the file and command for the same organisation, account type and environment. Run setup on the machine hosting the Node or Gateway.

**Dpo**

Select to grant this workspace role to the member. Clearing it removes the role when you save. Review the full set before applying changes.

**Draft offering ID**

Use a stable identifier. Loading an existing draft preserves its revision. Changing the identifier addresses a different offering.

**Edit roles**

Use the member’s verified email and review the selected roles. Saving roles changes what that member can do in this account.

**Enum output**

Enter the output object returned when this rule matches. Use only declared names and enum values.

**Export approved offering**

Review the approved revision and its publication state for the selected environment. Production requires its own approval and readiness checks.

**Fact system**

Choose the source that supplies the record fields evaluated by the offering’s rules.

**Finance**

Select to grant this workspace role to the member. Clearing it removes the role when you save. Review the full set before applying changes.

**FRAUD_INVESTIGATION_LAWFUL_BASIS**

Choose the actual reason for the request. It must agree with the consumer declaration, offering and applicable policy.

**Gateway public signing key**

Paste the public signing key from your Gateway setup. Keep its private key with the Gateway.

**Get DNS challenge**

Generate a time-limited record for the organisation domain. Copy its type, name and value to your DNS provider and verify before it expires.

**Get transfer instructions**

Review the amount and currency, then follow the provider checkout or bank transfer details. Check wallet history before repeating a payment.

**Hide secret**

Hide the displayed credential after storing it securely. Hiding it does not rotate the credential.

**Hosting**

Choose how you will run the Node at your organisation.

**In-flight reservations**

Transactions show posted entries. Reservations hold funds for unfinished requests. Low-balance alerts notify the configured recipients at the selected threshold.

**Integer record columns (comma separated)**

List the integer input column names used by the claim. Each name must be unique and present in your source mapping.

**Invitations**

Use the member’s verified email and review the selected roles. Saving roles changes what that member can do in this account.

**Invite a user**

Use the member’s verified email and review the selected roles. Saving roles changes what that member can do in this account.

**ISO currency**

Choose an enabled currency. Read the price field in the units shown next to it.

**KYC_ADDRESS_VERIFICATION**

Choose the actual reason for the request. It must agree with the consumer declaration, offering and applicable policy.

**KYC_ONBOARDING**

Choose the actual reason for the request. It must agree with the consumer declaration, offering and applicable policy.

**LAB_VERIFICATION**

Choose the actual reason for the request. It must agree with the consumer declaration, offering and applicable policy.

**Lawful basis for the declared purpose**

For a dual-control workflow, enter the basis approved for this purpose under the applicable policy.

**Lint claim**

Check the structure of the current claim and correct the reported field or rule before analysis.

**Load more**

Navigate the current result set. Keep the same filters when moving between pages to compare records.

**Load selected draft**

Replace the editor contents with the chosen saved version. Save any changes you need first.

**Low-balance alerts**

Transactions show posted entries. Reservations hold funds for unfinished requests. Low-balance alerts notify the configured recipients at the selected threshold.

**Maximum admissions per offering in 24 hours**

Set a positive whole-number cap for the indicated group over 24 hours. Check the cap with the person responsible for lawful-basis processing.

**Maximum answers per contact and claim family in 24 hours**

Set a positive whole-number cap for the indicated group over 24 hours. Check the cap with the person responsible for lawful-basis processing.

**Maximum age of contact evidence (days)**

Enter 1 to 365 days for a custom history policy. Enhanced requires verification. Standard with a history policy also accepts successful delivery. Leave all three fields blank to use the policy defaults.

**Maximum entropy bits**

Set the information budget for the answers. Analyze reachable outputs to compare them with this budget.

**Minimum consent level**

Choose the inherited level or a stronger permitted level. For beneficiary codes, Standard checks a confirmed contact against one active holder. Enhanced also requires 90 days on file and verification within 365 days.

**Minimum time the contact has been on file (days)**

Leave all three history fields blank to use the policy defaults. Setting any one enables a custom history policy. Minimum contact tenure is then 30 days for Standard or 90 for Enhanced.

**Minimum wait after a SIM swap (hours)**

Applies to telco phone checks. The minimum wait is 72 hours for Standard and 168 hours for Enhanced. Increase it to require a longer wait. Leave all three fields blank to use the policy defaults.

**Monthly client cap**

Set the spending limit for this individual client and the indicated period. Organisation limits still apply.

**Monthly organisation cap**

Set the combined spending limit for this organisation for the stated period, in the displayed currency.

**Named integer parameter sets**

Enter JSON defining the named integer parameter sets referenced by your rules. Start with the template structure.

**New daily cap**

Set the spending limit for this individual client and the indicated period. Organisation limits still apply.

**Next page**

Navigate the current result set. Keep the same filters when moving between pages to compare records.

**Node HTTPS address**

Use the HTTPS address of the enrolled publisher Node whose delivery activity you want to inspect.

**Notice preview locale**

Select the language whose SMS and email you want to read. Check each available language.

**Notify my verified email**

Use the verified address on your signed-in account for notifications.

**Offering ID**

Use the exact identifier from the corresponding offering, program, client, publisher, sponsor or receipt. Preserve punctuation and case.

**Open dispute**

Identify the disputed receipt and explain the specific discrepancy. Review the case details before opening the dispute.

**Ordinary negative output**

Give the declared result for a check that does not match. Use the same structure and enum values as other results.

**Organisation member’s sign-in identifier**

Use the existing member’s sign-in identifier from their profile when assigning approval responsibility.

**Permitted buyer jurisdictions**

Select the jurisdictions where buyers may use these terms. Check the buyer’s jurisdiction before restricting the list.

**Permitted consumer classes**

Choose the types of buyers eligible to use this offering. Check the intended buyer’s registered class.

**Permitted purposes**

Select only uses your organisation can support for this answer. Read the sector-specific list under the field. Remove any older selection flagged there.

**Platform engineer**

Select to grant this workspace role to the member. Clearing it removes the role when you save. Review the full set before applying changes.

**Preview notices**

Read the beneficiary-facing wording in each language. Check placeholders, explanation of outputs and how the beneficiary can respond.

**Preview price split**

Calculate the price breakdown using the current commercial settings before saving them.

**Price display locale**

Choose how to preview the price for a reader. The currency remains the one selected for this offering.

**Product owner**

Select to grant this workspace role to the member. Clearing it removes the role when you save. Review the full set before applying changes.

**Program**

Choose or enter the published identifier and version for the item requested. Use the catalogue to check a claim interface before adding it to a program.

**Program ID**

Use the exact identifier from the corresponding offering, program, client, publisher, sponsor or receipt. Preserve punctuation and case.

**Program name**

Choose or enter the published identifier and version for the item requested. Use the catalogue to check a claim interface before adding it to a program.

**Program request**

Review a program’s requirements and eligibility before submitting a request. Check its recorded status afterwards.

**Public brand name**

Use the public identity, country and domain of the brand you are authorised to represent. Follow the ownership verification shown.

**Publish private program**

Specify the program purpose and each required claim interface and version. Review the full item list before publishing this program.

**Publish signed offering**

Upload the signed manifest for this approved version. Check publication status and the Node canary afterwards.

**Published offering**

Choose or enter the published identifier and version for the item requested. Use the catalogue to check a claim interface before adding it to a program.

**Publisher delivery credential**

Use the credential assigned to this delivery integration. Retrieve it from your organisation’s secret store.

**Publisher identifier**

Use the exact identifier from the corresponding offering, program, client, publisher, sponsor or receipt. Preserve punctuation and case.

**Publisher-signed manifest file**

Select the manifest produced by your organisation’s signer for the reviewed offering revision.

**Purpose**

Choose the actual reason for the request. It must agree with the consumer declaration, offering and applicable policy.

**Read delivery activity**

Read the latest state from the enrolled Node. Match the Node identity and time to the installation you are checking.

**Reason for dispute**

Identify the disputed receipt and explain the specific discrepancy. Review the case details before opening the dispute.

**Receipt reference**

Use the exact identifier from the corresponding offering, program, client, publisher, sponsor or receipt. Preserve punctuation and case.

**Recipient email**

Use the address the invitee will verify and use to sign in. An invitation sent to another address requires a matching sign-in.

**Reference template**

Choose a starting example with the right claim and outputs. Applying it replaces the contents of the editor.

**Refresh**

Read the latest saved state for this view. If you just changed a setting, confirm its recorded status here.

**Refresh access**

Read the latest saved state for this view. If you just changed a setting, confirm its recorded status here.

**Refresh clients**

Read the latest saved state for this view. If you just changed a setting, confirm its recorded status here.

**Refresh drafts**

Find an existing revision by offering identifier. Refresh the list after a save or a change by a colleague.

**Refresh endpoints**

Read the latest saved state for this view. If you just changed a setting, confirm its recorded status here.

**Refresh node status**

Read the latest state from the enrolled Node. Match the Node identity and time to the installation you are checking.

**Refresh policy notices**

Read the latest saved state for this view. If you just changed a setting, confirm its recorded status here.

**Refresh publication status**

Read the latest saved state for this view. If you just changed a setting, confirm its recorded status here.

**Refresh wallet balances**

Read the latest saved state for this view. If you just changed a setting, confirm its recorded status here.

**Registered business name**

Enter the legal name exactly as it appears on the organisation’s registration documents.

**Registration number**

Enter the identifier issued by the business registry in the country shown. Check it against the supporting document.

**Regulator (if applicable)**

If a regulator supervises the organisation, give its name as recorded on your authorisation.

**Regulatory reference (if applicable)**

Use the licence, registration or authorisation reference issued by the regulator listed above.

**Remove designation**

Review the member’s identifier before assigning or removing approval responsibility. Refresh the designated list after changing it.

**Remove last rule**

Change the ordered list of rules in this draft. After adding or removing one, rerun lint, analysis and simulation.

**Report**

Apply your period and filters, then review the report or download its rows for reconciliation.

**Reporting period in days**

Enter how many days of usage to include. Narrow the report with the identifiers you need.

**Required item**

Select this when a matching offering is needed to satisfy the program requirement.

**Resolve consent policy**

Apply the country and sector defaults to blank settings in this draft. Review the approval method, level and validity. For beneficiary codes, also review the delivery channels in the order shown. Save the draft to keep these settings.

**Review approved terms**

Inspect the approved revision, price, purposes and outputs before sending the signing request.

**Review notices by language**

Read the beneficiary-facing wording in each language. Check placeholders, explanation of outputs and how the beneficiary can respond.

**Revoke client**

Ends this client’s access. Verify the client name and environment before confirming.

**Rotate secret**

A rotation changes the integration credential. Store the newly issued secret and update the application using it.

**Sandbox credit amount**

Enter the test balance to add to the sandbox wallet. Check the posted credit in its transaction history.

**Save alert threshold**

Save the balance level that triggers a low-balance notification for this wallet. Review the threshold and currency after saving.

**Save claim draft**

Save the claim definition at its current revision; then review the status in the draft selector.

**Save connection plan**

Save the contact source, fact source and hosting selections for this account. Review the recommendation before installing drivers or configuring HTTPS.

**Save offering draft**

Save the offering and its commercial terms. Passing this step leaves it as a draft for review.

**Save organisation limits**

Review the scope and time period of each limit. A client limit applies to one integration; an organisation limit applies across the account. Save and reload to confirm changes.

**Save purpose declaration**

Record the selected purposes for this consumer account. The offering and transaction policy also apply when requesting an answer.

**Save roles**

Use the member’s verified email and review the selected roles. Saving roles changes what that member can do in this account.

**Saved draft**

Find an existing revision by offering identifier. Refresh the list after a save or a change by a colleague.

**Send invitation**

Check the email, organisation and assigned roles. Sending starts the invitee’s acceptance flow.

**Send test event**

Send a test notification to the selected endpoint, then inspect delivery history for the receiver’s response.

**Set up with payment provider**

Complete the linked provider’s account verification, then return here to check its recorded status.

**Show latest**

Navigate the current result set. Keep the same filters when moving between pages to compare records.

**Signed Gateway proof file**

Select the signed response for the current challenge and the same Gateway key. Download a fresh challenge if the original expired.

**Signed scenario report file**

Use the signed scenario evidence produced for this consumer and environment. Keep the signed report intact when transferring it.

**Simulate vectors**

Run the synthetic examples and compare the returned and expected answers for each vector.

**Spend limits and client controls**

Review the scope and time period of each limit. A client limit applies to one integration; an organisation limit applies across the account. Save and reload to confirm changes.

**Sponsor ID**

Use the exact identifier from the corresponding offering, program, client, publisher, sponsor or receipt. Preserve punctuation and case.

**Submit business checks**

Review the legal details and attached evidence, submit once, then return to this step to check the review status.

**Submit request**

Review a program’s requirements and eligibility before submitting a request. Check its recorded status afterwards.

**Synthetic simulation vectors**

Enter test inputs and expected outputs using the template format. Include ordinary, negative and boundary cases using synthetic values.

**Transactions**

Transactions show posted entries. Reservations hold funds for unfinished requests. Low-balance alerts notify the configured recipients at the selected threshold.

**Update cap**

Review the scope and time period of each limit. A client limit applies to one integration; an organisation limit applies across the account. Save and reload to confirm changes.

**Use base notice template**

Populate the notice editor from the supplied template. Review or preserve any customised notice before replacing it.

**Use reference template**

Start editing the selected example. Review its identifiers, purposes, outputs and notice before saving your own draft.

**Verified organisation domain**

Use the domain associated with this organisation’s ownership proof. Review the domain verification step if it is incorrect.

**Verify and register key**

Submit the signed challenge response and check that the registered key matches this Gateway.

**Verify organisation key**

Fetch the public document from your verified domain and compare the key fingerprint with DNS. If HTTPS fails, check connectivity and TLS. If the fingerprints differ, update the document or DNS record that is stale.

**Verify scenario report**

Validate the uploaded report and check the readiness gate for the recorded result.

**Versioned notice bundle**

Keep a versioned template per language. Preserve placeholders such as {consumer} and {purpose}. Use the preview to see the rendered notice.

**Versioned program identifier**

Choose or enter the published identifier and version for the item requested. Use the catalogue to check a claim interface before adding it to a program.

**View audit trail**

Read the latest saved state for this view. If you just changed a setting, confirm its recorded status here.

**View delivery history**

Register the HTTPS receiver, then use delivery history to review attempts and responses for that endpoint.

**View test funding history**

Add or inspect test funds in the sandbox wallet. Confirm the environment badge and review the resulting balance.

**View the setup command**

Use the file and command for the same organisation, account type and environment. Run setup on the machine hosting the Node or Gateway.

**Webhook URL**

Enter the reachable HTTPS endpoint that accepts event deliveries from the platform.

**What will the requester learn?**

Describe the actual outputs in everyday language, including any score, category or confidence level you return.
