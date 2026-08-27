# AI-agent field guide

## Type and configuration matrix

| Agent type | Core job | Important configuration |
|---|---|---|
| Orchestration | multi-turn coordination and tool invocation | orchestration prompt, tool contracts, confirmation and handoff |
| Answer Recommendation | push intent-based answers to an agent | intent labeling, query reformulation, answer generation |
| Manual Search | answer an agent's explicit search | answer generation and knowledge retrieval |
| Self Service | converse directly with the customer | preprocessing, answer generation or orchestration, escalation |
| Email Response | help compose a customer response | email context, response policy, review/send boundary |
| Email Overview | summarize incoming email | context window, summary schema, PII policy |
| Email Generative Answer | generate an email answer | knowledge, tone, grounding, review requirement |
| Note Taking | derive contact notes | output schema, factuality, storage destination |
| Agent Assistance | assist the human agent | contact context, tool/read boundaries, suggestions |
| Case Summarization | summarize case state | field/related-item scope, chronology, write boundary |

The exact types, prompt slots, models, and locales evolve. Inspect the live API model before automation.

## Version graph

```text
knowledge source -> knowledge base association/configuration
prompt draft -> published prompt version -------------------+
guardrail --------------------------------------------------+--> AI-agent draft
typed tools / AgentCore MCP gateway ------------------------+         |
                                                                    publish
                                                                      v
assistant default <--- published AI-agent version <--- session override
       |                         |                         |
  broad cohort              rollback anchor          narrow cohort
```

Use qualified identifiers such as `AI_AGENT_ID:VERSION`. A draft save is not a production release.

## Representative CLI sequence

The following illustrates the lifecycle; replace placeholders and re-check the current `qconnect` input shapes:

```bash
aws qconnect create-ai-agent \
  --assistant-id "$ASSISTANT_ID" \
  --name support-answer-recommendation \
  --visibility-status PUBLISHED \
  --type ANSWER_RECOMMENDATION \
  --configuration '{
    "answerRecommendationAIAgentConfiguration": {
      "answerGenerationAIPromptId": "PROMPT_ID:VERSION",
      "associationConfigurations": [{
        "associationType": "KNOWLEDGE_BASE",
        "associationId": "ASSOCIATION_ID",
        "associationConfigurationData": {
          "knowledgeBaseAssociationConfigurationData": {
            "overrideKnowledgeBaseSearchType": "HYBRID",
            "maxResults": 5,
            "contentTagFilter": {"tagCondition": {"key": "audience", "value": "support"}}
          }
        }
      }]
    }
  }'

aws qconnect create-ai-agent-version \
  --assistant-id "$ASSISTANT_ID" \
  --ai-agent-id "$AI_AGENT_ID"

aws qconnect update-assistant-ai-agent \
  --assistant-id "$ASSISTANT_ID" \
  --ai-agent-type ANSWER_RECOMMENDATION \
  --configuration '{"aiAgentId":"AI_AGENT_ID:VERSION"}'
```

For a narrow cohort or per-contact selection, update the session instead:

```bash
aws qconnect update-session \
  --assistant-id "$ASSISTANT_ID" \
  --session-id "$SESSION_ID" \
  --ai-agent-configuration '{
    "ANSWER_RECOMMENDATION": {"aiAgentId": "AI_AGENT_ID:VERSION"},
    "MANUAL_SEARCH": {"aiAgentId": "MANUAL_AGENT_ID:VERSION"}
  }'
```

Capture the pre-change assistant/session configuration; rollback is an explicit reassignment to the prior qualified version or system default.

## Retrieval contract

Define:

```yaml
knowledge:
  association_id: ASSOCIATION_ID
  search_type: HYBRID
  max_results: 5
  content_tags:
    audience: support
    locale: en-US
  freshness_slo: 30m
  answer_policy:
    require_grounding: true
    expose_citations: true
    abstain_when_unsupported: true
```

Test access-controlled and stale content, conflicting sources, missing tags, typo/paraphrase retrieval, and a question that must abstain. Retrieval quality and generation quality require separate measurements.

## Tool contract

```json
{
  "name": "lookup_order",
  "description": "Return allowlisted status fields for an authorized order",
  "input": {
    "type": "object",
    "additionalProperties": false,
    "required": ["orderId"],
    "properties": {"orderId": {"type": "string", "pattern": "^[A-Z0-9-]{1,40}$"}}
  },
  "output": {
    "type": "object",
    "additionalProperties": false,
    "required": ["status"],
    "properties": {
      "status": {"enum": ["PROCESSING", "SHIPPED", "DELIVERED", "UNKNOWN"]},
      "estimatedDelivery": {"type": ["string", "null"], "format": "date"}
    }
  },
  "sideEffect": "none",
  "timeoutMs": 2500
}
```

The adapter must derive customer/tenant authorization from the authenticated session, not a model-supplied identifier. Return a stable typed error such as `NOT_AUTHORIZED`, `NOT_FOUND`, `TEMPORARY_FAILURE`, or `CONFIRMATION_REQUIRED`; do not give the model raw stack traces.

For a write tool, add an idempotency key, expected prior state, human-readable confirmation text, maximum amount/scope, audit record, compensation or retry semantics, and a policy that refuses hidden or bulk side effects.

## Prompt discipline

- Put stable policy in the system prompt and mutable business facts in retrieval/tool results.
- Declare variable origin and escaping. Do not interpolate arbitrary customer text into an instruction section.
- Require grounded answers and a defined uncertainty/handoff response.
- Tell the agent which actions are forbidden, but enforce the boundary in the tool adapter and IAM too.
- Keep structured output under a closed schema and test parser failures.
- Version every prompt change with evaluation evidence and a rollback target.

## Evaluation set

Cover at least:

- top intents and representative paraphrases;
- no-answer and out-of-domain requests;
- conflicting/outdated knowledge;
- multilingual/locale boundaries;
- prompt injection in customer text and retrieved documents;
- PII/secrets requests and inappropriate content;
- tool success, invalid argument, unauthorized resource, timeout, duplicate, and partial failure;
- human escalation, cancellation, correction, and conversation-history truncation;
- email/case factuality and preservation of dates, amounts, actors, and uncertainty.

Score task completion, groundedness, citation correctness, safety, escalation quality, latency, tool error rate, cost, containment, and customer/human outcome. Keep deterministic expected invariants even when prose varies.

## Tracing and metrics

Use `ListSpans` first for orchestrator sessions. Correlate assistant, session, contact, AI-agent version, generation, span, tool invocation, and downstream request IDs. Span data reveals orchestration, model interactions, and tool selection; CloudWatch can include full prompts, conversation history, tool configurations, completions, and parsed output, so apply restrictive access, retention, and redaction.

Operational signals include invocation/completion/error counts, tool call and error rates, latency percentiles, handoff/containment, recommendation acceptance, grounding/citation quality, model/agent version, token/cost dimensions, and business outcome. The snapshot also identifies `GetMetricDataV2`, AI-agent data-lake tables, CloudWatch streaming, and an AI-agent dashboard. Verify table refresh timing and metric definitions live.

## Production gate

- immutable prompt and agent versions captured;
- assistant/session precedence and rollback tested;
- knowledge freshness, entitlement, and deletion paths tested;
- every tool schema closed, authorized, idempotent, bounded, and observed;
- adversarial and regression evaluations pass a recorded threshold;
- logs do not expose tokens, PII, hidden instructions, or excessive conversation content;
- alarms and on-call runbook cover model, retrieval, tool, quota, and downstream failures;
- human handoff preserves useful context without leaking private chain-of-thought;
- Regions, quotas, models, locale coverage, pricing, and feature status refreshed live.
