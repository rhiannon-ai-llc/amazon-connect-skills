# Message streaming and infrastructure field guide

Source snapshots:

- `amazon-connect-message-streaming-examples@fb5d659fee5e` (2023-05-19).
- `ai-agents-lab-amazon-connect@003610e50859/infra` (CDK v2).

The message-streaming repository is an architecture starter, not production
code. It uses CDK v1, AWS SDK v2, Node.js 14, and older channel products. Preserve
the event sequence and integration boundaries while rebuilding it on supported
runtimes and current service clients.

## What “message streaming” means here

This repository streams **chat messages** from a Connect contact to SNS and
bridges them to SMS, Facebook Messenger, or WhatsApp. It does not implement:

- Contact Trace Record streaming to Kinesis;
- agent event streams;
- EventBridge service events;
- Firehose or a Connect analytics data lake;
- outbound campaign dialing.

Route those requests to the metrics/events or data-lake skills.

## Implemented architecture

```text
external customer channel
  -> Pinpoint inbound SNS or API Gateway webhook
  -> inbound Lambda
  -> vendor identity lookup in DynamoDB
  -> StartChatContact when no active mapping exists
  -> StartContactStreaming to channel-specific SNS topic
  -> CreateParticipantConnection with ConnectParticipant=true
  -> SendMessage / SendEvent as the customer participant

agent reply in Connect
  -> Connect publishes chat stream record to SNS
  -> SNS subscription filters MessageVisibility CUSTOMER or ALL
  -> outbound Lambda
  -> DynamoDB lookup by Connect contact
  -> Pinpoint SendMessages or third-party Graph API
```

The first `CreateParticipantConnection` acknowledgment is operationally
important. When using streaming instead of a customer WebSocket, it confirms the
customer participant is connected so contact-flow execution can begin.

## Session record model

The sample stores:

```json
{
  "contactId": "connect-contact-id",
  "vendorId": "phone-or-channel-user-id",
  "channel": "SMS|FB|WHATSAPP",
  "participantId": "...",
  "participantToken": "...",
  "connectionCredentials": {
    "token": "...",
    "expiration": "..."
  },
  "previousContactId": "...",
  "nextContactId": "...",
  "datetime": 0
}
```

For production, separate stable channel/contact correlation from transient
credentials:

```text
PK: TENANT#<tenant>#CHANNEL#<channel>#VENDOR#<vendor-id>
SK: SESSION#<created-at>#<contact-id>
GSI: CONTACT#<contact-id>
status: STARTING | ACTIVE | ENDING | ENDED | FAILED
participantTokenCiphertext / connectionTokenCiphertext
connectionExpiresAt, sessionExpiresAt, lastInboundId, lastOutboundId
version for optimistic concurrency, createdAt, updatedAt
```

Use a KMS key and encryption context, least-privilege decrypt, TTL expressed in
epoch seconds, and short retention. Better still, refresh credentials from the
authoritative session where possible rather than storing usable bearer tokens.
The original table names a TTL attribute `date` but records `datetime`, so its
expiration behavior must not be copied without correction.

## Modern inbound core

The following near-runnable AWS SDK v3 pattern preserves the source sequence.
It omits channel-specific persistence and retry wrappers for clarity:

```ts
import {
  ConnectClient,
  StartChatContactCommand,
  StartContactStreamingCommand,
} from "@aws-sdk/client-connect";
import {
  ConnectParticipantClient,
  CreateParticipantConnectionCommand,
  SendMessageCommand,
} from "@aws-sdk/client-connectparticipant";
import { createHash } from "node:crypto";

const connect = new ConnectClient({ region: process.env.AWS_REGION });
const participant = new ConnectParticipantClient({
  region: process.env.AWS_REGION,
});

function stableToken(...parts: string[]) {
  return createHash("sha256").update(parts.join("\u0000")).digest("hex");
}

export async function startExternalSession(input: {
  instanceId: string;
  contactFlowId: string;
  streamTopicArn: string;
  channel: string;
  vendorId: string;
}) {
  const started = await connect.send(new StartChatContactCommand({
    InstanceId: input.instanceId,
    ContactFlowId: input.contactFlowId,
    ParticipantDetails: { DisplayName: input.vendorId },
    Attributes: {
      chatframework_Channel: input.channel,
      chatframework_VendorId: input.vendorId,
    },
    ClientToken: stableToken("chat", input.channel, input.vendorId),
  }));

  if (!started.ContactId || !started.ParticipantToken) {
    throw new Error("StartChatContact returned incomplete session data");
  }

  await connect.send(new StartContactStreamingCommand({
    InstanceId: input.instanceId,
    ContactId: started.ContactId,
    ChatStreamingConfiguration: {
      StreamingEndpointArn: input.streamTopicArn,
    },
    ClientToken: stableToken("stream", started.ContactId, input.streamTopicArn),
  }));

  const connection = await participant.send(
    new CreateParticipantConnectionCommand({
      ParticipantToken: started.ParticipantToken,
      Type: ["CONNECTION_CREDENTIALS"],
      ConnectParticipant: true,
    }),
  );

  const credentials = connection.ConnectionCredentials;
  if (!credentials?.ConnectionToken || !credentials.Expiry) {
    throw new Error("CreateParticipantConnection returned no credentials");
  }

  return {
    contactId: started.ContactId,
    participantId: started.ParticipantId,
    participantToken: started.ParticipantToken,
    connectionToken: credentials.ConnectionToken,
    connectionExpiresAt: credentials.Expiry,
  };
}

export async function sendExternalText(connectionToken: string, text: string) {
  return participant.send(new SendMessageCommand({
    ConnectionToken: connectionToken,
    ContentType: "text/plain",
    Content: text,
  }));
}
```

Derive idempotency tokens from a tenant-scoped stable event/session ID using a
cryptographic hash; do not use raw phone numbers or user IDs. Before retrying an
ambiguous `StartChatContact`, reconcile the session record so one external
conversation cannot create multiple Connect contacts.

## Token refresh and expiry

The sample detects missing connection credentials and creates a new Participant
connection, but leaves database refresh as a suggested improvement. Implement a
conditional update:

1. Read the current session and compare `connectionExpiresAt` to a refresh
   threshold.
2. Acquire an optimistic lock or short lease.
3. Call `CreateParticipantConnection` with the participant token.
4. Encrypt/store the new token and expiry with a version condition.
5. On conditional failure, discard the newly returned credential and reread.

Never log the old or new token. Handle expired participant tokens by ending or
rehydrating the chat according to product semantics, not by an infinite refresh
loop.

## External webhook verification

The sample's Facebook adapter validates `x-hub-signature` with HMAC-SHA1 and a
normal string equality. Follow the current channel protocol; when an HMAC digest
is required, compare equal-length buffers in constant time:

```ts
import { createHmac, timingSafeEqual } from "node:crypto";

function verifyHmac(rawBody: Buffer, header: string | undefined, secret: string) {
  if (!header) return false;
  const [algorithm, providedHex] = header.split("=", 2);
  if (algorithm !== "sha256" || !providedHex) return false;

  const expected = createHmac("sha256", secret).update(rawBody).digest();
  let provided: Buffer;
  try { provided = Buffer.from(providedHex, "hex"); } catch { return false; }
  return provided.length === expected.length && timingSafeEqual(provided, expected);
}
```

Verify the raw request bytes before JSON parsing, enforce timestamp/replay rules
when the provider supports them, validate content type and size, and reject an
unknown channel or event type before invoking Connect.

## Idempotency and ordering

Third-party webhooks, SNS, Lambda, and Graph APIs are at-least-once systems. Add
a deduplication record keyed by channel event ID and retain it for longer than
the provider retry window. Use conditional writes so concurrent deliveries do
not send twice.

Do not assume global ordering. Maintain a per-conversation sequence when the
channel provides one; otherwise store source timestamps and accept that agent
and customer events can cross in flight. A FIFO queue can serialize your bridge,
but the Connect streaming endpoint itself must be an SNS standard topic in the
source design.

## Outbound SNS filtering

The source subscribes outbound Lambda with `MessageVisibility` equal to
`CUSTOMER` or `ALL`. Retain a server-side filter and also validate every payload
inside Lambda. Only forward message records intended for the customer; ignore
system/agent-internal events and unknown schemas.

Record outbound channel message ID and Connect transcript item ID so retries can
reconcile delivery without duplicate customer messages.

## Attachments and interactive messages

The source does not stream binary attachments into Connect. Its Facebook adapter
converts attachment URLs to plain text, and WhatsApp media/interactive types are
largely unsupported. `inboundHelper.sendAttachment` references an undefined
variable and is not exported or used.

Production attachment bridging requires an explicit policy:

- download only from allowlisted provider hosts with redirect, size, timeout,
  MIME, malware, and decompression controls;
- use Participant attachment APIs rather than placing a secret third-party URL
  in chat text;
- store no public object unless policy requires it; expire temporary objects;
- map delivery/error states and prevent retry duplicates;
- degrade unsupported rich content into a safe, useful text alternative.

## PII redaction

The sample optionally calls Comprehend `DetectPiiEntities` and replaces selected
spans before `SendMessage`. A reliable implementation must handle overlapping
offsets, Unicode offsets, language support, provider metadata, and failure
policy. Redaction before Connect does not erase PII already present in API
Gateway, Lambda, channel-provider, or debug logs.

Default production logging to metadata only:

```text
tenant, channel, hashed vendor ID, contact ID where allowed
external event ID, operation, content type, byte count
redaction enabled/result count, retry count, request ID, latency, outcome
```

## Infrastructure represented by the 2023 stack

`lib/chat-message-streaming-examples-stack.ts` creates:

- DynamoDB PAY_PER_REQUEST table, vendor/channel GSI, and a nominal TTL field;
- one or two SNS streaming topics with a Connect service resource policy;
- inbound, outbound, and health-check Lambdas;
- API Gateway HTTP routes for Facebook/WhatsApp webhooks;
- Pinpoint, Comprehend, Secrets Manager, DynamoDB, Connect, and SNS permissions;
- subscription filters for customer-visible messages.

Before adopting it:

- Migrate to current CDK v2, current Node LTS, and AWS SDK v3.
- Replace `RemovalPolicy.DESTROY` for production session state with a deliberate
  retention/deletion policy.
- Add customer-managed encryption where required, log retention, DLQs,
  destinations/alarms, reserved concurrency, timeout budgets, WAF/rate limits,
  API access logs with redaction, and explicit secret rotation.
- Replace wildcard CORS. Webhook servers generally do not need browser CORS.
- Scope `sns:Publish` to Connect while questioning why `sns:Subscribe` is needed
  by the service principal.
- Add `StopContactStreaming`/contact-end cleanup and a stale-session sweeper.
- Make every optional context parameter type-safe; do not place `undefined`
  values into Lambda environment variables.

## CDK v2 OIDC custom resource pattern

The AI Lab infrastructure is a narrower, newer stack. It validates context,
uses a Node.js 20 Lambda custom resource to invoke SSO OIDC `RegisterClient`, and
emits client/issuer/redirect/region outputs.

The original custom resource treats delete as a no-op and grants
`sso-oauth:*`. A production implementation should verify whether client
deregistration is available/required, scope the action set, avoid exposing
secrets through broadly readable stack outputs, support deployed redirect URIs,
and define replacement behavior when issuer or redirects change.

The pattern for validated mutually exclusive input is worth retaining:

```ts
if (existingClientId && !existingIssuerUrl) {
  throw new Error("existingIssuerUrl is required with existingClientId");
}
if (!existingClientId && !identityCenterStartUrl) {
  throw new Error("identityCenterStartUrl is required for registration");
}
```

## IaC design boundary

The repository set does not contain a full Connect instance stack. A complete
deployment must account for resources that CDK/CloudFormation can create,
resources requiring custom AWS SDK providers, console-only prerequisites, and
post-deployment associations. Model each custom resource with:

```text
stable physical ID
create/read/update/delete mapping
idempotent reconciliation key
eventual-consistency polling with deadline
replacement and deletion semantics
least-privilege role
redacted structured logs
failure reason and request ID
post-write readback
```

Do not report a successful `cdk synth` as a deployed Connect environment. Report
separately: static validation, synthesized template, change set, stack result,
custom-resource convergence, and smallest live functional check.

## Production readiness checklist

- Supported runtimes, CDK, SDKs, and pinned dependencies.
- Account, region, instance, flow, topic, tenant, and channel are explicit.
- Webhook authenticity, replay defense, payload limits, throttling, and WAF.
- Idempotent start/send/end and per-event deduplication.
- Encrypted transient credentials with expiry and conditional refresh.
- Standard SNS topic and exact Connect resource policy.
- DLQ, alarm, age/error/concurrency metrics, tracing, and bounded retries.
- No content/token/presigned URL leakage in logs.
- Contact-end cleanup, `StopContactStreaming`, TTL, and reconciliation sweep.
- Supported attachment/rich-content behavior or safe fallback.
- Load test under documented service quotas and external-channel rate limits.
- Live bidirectional message proof with duplicate/retry and expired-token cases.
