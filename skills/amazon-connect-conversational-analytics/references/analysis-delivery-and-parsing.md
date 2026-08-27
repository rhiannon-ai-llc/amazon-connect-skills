# Analysis delivery, schemas, and parsing

Choose the transport from latency and scale, then bind the parser to that exact
contract. Use the generated [source map](source-map.md) for the full local corpus.

## Four different delivery contracts

| Need | Contract | Important behavior |
| --- | --- | --- |
| Live voice, modest load | `ListRealtimeContactAnalysisSegments` | Polling API in the Contact Lens API; quota-bound. |
| Live chat, modest load | `ListRealtimeContactAnalysisSegmentsV2` | Connect API; chat V2 shape. |
| Live voice/chat at scale | Kinesis segment streams | `STARTED`, zero-or-more `SEGMENTS`, then `COMPLETED` or `FAILED`; replay/checkpointing required. |
| Complete post-contact analysis | S3 `Analysis/{Voice|Chat|Email}` JSON | Asynchronous object delivery; redacted/raw are separate objects. |
| Failure/status notification | EventBridge | Best-effort signal; reconcile against durable output/API. |

Real-time polling can transfer the transcript to a receiving agent and expose
highlights. Kinesis adds voice `Utterance` partials for ultra-low latency. S3 is
the natural input for batch evaluation, audit, analytics, and replay.

## Enable Kinesis segment streams

Create a stream in the same account and Region as the Connect instance. Prefer a
separate stream from agent events and contact records. Encrypt it with `aws/kinesis`,
the recording key, or a correctly granted customer key. Associate it by channel:

```ts
import {
  AssociateInstanceStorageConfigCommand,
  ConnectClient,
} from "@aws-sdk/client-connect";

const connect = new ConnectClient({ region: process.env.AWS_REGION! });
await connect.send(new AssociateInstanceStorageConfigCommand({
  InstanceId: process.env.CONNECT_INSTANCE_ID!,
  ResourceType: "REAL_TIME_CONTACT_ANALYSIS_VOICE_SEGMENTS",
  StorageConfig: {
    StorageType: "KINESIS_STREAM",
    KinesisStreamConfig: { StreamArn: process.env.ANALYSIS_STREAM_ARN! },
  },
}));
```

Use `REAL_TIME_CONTACT_ANALYSIS_CHAT_SEGMENTS` for chat. The legacy
`REAL_TIME_CONTACT_ANALYSIS_SEGMENTS` is deprecated and applies only to voice.
The association does not itself analyze contacts: the instance and the contact's
flow must enable conversational analytics.

## Voice and chat stream adapters

Voice (`Version: 1.0.0`) uses `EventType` and common top-level `LanguageCode`:

```json
{
  "Version": "1.0.0",
  "Channel": "VOICE",
  "AccountId": "123456789012",
  "InstanceId": "instance-id",
  "ContactId": "contact-id",
  "LanguageCode": "en-US",
  "EventType": "SEGMENTS",
  "Segments": [
    {
      "Utterance": {
        "Id": "utterance-id",
        "TranscriptId": "transcript-id",
        "ParticipantRole": "AGENT",
        "PartialContent": "How can I help?",
        "BeginOffsetMillis": 23000,
        "EndOffsetMillis": 24598
      }
    },
    {
      "Transcript": {
        "Id": "transcript-id",
        "ParticipantRole": "AGENT",
        "Content": "How can I help?",
        "BeginOffsetMillis": 23000,
        "EndOffsetMillis": 24598,
        "Sentiment": "NEUTRAL"
      }
    }
  ]
}
```

Chat (`Version: 2.0.0`) uses `StreamingEventType`, nested
`StreamingSettings`, and `OutputType` on segment events:

```json
{
  "Version": "2.0.0",
  "Channel": "CHAT",
  "AccountId": "123456789012",
  "InstanceId": "instance-id",
  "ContactId": "contact-id",
  "OutputType": "Redacted",
  "StreamingEventType": "SEGMENTS",
  "StreamingSettings": {
    "LanguageCode": "en-US",
    "Output": "RedactedAndRaw",
    "RedactionTypes": ["PII"],
    "RedactionTypesMetadata": {"PII":{"RedactionMaskMode":"PII"}}
  },
  "Segments": [
    {
      "Transcript": {
        "Id": "message-id",
        "ParticipantRole": "CUSTOMER",
        "DisplayName": "[PII]",
        "Content": "I need help with my account",
        "ContentType": "text/markdown",
        "Time": {"AbsoluteTime":"2026-08-27T03:00:00.000Z"},
        "Sentiment": "NEGATIVE"
      }
    }
  ]
}
```

Chat can also emit Attachments, Categories, Event, Issues, and PostContactSummary;
voice can emit Utterance, Transcript, Categories, and PostContactSummary. Parse the
single present union member and preserve unknown members for forward compatibility.
Do not normalize field casing before version/channel detection.

## Kinesis processing state machine

```ts
type Normalized = {
  contactId: string;
  phase: "STARTED" | "SEGMENTS" | "COMPLETED" | "FAILED";
  channel: "VOICE" | "CHAT";
  version: string;
  segments: unknown[];
};

export function normalize(raw: Record<string, unknown>): Normalized {
  const channel = raw.Channel;
  if (channel !== "VOICE" && channel !== "CHAT") throw new Error("unsupported channel");
  const version = String(raw.Version ?? "");
  const phase = channel === "VOICE" ? raw.EventType : raw.StreamingEventType;
  if (!["STARTED", "SEGMENTS", "COMPLETED", "FAILED"].includes(String(phase))) {
    throw new Error(`unsupported ${channel} event phase`);
  }
  return {
    contactId: String(raw.ContactId),
    channel,
    version,
    phase: phase as Normalized["phase"],
    segments: Array.isArray(raw.Segments) ? raw.Segments : [],
  };
}
```

Persist a dedupe record for the Kinesis record/segment identity, update a
contact-level state machine, and checkpoint only after durable processing. A
`COMPLETED` event can legally follow zero `SEGMENTS`; `FAILED` is terminal for that
session. Unknown schema versions should go to a quarantined payload store and
alarm, not be silently discarded.

## S3 output and redaction

Documented post-contact locations include:

```text
Analysis/Voice/YYYY/MM/DD/{contactId}_analysis_{timestamp}.json
Analysis/Chat/YYYY/MM/DD/{contactId}_analysis_{timestamp}.json
Analysis/Email/YYYY/MM/DD/{contactId}_analysis_{timestamp}.json
Analysis/Voice/Redacted/YYYY/MM/DD/{contactId}_analysis_redacted_{timestamp}.json
Analysis/Chat/Redacted/YYYY/MM/DD/{contactId}_analysis_redacted_{timestamp}.json
Analysis/Email/Redacted/YYYY/MM/DD/{contactId}_analysis_redacted_{timestamp}.json
Analysis/Voice/Redacted/YYYY/MM/DD/{contactId}_call_recording_redacted_{timestamp}.wav
```

Some native voice paths can include `Voice/ivr`. Derive the bucket from the
contact recording location and the UTC date from `InitiationTimestamp`. Attempt
the exact expected key, then a bounded `contactId_analysis_` prefix lookup across
documented prefixes. Exclude redacted keys when raw output is required.

The bundled [AI Agents Lab field guide](../../../references/repositories/ai-agents-lab-field-guide.md#contact-lens-transcript-hydration),
derived from repository source `ai-agents-lab-amazon-connect/src/evaluations/contact-lens-client.ts`,
models missing output as `awaiting_analysis`, tries exact keys before prefix
search, and handles both `ParticipantRole` and `ParticipantId`. Its core parser
pattern is:

```ts
type Turn = { participantRole: "AGENT" | "CUSTOMER" | "SYSTEM"; text: string; at: number };

export function parseAnalysis(text: string): Turn[] {
  const root: unknown = JSON.parse(text);
  if (!root || typeof root !== "object") throw new Error("analysis root must be an object");
  const transcript = (root as Record<string, unknown>).Transcript;
  if (!Array.isArray(transcript)) throw new Error("analysis missing Transcript array");

  return transcript.flatMap((item): Turn[] => {
    if (!item || typeof item !== "object") return [];
    const turn = item as Record<string, unknown>;
    if (turn.Type === "EVENT") return [];
    const role = turn.ParticipantRole ?? turn.ParticipantId;
    if (role !== "AGENT" && role !== "CUSTOMER" && role !== "SYSTEM") return [];
    const content = typeof turn.Content === "string" ? turn.Content.trim() : "";
    if (!content) return [];
    const at = typeof turn.AbsoluteTime === "string"
      ? Date.parse(turn.AbsoluteTime)
      : typeof turn.BeginOffsetMillis === "number" ? turn.BeginOffsetMillis : 0;
    return [{ participantRole: role, text: content, at }];
  }).sort((a, b) => a.at - b.at);
}
```

Retry not-found output with jitter, a concurrency cap, cancellation, and an
absolute timeout. A malformed object is a parse failure, not `awaiting_analysis`.

Redaction is predictive and can miss sensitive data; AWS explicitly says it is
not HIPAA de-identification. Continue to protect redacted artifacts as sensitive.
Voice redaction runs after disconnect. To delete a recording, delete both redacted
and unredacted forms. Redacted audio uses silence for removed spans, and those spans
are not marked as non-talk.

## Information extraction

S3 output can contain:

```json
{
  "ExtractedInformation": {
    "Extractions": [
      {
        "Name": "Flight number",
        "DisplayLabel": "Flight #",
        "Value": "XX123",
        "PointsOfInterest": [{"BeginOffsetMillis":15230,"EndOffsetMillis":18450}]
      }
    ]
  }
}
```

Extraction is available in S3 for after-call and post-contact processing. The
polling APIs and Kinesis expose after-call extraction according to their segment
contracts. Validate extraction values as untrusted model output before using them
for authorization, money movement, or irreversible updates.

## Imported recording workflow

Recording ingestion is limited to eligible Connect Customer instances in the
snapshot and uses three sequential calls:

1. `CreateContact` as `VOICE`, `InitiateAs: COMPLETED`, with a stable client token.
2. `CreateAttachedFile` with `FileUseCaseType: VOICE_RECORDING`, same-account and
   same-Region S3 source, and another stable client token. Wait for final attachment
   status; the initial response is `PROCESSING`.
3. `StartContactConversationalAnalyticsJob` with `AnalyticsModes: [PostContact]`.

```json
{
  "ContactId": "contact-id",
  "InstanceId": "instance-id",
  "AnalyticsModes": ["PostContact"],
  "LanguageConfiguration": {"LanguageLocale":"en-US"},
  "RedactionConfiguration": {"Behavior":"Enable","Policy":"RedactedAndOriginal"},
  "SentimentConfiguration": {"Behavior":"Enable"},
  "SummaryConfiguration": {"SummaryModes":["PostContact"]},
  "RulesConfiguration": {"Behavior":"Enable"}
}
```

The recording must be Linear16 PCM WAV, 8 kHz, stereo, 16-bit; right channel is
agent and left is customer/conference. Maximum duration is four hours. Attachment
cannot be replaced and analysis can run only once per imported contact. Contact
timestamps record `CreateContact` time, so store original timestamps as explicit
attributes. In the snapshot, the default quotas for the two ingestion APIs are
zero and require increases.

## Authoritative local pages

- [Polling APIs](../../../references/aws-docs/administrator-guide/pages/0690-use-the-api-for-call-and-chat-analytics.md)
- [Streaming overview](../../../references/aws-docs/administrator-guide/pages/0691-use-streaming-for-contact-analysis.md)
- [Enable streams](../../../references/aws-docs/administrator-guide/pages/0692-enable-contact-analysis-segment-streams.md)
- [Voice schema](../../../references/aws-docs/administrator-guide/pages/0693-voice-data-model-for-conversational-analytics-segment-streams.md)
- [Chat schema](../../../references/aws-docs/administrator-guide/pages/0694-chat-data-model-for-conversational-analytics-segment-streams.md)
- [Voice examples](../../../references/aws-docs/administrator-guide/pages/0695-voice-sample-conversational-analytics-segment-stream.md)
- [Chat examples](../../../references/aws-docs/administrator-guide/pages/0696-chat-sample-conversational-analytics-segment-stream.md)
- [S3 locations](../../../references/aws-docs/administrator-guide/pages/0697-output-file-locations.md)
- [Redaction](../../../references/aws-docs/administrator-guide/pages/0689-use-sensitive-data-redaction.md)
- [Information extraction](../../../references/aws-docs/administrator-guide/pages/0705-programmatic-access-to-extracted-information.md)
- [Recording ingestion](../../../references/aws-docs/administrator-guide/pages/0762-recording-ingestion-and-conversational-analytics.md)
- [Recording-ingestion API workflow](../../../references/aws-docs/administrator-guide/pages/0764-api-workflow.md)
