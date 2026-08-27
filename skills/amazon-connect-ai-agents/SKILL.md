---
name: amazon-connect-ai-agents
description: Design, configure, version, test, secure, and observe Amazon Connect AI agents and Amazon Q in Connect. Use for agent assist, orchestration, self-service, manual search, email and case assistance, prompts, guardrails, knowledge bases, MCP tools, session overrides, traces, metrics, and production rollout.
---

# Build Amazon Connect AI agents

Read [the AI-agent field guide](references/ai-agent-field-guide.md) before composing resources or commands. Route exact AWS details through [the source map](references/source-map.md).

## Choose the use case first

The bundled guide describes system agents for Orchestration, Answer Recommendation, Manual Search, Self Service, Email Response, Email Overview, Email Generative Answer, Note Taking, Agent Assistance, and Case Summarization. Prompt slots, locale support, knowledge behavior, tools, and runtime differ by type; never treat them as one generic chatbot.

For every use case define:

- audience and channel, acceptable actions, handoff path, supported languages, latency and availability target;
- authoritative knowledge sources, freshness, content tags, access control, citations, and abstention behavior;
- tools, input/output schema, authentication, idempotency, timeouts, side effects, confirmation, and compensation;
- prompt variables, injection boundaries, guardrail, PII policy, human review, and evaluation corpus;
- session segmentation, version pinning, rollout cohort, rollback version, traces, metrics, and cost limits.

## Lifecycle

1. Create and test knowledge-base associations and retrieval configuration.
2. Author the smallest prompt override required. Unspecified prompt slots continue to use system behavior.
3. Publish immutable prompt versions; reference version-qualified IDs.
4. Create an AI agent draft with the correct type, prompt slots, optional knowledge association settings, tools, locale, and one guardrail.
5. Publish an immutable AI-agent version.
6. Assign it at the assistant level or override it for a specific session. Precedence is session configuration, then assistant default, then system default.
7. Exercise normal, ambiguous, adversarial, stale-knowledge, tool-error, timeout, and escalation cases.
8. Roll out by explicit cohort and retain the previous qualified version for rollback.
9. Observe `ListSpans`, CloudWatch, metrics, data-lake records, customer outcomes, and tool-side audit trails.

## Tool and MCP safety

- Treat model output as untrusted input to a typed tool adapter.
- Separate read tools from consequential write tools; require explicit confirmation and reauthorization for writes.
- Do not expose arbitrary HTTP, SQL, shell, or unrestricted Lambda dispatch.
- Validate tenant, customer, contact, resource, and entitlement server-side instead of trusting prompt context.
- Bound output size and redact credentials, tokens, PII, and hidden system instructions from logs.
- For MCP through Bedrock AgentCore, validate the current gateway constraints, OIDC discovery URL, allowed audiences, tool schemas, IAM role, timeout, and network path. The bundled snapshot describes one Connect instance per gateway and one MCP server per gateway; refresh this live.

## Debug order

For orchestrator agents start with `ListSpans`, correlate session/contact/tool invocation IDs, then inspect CloudWatch and the tool backend. Distinguish retrieval failure, prompt behavior, model refusal, guardrail intervention, tool selection, tool authorization, downstream error, response parsing, and UI delivery. Do not infer model reasoning from the final answer alone.

## Output

Return a versioned resource graph, agent-type configuration, prompt/tool contracts, IAM and data boundaries, evaluation cases with expected outcomes, rollout/rollback procedure, and observability queries. Mark model IDs, quotas, Regions, locale support, pricing, and preview/GA status for live verification.

## References

- [AI-agent field guide and examples](references/ai-agent-field-guide.md)
- [AWS page ownership for this skill](references/source-map.md)
- [Complete Administrator Guide snapshot](../../references/aws-docs/administrator-guide/amazon-connect-administrator-guide.md)
