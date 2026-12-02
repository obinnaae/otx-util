# OpenAI or Claude with a consumer-owned Gateway

This example supports the official OpenAI Python SDK 3.60.0 (Responses API)
and Anthropic Python SDK 2.14.0 (Messages API), using the
Gateway's MCP 2026-07-28 endpoint. It implements a local tool-use loop, so the
Gateway stays on the consumer's private network. It does not require an
internet-accessible Gateway or pass a Gateway credential to either model provider.

The model receives opaque references, public offering metadata, consent status,
enum answers and signed receipts. The application owns the exact allowed job,
case/receipt access and verification idempotency keys. Spending/session caps
remain enforced at Switchboard. Tool calls are sequential and bounded to 128,
48 model turns and 15 minutes; polls are paced. HTTP failures are not silently
retried. An ambiguous failure requires inspecting receipts/status and reusing
the same operation identity, never blindly starting another case.

## Configure the consumer backend

1. Configure the Gateway's delegated consumer IdP mapping and register an AGENT
   client as described in [Agent identity deployment](../../docs/AGENT_DEPLOYMENT.md).
2. Obtain a delegated token through the consumer IdP's authorization flow.
   Project it to an absolute owner-readable file; refresh it outside the agent
   loop when needed. The agent does not receive a login password, MFA code,
   refresh token, Gateway signing key or Exchange client secret.
3. Place the selected provider's API credential in a separate absolute owner-readable
   file. Select an available stable model explicitly through --model. Do not
   put credentials in argv, job JSON, source control or a model prompt.
4. Install the isolated locked environment and run:

~~~sh
python3 -m venv .venv-agents
.venv-agents/bin/pip install --require-hashes -r examples/agents/requirements.lock
.venv-agents/bin/python examples/agents/opencheque_agent.py \
  --provider openai \
  --gateway https://gateway.example.invalid/mcp \
  --ca-file "${OC_GATEWAY_CA:?trusted CA file}" \
  --token-file "${AGENT_TOKEN_FILE:?delegated token file}" \
  --api-key-file "${MODEL_API_KEY_FILE:?provider key file}" \
  --model YOUR_APPROVED_STABLE_MODEL \
  --job "${JOB_FILE:?your job JSON file}"
~~~

Public-CA deployments can omit --ca-file. Files must be inaccessible to group
and other users (for example mode 0600). Configure projected mounts accordingly.
Select --provider claude for Anthropic instead. A raw key file or JSON with a
single api-key, api_key, OPENAI_API_KEY or ANTHROPIC_API_KEY field is accepted.
The IdP token file is reread for each request; refresh it by atomic replacement. Never disable TLS verification.

A job contains only references, with one publisher per check:

~~~json
{
  "job_id": "application-check-001",
  "checks": [
    {
      "subject_ref": "subject-reference",
      "publisher_id": "publisher-reference",
      "offering_ids": ["offering-one", "offering-two", "offering-three"],
      "purpose": "APPROVED_PURPOSE"
    }
  ]
}
~~~

The beneficiary receives an invitation through their vault channel and completes
the hosted page. No contact, invitation URL or code should be supplied to either model.
The example has no browser, shell, filesystem or arbitrary HTTP tool.
Model-requested cases outside the job are refused. The final printed result is
assembled from verified Gateway responses, not model prose. Incomplete/refused
jobs exit unsuccessfully without pretending all requested answers succeeded.
The in-memory case map is process-scoped: a crash requires operator/application
reconciliation before rerunning the job. It is not a durable workflow engine.

## LangGraph and OpenAI Agents SDK

Both framework entry points discover the eight tools on the consumer Gateway over authenticated MCP. They use the same job allowlist, idempotency keys, consent checks and receipt handling as the provider adapters. LangGraph executes model and tool nodes in a bounded graph. The Agents SDK exposes each discovered tool through a FunctionTool. The protected Gateway credential stays in the broker. The beneficiary approves out of band. Framework tracing and provider response storage are disabled.

On a Linux x86_64 runner with CPython 3.14, install the pinned framework environment and choose a framework. The JSON job and protected file formats are the same as in the provider examples above.

```sh
python3 -m venv .venv-frameworks
.venv-frameworks/bin/pip install --require-hashes -r examples/agents/framework-requirements.lock
.venv-frameworks/bin/python examples/agents/frameworks.py langgraph --gateway "$GATEWAY_MCP" --ca-file "$GATEWAY_CA" --token-file "$DELEGATED_TOKEN_FILE" --api-key-file "$MODEL_KEY_FILE" --model "$MODEL" --job "$JOB_FILE"
```

Use `openai-agents` in place of `langgraph` for the Agents SDK.
