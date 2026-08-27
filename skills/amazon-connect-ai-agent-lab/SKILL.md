---
name: amazon-connect-ai-agent-lab
description: Build, extend, operate, or learn from the Amazon Connect AI Agents Lab pattern for Q in Connect trace inspection, scripted chat/voice testing, batch variation runs, Lex/Q test setup, Contact Lens transcript hydration, automated evaluation forms, and IAM permission diagnosis. Use for AI-agent engineering labs and evaluation harnesses; not for general Q knowledge-base administration or production agent-workspace UI.
---

# Amazon Connect AI Agents Lab

Use the lab as a source-backed engineering harness, not as proof that every
listed permission or Q feature is implemented.

## Read the relevant evidence

- Read [the AI Agents Lab field guide](../../references/repositories/ai-agents-lab-field-guide.md)
  for actual constructed commands, OIDC/SSO, trace resolution, raw chat and Chime
  harnesses, Lex/Q/flow setup, S3 transcript parsing, evaluations, and batch
  invariants.
- Read [execution planes and authentication](../../references/repositories/execution-planes-and-authentication.md)
  before exposing AWS credentials or mixing Connect, Participant, Q, and Chime
  clients.
- Read [version drift, gaps, and testing](../../references/repositories/version-drift-gaps-and-testing.md)
  for implementation gaps and validation limits.
- Use the generated [AWS source map](references/source-map.md) for current AI
  Agents, Contact Lens, and evaluation service behavior. Repository evidence is
  frozen at `ai-agents-lab-amazon-connect@003610e50859`.

Use `$amazon-connect-ai-agents` for broader product setup and
`$amazon-connect-conversational-analytics` for general Contact Lens work.

## Define the lab boundary

Resolve account, Identity Center region/start URL, permission-set role, target
Connect account/Region/instance, assistant, AI agent and version, prompt and
version, test flow, channel, evaluation forms, Bedrock/Polly models, concurrency,
cost/time limits, and customer-data policy.

The lab is a browser SPA holding temporary role credentials. For a production or
multi-user derivative, explicitly decide whether direct browser AWS access is
acceptable; otherwise move control-plane calls behind an authenticated backend.

## Authentication and workspace selection

- Use Authorization Code + PKCE, validate `state`, retain verifier only through
  callback, and clear token/role credentials on logout or expiry.
- Distinguish Identity Center OIDC access token from temporary AWS role
  credentials. The former lists accounts/roles; the latter signs service calls.
- Recreate clients after account, role, Region, or credential change.
- Persist workspace identity as account + Region + instance ID + assistant ID,
  never alias/name alone.
- Apply strict CSP and dependency control because browser scripts can access AWS
  credentials.

## Inspect traces reproducibly

1. Search/select the contact and call `DescribeContact`.
2. Obtain `Contact.WisdomInfo.SessionArn` and AI-agent metadata.
3. Parse/validate assistant/session identity.
4. Paginate `ListSpans` with an abort signal and a page cap.
5. Normalize timestamps and build the parent/child tree by span ID.
6. Preserve orphan/invalid spans with diagnostics instead of dropping them.
7. Resolve agent and prompt versions so exported evidence is reproducible.

Map model, token/cache counts, time-to-first-token, finish reasons, messages,
system instructions, prompt identity, and tool arguments/results. These fields
may contain customer content or secrets; default exports to redacted metadata.

Do not claim real-time Contact Lens or `SearchSessions`: those operations are
named in registry/documentation but not constructed in the source snapshot.

## Select a test mode

### Manual chat

Use `StartChatContact`, `CreateParticipantConnection`, the returned WebSocket and
connection token, `SendMessage`, and `DisconnectParticipant`. Implement an
explicit state machine and capture contact ID, transcript, per-turn latency, and
termination reason.

### Scripted/batch chat

Validate YAML name/turn/length bounds, retain original plus variations, record
random choices or seed, bound 1–1000 runs and concurrency 1–50, allow graceful
stop, and preserve partial results. Stable client tokens/reconciliation prevent
ambiguous retries from creating duplicate contacts.

### Voice

Use `StartWebRTCContact` then Chime meeting/attendee configuration. Register
observers before start, bind audio, handle permission/device errors, enforce a
start timeout, and perform deterministic teardown. Polly and synthetic/silent
input are test modes, not proof of normal customer microphone behavior. Silence
detection needs a maximum response deadline.

### Variation generation

Treat Bedrock output as untrusted structured data. Validate, deduplicate, cap,
retain the original, and record model ID, temperature, prompt version, and cost
metadata.

## Provision the test path safely

The repository imperatively creates/reuses a Lex bot, locale, built-in Q intent,
build, version, alias, tags, Connect bot association, and contact flow. Before
mutation, show a plan keyed by stable IDs/tags. Preserve unowned resources,
poll build/readback states with deadlines, and require explicit authority before
publishing or updating an existing flow/alias.

Record which steps created, reused, updated, or failed so the run is resumable.
Do not interpret a local flow template as deployed state.

## Hydrate transcripts and evaluate

The lab implements post-contact Contact Lens JSON from S3. Derive bucket/channel/
date candidates from `DescribeContact`, try exact key then bounded prefix search,
exclude the unintended redacted variant according to policy, parse the
`Transcript` array, accept `ParticipantRole`/legacy `ParticipantId`, skip events,
and sort by absolute time or offset.

Return `awaiting_analysis` for eventual S3 delay and poll with a deadline. Do not
describe this as real-time segment analysis.

For evaluations, create/tag/activate the form, start evaluation, poll/describe,
and persist evaluation ID, form ID/version, transcript source, score, per-question
answer/score/justification, model/agent/prompt versions, and timestamps. The
lab's pass thresholds are UI conventions, not universal service semantics.

## Permission diagnosis

The lab converts assumed-role ARN to the underlying role and calls
`SimulatePrincipalPolicy` in batches of 50. Report simulation separately from a
live request: SCPs, boundaries, session/resource/KMS policies and conditions can
still deny access. A permission registry entry does not prove implemented code.

## Privacy, cost, and observability

Never log/export role credentials, OIDC/Participant/Chime tokens, prompt/message/
tool content, transcript, audio, S3 presigned data, or evaluation justification
without explicit governed intent. Log IDs/versions, operation, request ID,
latency, token counts, retry, state, and redacted outcome.

Bound contacts, Bedrock calls/tokens, Polly characters, concurrency, wall time,
and retry budget. A “Stop all” action must halt new work, clean active sessions,
and retain completed/failed partial results.

## Validation and deliverables

Test PKCE/state/expiry, account-role switching, pagination/abort/orphan spans,
script validation, deterministic batch stop, throttling, raw chat reconnect,
voice devices/timeout/teardown, setup idempotency and partial failure, S3
eventual consistency/schema variants, evaluation polling/failure, IAM simulation
limits, and redacted export.

Return exact target/version inputs, least-privilege actions by feature, runnable
workflow code, state/cost/cleanup limits, result/export schema, privacy controls,
and evidence separated into unit/browser/AWS sandbox levels.
