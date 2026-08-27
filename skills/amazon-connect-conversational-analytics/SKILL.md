---
name: amazon-connect-conversational-analytics
description: Build, configure, consume, secure, evaluate, observe, or troubleshoot Amazon Connect conversational analytics, formerly Contact Lens, including real-time and post-contact analysis, rules, transcripts, redaction, streaming, S3 output, information extraction, evaluations, recordings, monitoring, and external recording ingestion. Do not use for generic contact metrics, Cases data modeling, or authoring the Customer Rules JSON condition grammar itself.
---

# Amazon Connect Conversational Analytics

Separate control-plane enablement, contact-time behavior, asynchronous delivery,
and consumption. The same contact can expose different schemas through polling,
Kinesis, S3, and EventBridge; do not write one parser that assumes they are equal.

## Route the task

- Read [analysis delivery and parsing](references/analysis-delivery-and-parsing.md)
  for flow enablement, real-time polling, Kinesis segment streams, S3 output,
  redaction, information extraction, recording ingestion, and robust parsers.
- Read [rules, evaluations, and operations](references/rules-evaluations-and-operations.md)
  for rule lifecycle, automated/manual evaluations, sampling, screen recordings,
  failure events, permissions, observability, and acceptance tests.
- Use the generated [source map](references/source-map.md) to navigate all local
  Administrator Guide pages assigned to this skill. The AWS-native snapshot was
  captured 2026-08-27 UTC.

Use `$amazon-connect-rules-language` to author or review the trigger-specific
`RuleFunction` JSON. Use `$amazon-connect-cases` for the case created or updated by
a rule. Use `$amazon-connect-flow-language` for the exact flow action that enables
recording/analytics. Use `$amazon-connect-testing-language` for Testing-language
fixtures and assertions.

## Operating workflow

1. Fix the scope: channel (`VOICE`, `CHAT`, `EMAIL`, `TASK`), real-time versus
   post-contact, native versus imported/external voice, raw versus redacted output,
   and required latency. Region/language/feature support and quotas are inputs,
   not assumptions.
2. Confirm instance storage, recording, encryption, permissions, and the flow's
   recording/analytics behavior. Segment-stream association alone does not enable
   analysis on a contact.
3. Choose one delivery contract intentionally: polling API for modest real-time
   load, Kinesis for scalable/low-latency segments, S3 for authoritative completed
   analysis, or EventBridge for failure/status signals. Design multi-path systems
   with a contact-level state machine and deduplication.
4. Parse by channel and schema version. Voice stream events use `EventType` and
   may contain `Utterance`; chat uses `StreamingEventType`, `StreamingSettings`,
   `OutputType`, and different segment shapes.
5. Treat absence as a state. S3 `NoSuchKey` while analysis is running is
   `awaiting_analysis`, not a permanent failure. Poll with bounded exponential
   backoff/jitter, concurrency limits, cancellation, and a terminal timeout.
6. Secure recordings, transcripts, attachments, summaries, extracted information,
   and evaluation justifications as customer data. Redaction is probabilistic and
   is not a legal de-identification guarantee.
7. Verify on a real contact of each intended channel: analysis enabled, expected
   output delivered, parser accepted the actual schema, downstream action happened,
   and failure alarms/DLQs were exercised.

## High-risk invariants

- Rules apply only to new contacts analyzed after the rule is created. They cannot
  be retroactively applied to stored conversations.
- Voice real-time polling uses `ListRealtimeContactAnalysisSegments`; chat uses
  `ListRealtimeContactAnalysisSegmentsV2`. Both have quotas. Kinesis avoids polling
  scale limits but adds stream, KMS, checkpoint, replay, and ordering concerns.
- Voice streaming uses resource type
  `REAL_TIME_CONTACT_ANALYSIS_VOICE_SEGMENTS`; chat uses
  `REAL_TIME_CONTACT_ANALYSIS_CHAT_SEGMENTS`. The old
  `REAL_TIME_CONTACT_ANALYSIS_SEGMENTS` is deprecated and voice-only.
- A `COMPLETED` screen-recording event means desktop recording ended, not that the
  file reached S3. Require `PUBLISHED` for a durable object location.
- Redaction may miss sensitive data. For voice, it is post-disconnect; redacted
  audio replaces sensitive spans with silence, which is not marked as non-talk.
  The original analyzed voice file can be the only complete transcript.
- Post-contact S3 output is asynchronous. Derive bucket/date/channel from contact
  data, allow documented path variants, and use bounded prefix lookup instead of
  guessing a single key forever.
- S3 transcript turns use `ParticipantRole` in actual output; some stream/API
  shapes also expose `ParticipantId`. Parse both deliberately, preferring role.
- Imported recordings accept Linear16 PCM WAV, 8 kHz, stereo, 16-bit with agent on
  the right and customer/conference audio on the left. Connect does not transcode.
  Attachment and analysis are each one-time operations per imported contact.
- Evaluation `DRAFT` can mean auto-evaluation is still running. Terminal success
  requires submitted/equivalent state plus successful auto-evaluation metadata;
  monitor explicit failure events as well as poll responses.

## Idempotency, security, and observability

- Reuse `ClientToken` for the same logical `CreateContact`, `CreateAttachedFile`,
  or evaluation start request. Never generate a new token on each retry.
- Kinesis consumers checkpoint only after durable processing and dedupe at least
  by contact, schema/event type, and stable segment/record identity. Expect replay.
- Keep raw and redacted prefixes under separate least-privilege roles and KMS
  policies. Do not log transcript content, extracted PII, auth tokens, or presigned
  URLs. Apply retention and deletion to both redacted and unredacted artifacts.
- Alarm separately on analysis failures, Rules action failures, evaluation/export
  failures, Kinesis lag/throttle, S3 output timeout, consumer parse/schema errors,
  screen-recording `FAILED`, and `COMPLETED` events never followed by `PUBLISHED`.
- EventBridge service events described here are best effort; they are failure
  signals, not an authoritative success ledger. S3/Kinesis/Describe APIs must
  supply reconciliation evidence.

## Delivery contract

Return the exact channel/mode/output path, flow and instance prerequisites,
API/event/schema version, parser behavior for unknown or missing fields,
retry/idempotency policy, data-protection controls, alarms, and live test evidence.
If work is not run against an instance, say so and distinguish schema validation
from runtime verification.
