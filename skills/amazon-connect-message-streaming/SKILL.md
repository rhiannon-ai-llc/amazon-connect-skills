---
name: amazon-connect-message-streaming
description: Design, modernize, secure, or troubleshoot Amazon Connect chat message streaming bridges between SNS and external SMS or social messaging channels, including Participant acknowledgment, identity/session mapping, webhook verification, bidirectional delivery, PII handling, retries, and cleanup. Use for chat-message streaming; not for CTR/Kinesis, agent events, EventBridge, data lakes, or outbound campaigns.
---

# Amazon Connect Message Streaming

Build an at-least-once, credential-safe bridge around Connect chat streaming. The
bundled repository is a 2023 starter and must be modernized before production.

## Read the relevant evidence

- Read [the message streaming and IaC field guide](../../references/repositories/message-streaming-iac-field-guide.md)
  for architecture, SDK v3 code, session schema, token refresh, webhook HMAC,
  deduplication, attachment gaps, CDK migration, and readiness checks.
- Read [execution planes and authentication](../../references/repositories/execution-planes-and-authentication.md)
  for the control-plane versus Participant token boundary.
- Read [version drift, gaps, and testing](../../references/repositories/version-drift-gaps-and-testing.md)
  before using any source dependency or security pattern.
- Use the generated [AWS source map](references/source-map.md) for current
  streaming payloads, quotas, and SNS requirements. Repository evidence is
  frozen at `amazon-connect-message-streaming-examples@fb5d659fee5e`.

Use `$amazon-connect-metrics-and-events` for CTR/agent streams and
`$amazon-connect-data-lake` for analytics ingestion.

## Define the bridge contract

Resolve:

1. Tenant, external channel, vendor conversation/user/event identifiers, Region,
   Connect instance/flow, and one standard SNS topic per required visibility path.
2. Which external message/content/event types are supported and the safe fallback
   for unsupported media or interactive content.
3. Session continuation/end rules, maximum age, credential refresh threshold,
   and whether a new contact links to a previous contact.
4. Delivery guarantees, ordering expectations, retry budgets, external rate
   limits, Connect quotas, and poison-message handling.
5. Customer-content classification, redaction, encryption, retention, and
   observability policy.

Do not label this architecture generic “Connect event streaming.” It carries
chat transcript items to SNS.

## Preserve the required start sequence

For a new external conversation:

```text
validate and deduplicate webhook
conditionally reserve/create session mapping
StartChatContact with a stable client token
StartContactStreaming with a stable client token and standard SNS topic
CreateParticipantConnection with ConnectParticipant=true
encrypt/store transient connection state and expiry
SendMessage or connection-acknowledged event
mark session ACTIVE
```

The Participant connection acknowledgment is required when streaming replaces a
customer WebSocket. If a transport failure makes `StartChatContact` ambiguous,
reconcile storage before retrying; never blindly create another contact.

## Model state for concurrency

Use a tenant/channel/vendor composite key plus a contact-ID index. Store status,
version, external and Connect event IDs, token expiry, timestamps, and encrypted
token material. Use conditional writes for creation, token refresh, message
deduplication, and end. TTL must be epoch seconds and use the same attribute name
the table config declares.

Treat Participant/connection tokens as bearer credentials. Encrypt with KMS and
context, restrict decrypt to the inbound sender path, never log them, and remove
them promptly at session end/expiry.

## Verify and normalize inbound events

- Verify signatures over raw bytes before parsing. Follow the provider's current
  algorithm, timestamp, and replay specification; use constant-time digest
  comparison.
- Enforce body/content-type limits and an allowlisted event schema.
- Deduplicate on provider event ID with a conditional record retained beyond the
  retry window.
- Map channel identity and content into a normalized internal envelope.
- Apply PII policy before any debug/content logging, not merely before Connect.
- Bound external downloads by host, redirects, size, time, MIME, malware, and
  decompression controls.

## Validate outbound SNS records

Use subscription filtering for `MessageVisibility` CUSTOMER/ALL, then validate
the payload again in Lambda. Ignore unknown, internal, or unsupported event
types. Correlate transcript item ID to external message ID so retries can
reconcile rather than duplicate. External 4xx and 5xx responses need separate
retry/dead-letter policies.

## Modernize the source

Rebuild on current CDK v2, supported Node LTS, and AWS SDK v3. Correct the source
sample's major gaps:

- CDK v1/SDK v2/Node 14;
- DynamoDB TTL name mismatch and `RemovalPolicy.DESTROY`;
- stored plaintext-equivalent bearer credentials;
- wildcard webhook CORS and incomplete replay/rate controls;
- limited error handling/idempotency and no DLQ/alarms;
- no `StopContactStreaming` or stale-session sweeper;
- broken/unused attachment helper and limited WhatsApp/rich-content mapping;
- debug paths capable of logging customer content or credentials.

Do not describe a dependency bump as modernization unless event idempotency,
credential handling, webhook security, lifecycle cleanup, and tests are fixed.

## IaC and permissions

Grant Connect service principal only the SNS actions it needs on exact topics.
Grant Lambdas exact Connect flow/contact resources where supported, Participant,
DynamoDB table/index, selected secrets, and channel send actions. Add KMS,
log-retention, DLQ, alarm, concurrency, WAF/rate limit, and cleanup resources.

Keep secrets in Secrets Manager and rotate them. Avoid placing optional undefined
values in Lambda environment variables. Treat API Gateway access logs as another
customer-content sink.

## Validation

Test duplicate and out-of-order webhooks, concurrent first messages, ambiguous
StartChat, connection-token refresh races, expired session, SNS duplicate,
external throttling/outage, malformed signature/payload, unsupported content,
redaction offsets, contact end/cleanup, DLQ replay, and KMS denial.

Live validation must prove one bidirectional conversation, duplicate suppression,
agent routing, external reply delivery, session end and token deletion, and
redacted logs. CDK synthesis or Lambda unit tests alone are not sufficient.

## Deliverables

Return a normalized event/schema and state machine, supported-content matrix,
modern SDK/Lambda code, conditional DynamoDB design, webhook verification,
token/encryption policy, IAM/topic policy, retry/DLQ/cleanup plan, observability,
and static plus live evidence. State explicitly that CTR/EventBridge/data-lake
coverage is outside this skill.
