# Get your first verified answer

Use a Linux x86-64 computer or backend that your organisation controls. A beneficiary uses their own invitation in a browser. They never need these tools.

## Start in the Console

1. Sign in at the Console address supplied by your organisation. Choose your **Consumer** workspace. Under **Settings → Onboarding**, check the organisation and environment and select **Download workspace file**. Save the download where you can find it. If you use a different computer for the Console, transfer the file to your own Linux account through your organisation’s approved private file transfer, such as SFTP. At the terminal prompt, enter the full path on the Linux machine.
2. Select **Copy Linux setup command** for that workspace. Paste it into a terminal on the Linux computer. It checks the kit against the version pinned by your Console before launching it. Keep the printed kit location for your next session. If the command is unavailable, ask your operator to enable a verified setup kit for your environment. [Linux prerequisites](LINUX_INSTALL.md#guided-container-setup)
3. Choose **Try a practice receipt**. A successful run prints **Practice receipt verified** and the answer. This signed example works offline after the tools are prepared and uses no funds. You can repeat it from the kit directory with `./opencheque consumer sample`.

## Request an answer with your workspace

Your organisation needs an enrolled Gateway, permission to buy the offering, a funded wallet, and an accessible beneficiary invitation channel. For the sandbox, use a synthetic subject supplied by your team. Ask the person responsible for your Gateway to provide your **access directory** privately on this computer. It contains the connection address, your application credential, the TLS certificate authority and the public keys approved for checking receipts. Keep it out of email, chat and the Console.

1. From the verified kit directory, run `./opencheque consumer connect`. Select the workspace download and enter the path to the access directory. The helper checks the environment and prints the number of eligible trusted offerings. A zero means the connection works but there is nothing this account can currently buy.
2. Run `./opencheque consumer start`. Choose an offering and a permitted purpose. Enter your application's subject reference at the hidden prompt. Review the purpose and price in USD before confirming. The beneficiary receives the invitation and decides whether to share the answer.
3. Run `./opencheque consumer resume` after the beneficiary responds or after an interruption. It continues the same case, reuses its verification request identifier and checks the signed receipt against the approved publisher and release before printing the answer. Keep the receipt ID and evidence directory displayed by the helper. Protect the Linux account and its backups since those files contain customer information.

If the beneficiary declines or the invitation expires, look at the reported status before opening another case. If the helper says that opening the case or delivering the invitation was interrupted, ask the Gateway administrator to reconcile it. A second case can create a second invitation.

**For the Gateway administrator.** Run `./opencheque consumer prepare-access` on the authorised backend. Select a new private directory and your existing application-token and trusted CA files. The command asks you for the deployed Gateway HTTPS address, Consumer organisation ID, public release-log root, and each approved publisher's ID, public root and admitted release digest. Confirm the roots through the organisation's established trust process. Keep the token and CA paths available to this Linux account. To deploy a Gateway, follow the [Linux service deployment guide](LINUX_SERVICE_BUNDLE.md).

**For production.** Start with the approved setup command from the production Console and the production package, release verification key and fingerprint supplied by your operator. Use your production access directory, approvals and funds. Use a separate Linux account or environment-specific profile. A production request can deliver a real invitation and incur the displayed charge. [Production gates and evidence](GO_LIVE_AND_RECEIPTS.md)
