# Human consent component

For new integrations, Opencheque hosts the beneficiary journey in a browser or app WebView. See the [hosted consent quickstart](GATEWAY_QUICKSTART.md). The component below supports existing integrations that collect codes in their own interface.

Import mountConsent from @opencheque/gateway/consent and bundle @opencheque/gateway/consent.css with the application. The component has no Gateway credentials, crypto implementation or identity-provider dependency. Serve its module and stylesheet through the application's normal CSP. It uses text nodes for notices/labels, labelled controls and native buttons, with English/French copy and a responsive layout.

    const handle = mountConsent(container, {
      actions: {
        review: () => bff.get("review"),
        request: deselected => bff.post("request", {deselected}),
        selectContact: contact_ref => bff.post("contact", {contact_ref}),
        resolveContact: (kind, value) =>
          bff.post("resolve", {kind, value}).then(x => x.contact_ref),
        approve: code => bff.post("approve", {code}),
        resend: idem => bff.post("resend", {idem}),
        fallback: (contact_ref, idem) =>
          bff.post("fallback", {contact_ref, idem}),
        decline: () => bff.post("decline", {}),
      },
      contacts: authorisedSavedContacts,
      offeringLabels: catalogueLabels,
      initialSendAttempt: savedPendingSend,
      persistSendAttempt: attempt => bff.post("attempt", {attempt}),
      onApproved: () => continueHumanJourney(),
    });

The bff symbol above is your application's authenticated same-origin adapter, not a supplied bypass. Every callback must check the user's ownership of the case, authentication and CSRF protection. Use HttpOnly/Secure/SameSite cookies, reject cross-origin mutation, bound request bodies and do not log contact/code values. Do not accept an arbitrary case ID from the browser and forward it with a shared privileged credential. OIDC authentication is provider-neutral; production may replace the development Keycloak issuer by configuration.

Resolve human-entered contact values into opaque references within the consumer's private vault, scoped to the correct publisher and user. The Gateway contact endpoint verifies the reference and updates only the consent contact; it does not change the subject's original private verification inputs. Saved contacts contain {reference, label}; labels should be masked. The offeringLabels map must come from trusted catalogue metadata. Notices are always server-frozen template text; never compose a new legal notice in browser code.

The component requests initial consent, renders the notice, requires explicit agreement and a six-digit code, and clears fields after completion. Optional choices cannot add offerings to the original case. A server-provided resend deadline prevents early retries. A phone flow offers the uniform free email fallback after the server deadline, without exposing whether the phone matched a record. Resend/fallback share the server's three-send allowance. Withdrawing requires an explicit confirmation.

Persist pending send attempts on the application server before forwarding resend/fallback. initialSendAttempt rehydrates that record after reload; persistSendAttempt updates/clears it. The same idempotency key and fallback contact reference survive ambiguous responses; no automatic resend occurs. If these hooks are omitted, same-page retry remains safe, but the host must handle reload recovery itself. The persisted record contains opaque references and an operation key, never a code or raw address.

Visible pending pages poll review every ten seconds and preserve the user's in-progress inputs when server state is unchanged. Call handle.destroy() when removing the component to clear timers and DOM. Treat terminal approval as permission to continue the application workflow, not evidence that verification succeeded or that money was captured.
