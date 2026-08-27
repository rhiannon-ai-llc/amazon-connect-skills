# Production public-web chat blueprint

Use this blueprint when a public website must start Amazon Connect chat through
a controlled backend, support attachments and recovery, resume ended
conversations, and route contacts to agents using a custom embedded CCP. It is
an implementation scaffold, not a deployment claim.

The design deliberately separates three credential and execution planes:

1. A backend workload uses AWS IAM and SigV4 to call `StartChatContact`.
2. A customer browser uses short-lived Participant credentials through ChatJS.
3. An agent browser uses its authenticated Connect session through Streams and
   an embedded CCP.

Do not pass credentials or APIs from one plane into another. Before production,
verify all fields marked **LIVE VERIFY** against the installed AWS SDK, chosen
package versions, current service authorization reference, target account and
Region, quotas, and a real sandbox contact.

## Required decisions

Freeze these before implementation:

- AWS account, partition, Region, Connect instance ID/ARN, contact flow ID, CCP
  URL, customer origin, and agent-app origin;
- signed anonymous session versus authenticated customer identity;
- queue, hours, routing profile, chat concurrency, agent security profile, and
  disconnect/ACW behavior;
- attachment types, size, staging prefix, scanner policy, retention, download
  policy, and rejection UX;
- transcript, event, log, and audit retention/deletion/legal-hold policy;
- whether a full page reload may recover an active connection or only offer a
  new persistent chat after the old contact ends;
- service objectives for start latency, queue time, reconnect, recovery,
  attachment processing, and event reconciliation.

For anonymous chat, issue an opaque signed web session in an `HttpOnly`,
`Secure`, appropriately `SameSite` cookie. That subject, not an IP address,
display name, or caller-supplied contact ID, owns start attempts and conversation
history. Use IP/network signals only as an additional abuse-control dimension.

## Resource graph and lifecycle order

```text
Public DNS / existing CDN
  -> static customer application (CSP, HSTS, no sensitive caching)
       -> same-origin /api/chat/start and /api/chat/recover
            -> WAF/API throttling + API Gateway or ALB
                 -> chat admission service (Lambda/container IAM role)
                      -> encrypted start-attempt table (conditional writes, TTL)
                      -> conversation ownership table
                      -> KMS application-layer encryption of join material
                      -> Connect StartChatContact
                           -> published inbound chat flow
                                -> hours/policy/bot branches
                                -> queue
                                     -> routing profile + chat concurrency
                                          -> agent in custom app

Customer browser
  -> Connect Participant service through ChatJS
       -> connection/WebSocket + transcript + messages/events/receipts
       -> StartAttachmentUpload
            -> presigned PUT with exact returned headers
                 -> Connect attachment S3 staging prefix
                      -> optional same-account/Region scanner Lambda
                           -> approved final attachment object
            -> CompleteAttachmentUpload

Agent browser
  -> custom agent app
       -> stable embedded CCP iframe through Streams
            -> authenticated agent/contact runtime
                 -> agent ChatJS media controller for chat

Connect contact events
  -> EventBridge -> encrypted SQS + DLQ -> idempotent consumer
       -> versioned, access-controlled raw event archive
            (Object Lock/WORM only when explicitly configured at creation)
       -> conversation/contact reconciliation
       -> operational metrics

Audit and metrics
  backend/client redacted telemetry -> CloudWatch logs/custom metrics
  Connect -> AWS/Connect CloudWatch metrics
  public Connect APIs -> CloudTrail -> protected audit bucket
```

Create and validate in this order:

1. Transcript/attachment storage, encryption, exact-origin CORS, staging-only
   lifecycle, scanner, event archive, audit destination, and retention.
2. Chat/attachment settings, allowed content, receipts, timeouts, redaction, and
   any authentication behavior.
3. Hours, queue, routing profile, channel concurrency, users, and least-privilege
   Connect security profiles.
4. Flow with explicit validation, queue, timeout, error, and disconnect paths.
5. Admission/recovery backend, workload IAM, state tables, KMS access, WAF/rate
   limits, and alarms.
6. Customer ChatJS adapter and agent Streams adapter.
7. Contact-event consumer, reconciliation, dashboards, runbooks, and sandbox
   proof.

Connect instance creation, attachment storage association, flow publication,
allowed-origin changes, scanner association, queue/routing changes, and security
profile changes are separate production mutations. This document does not
authorize or claim them.

## Server-side state model

Use two encrypted DynamoDB tables or equivalent transactional stores. DynamoDB
server-side encryption protects storage media; sensitive join material also
needs application-layer ciphertext so ordinary table readers cannot use it.

### Start attempts

```ts
type StartAttempt = {
  subjectKey: string;       // PK: hash/opaque ID, never email/phone
  attemptKey: string;       // SK: REQUEST#<client request UUID>
  requestFingerprint: string; // server-keyed HMAC of canonical admitted input
  clientToken?: string;      // deterministic token for this logical start
  clientTokenIssuedAtEpoch?: number;
  clientTokenRetryUntilEpoch?: number; // live-verified API window
  status: "PENDING" | "COMPLETE" | "RETRYABLE" | "RECONCILE" | "TERMINAL";
  leaseOwner?: string;
  leaseUntilEpoch?: number;
  contactId?: string;
  conversationKey?: string; // stable once Connect accepts the start
  encryptedJoin?: string;   // base64 KMS ciphertext, never plaintext
  joinExpiresAtEpoch?: number;
  errorClass?: string;      // redacted classification only
  expiresAtEpoch: number;   // table TTL; longer than the retry window
};
```

Conditional-write invariants:

- `(subjectKey, attemptKey)` is unique.
- Reusing an attempt key with a different `requestFingerprint` is `409 Conflict`.
- One short lease owns a call; concurrent requests return a bounded retry hint.
- An expired lease may be reacquired, but it must reuse the stored
  `clientToken` and admitted request **only before**
  `clientTokenRetryUntilEpoch`.
- `COMPLETE` may replay encrypted join material only to the same subject and
  only before `joinExpiresAtEpoch`.
- A timeout after calling Connect is ambiguous. Record the safe error class and
  `RETRYABLE` state; never manufacture a fresh token and a second logical
  contact.
- If an ambiguous attempt reaches the verified client-token retry deadline,
  move it to `RECONCILE` and fail closed. Do not automatically issue a new
  token; reconcile the possible contact or require an explicit operator/customer
  decision before starting another logical contact.

### Conversation ownership

```ts
type Conversation = {
  subjectKey: string;           // PK
  conversationKey: string;      // SK: opaque application conversation ID
  status: "ACTIVE" | "ENDED" | "REHYDRATION_PENDING" | "RESUMABLE";
  initialContactId: string;
  lastContactId: string;
  resumableSegmentContactId?: string;
  endedAtEpoch?: number;
  rehydrationReadyAfterEpoch?: number;
  lastReconciledAtEpoch: number;
  expiresAtEpoch: number;
};
```

The browser sends only `conversationKey`. The backend resolves the Connect
contact ID after checking `subjectKey`. Contact events update the mapping, but
events are best effort and unordered; reconcile stale state from contact records
or a bounded, explicitly permitted control-plane read. Store IDs and lifecycle
metadata, not transcripts or Participant credentials.

### Encrypting short-lived join material

The result is small enough for direct KMS encryption. Assert a conservative
size cap and version the plaintext. If the payload grows, move to KMS envelope
encryption rather than silently exceeding the current KMS limit.

```ts
import {
  DecryptCommand,
  EncryptCommand,
  KMSClient,
} from "@aws-sdk/client-kms";

type JoinMaterial = {
  v: 1;
  ContactId: string;
  ParticipantId: string;
  ParticipantToken: string;
};

const kms = new KMSClient({ region: mustEnv("AWS_REGION") });
const keyId = mustEnv("JOIN_STATE_KEY_ARN");

function context(subjectKey: string, attemptKey: string) {
  // Encryption context is visible in CloudTrail. Use opaque values, never PII.
  return { purpose: "connect-chat-join-v1", subjectKey, attemptKey };
}

export async function sealJoin(
  join: JoinMaterial,
  subjectKey: string,
  attemptKey: string,
): Promise<string> {
  const plaintext = Buffer.from(JSON.stringify(join), "utf8");
  if (plaintext.byteLength > 3_072) throw new Error("join payload too large");

  const result = await kms.send(new EncryptCommand({
    KeyId: keyId,
    Plaintext: plaintext,
    EncryptionContext: context(subjectKey, attemptKey),
  }));
  if (!result.CiphertextBlob) throw new Error("KMS returned no ciphertext");
  return Buffer.from(result.CiphertextBlob).toString("base64");
}

export async function openJoin(
  ciphertext: string,
  subjectKey: string,
  attemptKey: string,
): Promise<JoinMaterial> {
  const result = await kms.send(new DecryptCommand({
    KeyId: keyId,
    CiphertextBlob: Buffer.from(ciphertext, "base64"),
    EncryptionContext: context(subjectKey, attemptKey),
  }));
  if (!result.Plaintext) throw new Error("KMS returned no plaintext");
  const parsed = JSON.parse(Buffer.from(result.Plaintext).toString("utf8"));
  return validateJoinV1(parsed);
}

export async function opaqueSubject(rawSubject: string): Promise<string> {
  // Implement with KMS GenerateMac or an HMAC key retrieved from a managed
  // secret at cold start. Plain SHA-256 permits guessing low-entropy IDs.
  return keyedIndexHmac("connect-chat-subject-v1", rawSubject);
}
```

Set `joinExpiresAtEpoch` below the verified Participant-token recovery window.
**LIVE VERIFY:** exact token validity, whether the same join material can create
a replacement connection after a full reload, KMS plaintext limits, and the
installed SDK inputs/outputs. Never log plaintext/ciphertext, put it in an
analytics event, or expose the table through a general administration API.

## StartChat admission and recovery

The public contract contains business input, not AWS routing identifiers:

```ts
type StartChatRequest = {
  requestId: string;              // one UUID per intentional start action
  displayName: string;
  initialMessage?: string;
  resumeConversationId?: string;  // opaque application ID
};

type StartChatResponse = {
  conversationId: string;         // opaque application ID; never ContactId
  startChatResult: {
    ContactId: string;
    ParticipantId: string;
    ParticipantToken: string;
  };
  featurePermissions: {
    MESSAGING_MARKDOWN: boolean;
    ATTACHMENTS: boolean;
  };
};
```

Admission sequence:

1. Resolve the signed web subject; enforce same-origin/CSRF policy, request/body
   limits, abuse controls, and per-subject plus network rate limits.
2. Validate a closed schema. Normalize display name and initial plain text.
3. Canonicalize admitted input and compute a server-keyed HMAC
   `requestFingerprint`. Do not store a plain hash of display name or message
   content: low-entropy PII can be guessed offline.
4. Claim or replay the start attempt with a conditional write.
5. Resolve an optional persistent source only through the ownership table.
6. Call `StartChatContact` with server-configured instance/flow and the stable
   service client token.
7. Validate the complete result, encrypt it, atomically complete the attempt,
   and return `Cache-Control: no-store`.
8. Record safe operation/request IDs, class, latency, and retry count without
   request content or tokens.

```ts
import { randomUUID } from "node:crypto";
import {
  ConnectClient,
  StartChatContactCommand,
} from "@aws-sdk/client-connect";

const connect = new ConnectClient({
  region: mustEnv("AWS_REGION"),
  maxAttempts: 4,
});

export async function admitStart(
  subject: WebSubject,
  input: StartChatRequest,
): Promise<StartChatResponse> {
  validateClosedStartRequest(input);
  await enforceAdmission(subject, input);

  const subjectKey = await opaqueSubject(subject.stableOpaqueId);
  const attemptKey = `REQUEST#${validateUuid(input.requestId)}`;
  const requestFingerprint = await keyedIndexHmac(
    "connect-chat-request-v1",
    canonicalJson(input),
  );
  const claim = await attempts.claim(
    subjectKey,
    attemptKey,
    requestFingerprint,
  );

  if (claim.kind === "CONFLICT") throw httpError(409, "requestId reused");
  if (claim.kind === "BUSY") throw retryable409(1);
  if (claim.kind === "COMPLETE") {
    if (claim.joinExpiresAtEpoch <= nowEpoch()) {
      throw httpError(410, "active recovery expired");
    }
    if (!claim.conversationKey) throw httpError(503, "recovery state incomplete");
    return toPublicResponse(
      await openJoin(claim.encryptedJoin, subjectKey, attemptKey),
      claim.conversationKey,
    );
  }

  const persistent = input.resumeConversationId
    ? await conversations.resolveAuthorizedResume(
        subjectKey,
        input.resumeConversationId,
        nowEpoch(),
      )
    : undefined;

  if (claim.clientToken && (
    !claim.clientTokenRetryUntilEpoch ||
    nowEpoch() >= claim.clientTokenRetryUntilEpoch
  )) {
    await attempts.requireReconciliation(claim.lease, "client-token-window-ended");
    throw httpError(409, "start outcome requires reconciliation");
  }

  // Derive once, persist issuance/deadline atomically, and reuse only inside
  // the live-verified idempotency window after an ambiguous failure.
  const issuedAt = claim.clientTokenIssuedAtEpoch ?? nowEpoch();
  const clientToken = claim.clientToken ?? await keyedServiceClientToken(
    subjectKey,
    attemptKey,
  );
  const retryUntil = claim.clientTokenRetryUntilEpoch ??
    verifiedClientTokenRetryDeadline(issuedAt);
  await attempts.persistClientToken(claim.lease, {
    clientToken,
    clientTokenIssuedAtEpoch: issuedAt,
    clientTokenRetryUntilEpoch: retryUntil,
  });

  let join: JoinMaterial;
  try {
    const result = await deadline(8_000, () => connect.send(
      new StartChatContactCommand({
        InstanceId: mustEnv("CONNECT_INSTANCE_ID"),
        ContactFlowId: mustEnv("CONNECT_CHAT_FLOW_ID"),
        ClientToken: clientToken,
        ParticipantDetails: {
          DisplayName: normalizeDisplayName(input.displayName),
        },
        ...(input.initialMessage
          ? { InitialMessage: {
              ContentType: "text/plain",
              Content: validateInitialText(input.initialMessage),
            } }
          : {}),
        SupportedMessagingContentTypes: ["text/plain", "text/markdown"],
        ...(persistent
          ? { PersistentChat: {
              SourceContactId: persistent.sourceContactId,
              RehydrationType: persistent.rehydrationType,
            } }
          : {}),
      }),
    ));

    join = validateJoinV1({
      v: 1,
      ContactId: result.ContactId,
      ParticipantId: result.ParticipantId,
      ParticipantToken: result.ParticipantToken,
    });
  } catch (error) {
    const classification = classifyConnectError(error);
    await attempts.fail(claim.lease, classification);
    metric("ChatStartFailed", 1, { class: classification.safeClass });
    throw toSafeHttpError(error, classification);
  }

  // The service has accepted this contact. From here on, never classify a KMS
  // or DynamoDB error as a Connect failure and never replace clientToken.
  const conversationKey = claim.conversationKey ?? randomUUID();
  try {
    // Persist the accepted IDs before encryption so an encryption failure can
    // be reconciled. This write retains the original client token and window.
    await attempts.recordAccepted(claim.lease, {
      contactId: join.ContactId,
      conversationKey,
    });

    const joinExpiresAtEpoch = verifiedJoinExpiry(nowEpoch());
    const encrypted = await sealJoin(join, subjectKey, attemptKey);

    // Implement with DynamoDB TransactWriteItems across both tables: condition
    // on this lease, complete the attempt, and create the owned conversation.
    await attempts.completeAndCreateConversation(claim.lease, conversations, {
      subjectKey,
      conversationKey,
      contactId: join.ContactId,
      encryptedJoin: encrypted,
      joinExpiresAtEpoch,
      conversationExpiresAtEpoch: verifiedConversationExpiry(nowEpoch()),
    });
    metric("ChatStartSucceeded", 1);
    return toPublicResponse(join, conversationKey);
  } catch (error) {
    // Best effort only: the primary write path may itself be unavailable. A
    // retry reuses the exact attempt/client token inside its verified window;
    // after that window the attempt becomes RECONCILE, never a fresh start.
    await attempts.recordPostStartFailureBestEffort(claim.lease, {
      contactId: join.ContactId,
      conversationKey,
      safeClass: classifyPostStartError(error),
    }).catch(() => undefined);
    metric("ChatStartPostAcceptanceFailure", 1, {
      class: classifyPostStartError(error),
    });
    throw httpError(503, "chat recovery setup pending");
  }
}

```

**LIVE VERIFY:** `StartChatContactCommand` field names and constraints,
`ClientToken` idempotency behavior/window, accepted content types, error classes,
timeouts, Participant token validity, and IAM resource-level support. Compile
this skeleton against the pinned installed SDK. Do not widen IAM because an
illustrative ARN fails. `recordAccepted` and the transaction are explicit
storage contracts, not SDK helpers. If the state store is unavailable after
Connect accepts the contact, return a safe retryable response and reconcile by
the original attempt/token; do not call `StartChatContact` under a new token.

### Recovery endpoint and page reload

The browser may retain only non-secret `requestId` and opaque
`resumeConversationId` in session storage. It must not put Participant or
connection tokens in local/session storage.

`POST /api/chat/recover` repeats subject/CSRF/admission checks, reads the same
attempt, verifies `COMPLETE` plus `joinExpiresAtEpoch`, decrypts for the same
subject, and returns `no-store`. Enable this path only after a sandbox test proves
that the selected ChatJS/Participant versions can recover with the same join
material. Otherwise return `410` and explain the product behavior; do not create
a second active contact silently.

A transient in-page socket failure is not page reload and not persistent chat.
ChatJS reconnects the existing session; the UI enters `reconnecting`, prevents
duplicate actions, then reconciles transcript items. Persistent chat starts a
new contact only after the prior contact ended and rehydration is ready.

## Customer ChatJS adapter

Keep rendering independent from the global `connect` surface. Pin ChatJS and
renderer dependencies; call `setGlobalConfig` once before creating sessions.

```ts
import "amazon-connect-chatjs";

type ChatState =
  | "connecting"
  | "connected"
  | "reconnecting"
  | "ending"
  | "ended"
  | "failed";

connect.ChatSession.setGlobalConfig({
  region: mustBuildEnv("CONNECT_REGION"),
  features: {
    messageReceipts: {
      shouldSendMessageReceipts: true,
      throttleTime: 5_000,
    },
  },
});

export async function createCustomerAdapter(
  join: StartChatResponse["startChatResult"],
  ui: CustomerChatPort,
) {
  const items = new Map<string, TranscriptItem>();
  const session = connect.ChatSession.create({
    chatDetails: {
      contactId: join.ContactId,
      participantId: join.ParticipantId,
      participantToken: join.ParticipantToken,
    },
    options: { region: mustBuildEnv("CONNECT_REGION") },
    type: "CUSTOMER",
    disableCSM: false,
  });

  const reconcile = (item?: TranscriptItem) => {
    if (!item?.Id) return;
    items.set(item.Id, item);
    ui.render([...items.values()].sort(byAbsoluteTime));
  };

  const syncTranscript = async () => {
    let nextToken: string | undefined;
    for (let page = 0; page < 20; page += 1) {
      const result = await session.getTranscript({
        scanDirection: "BACKWARD",
        sortOrder: "ASCENDING",
        maxResults: 100,
        ...(nextToken ? { nextToken } : {}),
      });
      for (const item of result.data?.Transcript ?? []) reconcile(item);
      nextToken = result.data?.NextToken;
      if (!nextToken) return;
    }
    throw new Error("transcript pagination bound exceeded");
  };

  session.onConnectionEstablished(async () => {
    ui.state("connected");
    await syncTranscript();
    ui.flushPermittedQueuedActions();
  });
  session.onConnectionBroken(() => ui.state("reconnecting"));
  session.onMessage(({ data }) => reconcile(data));
  session.onTyping(({ data }) => ui.typing(data?.DisplayName));
  session.onEnded(() => ui.state("ended"));

  ui.state("connecting");
  try {
    await session.connect();
  } catch (error) {
    ui.state("failed");
    ui.error(safeParticipantError(error));
    throw error;
  }

  return {
    async sendText(text: string) {
      ui.require("connected");
      return ui.oneFlight("message", () => session.sendMessage({
        contentType: "text/plain",
        message: validateText(text),
      }));
    },

    async sendFile(file: File) {
      ui.require("connected");
      validateAttachment(file);
      const localId = crypto.randomUUID();
      ui.upload(localId, "uploading");
      try {
        const result = await session.sendAttachment({
          attachment: file,
          metadata: { localId },
        });
        ui.upload(localId, "awaiting-authoritative-item");
        return result;
      } catch (error) {
        ui.upload(localId, "failed");
        throw safeParticipantError(error);
      }
    },

    async endByCustomer() {
      ui.state("ending");
      await session.disconnectParticipant();
      ui.state("ended");
    },
  };
}
```

Register handlers before/around `connect()` so early events are not lost. On
reconnect, keep the same contact/session, preserve composer text, and repaginate
to repair missed or replayed delivery. Deduplicate by transcript item `Id`, not
timestamp, display name, or text. Keep one logical send in flight; a successful
local send is not proof of delivery/read. If the installed send API exposes a
client token, use a stable one for retry; otherwise reconcile before offering a
retry. **LIVE VERIFY:** the exact event/method surface of the pinned ChatJS build.

Render plain text, sanitized Markdown, attachments, events, and only explicitly
supported interactive schemas. Default external links to `https:`, and reject
protocol-relative, slash/backslash, control-character, `javascript:`, and
`data:` ambiguity. Unknown content becomes an inert unsupported-item notice.
Provide keyboard/focus/live-region behavior, reduced motion, high contrast,
200-percent zoom, narrow safe-area layout, and stable long-transcript scrolling.

## Attachments

Enable attachment storage and chat attachment policy in the Connect instance.
Allow `PUT` and `GET` from the exact customer and agent origins; do not use a
public bucket or wildcard production origin. Apply short retention only to the
known staging prefix, never the whole Connect bucket. The bundled snapshot says
Connect attachment buckets do not support S3 Object Lock.

ChatJS owns this transaction:

```text
StartAttachmentUpload(name, type, size, connection token)
  -> presigned URL + attachment ID + required headers
PUT exact bytes to that URL with every returned header
CompleteAttachmentUpload(attachment ID)
  -> wait for the authoritative attachment transcript item
```

Starting the upload or completing the `PUT` is not success. Model `validating`,
`starting`, `uploading`, `completing`, `awaiting-authoritative-item`, `complete`,
`rejected`, `abandoned`, and `failed`. Treat URL/headers as credentials. Validate
name, configured extension/type, size, and connection state before starting;
scanner/content inspection remains authoritative. Downloads must be inert safe
links, not inline execution based only on claimed MIME. Revoke object URLs.

For an optional scanner, use a Lambda in the same account and Region. Return
only the documented `APPROVED` or `REJECTED` status. In the bundled snapshot,
Connect retries throttle/general invocation failures up to three times for a
maximum of 60 seconds, then rejects; rejected or unscannable files are deleted
from staging and final locations. **LIVE VERIFY:** current retry behavior,
supported types/sizes, scanner invocation policy, CORS, storage integration,
and S3/KMS service-principal permissions.

## Persistent chat semantics

- Persistence is selected at `StartChatContact` **or** by the flow/API
  association path, never both for the same new contact.
- Only ended contacts can rehydrate. The bundled snapshot advises waiting
  30-60 seconds for asynchronous transcript generation.
- `ENTIRE_PAST_SESSION` uses the initial contact ID of the prior session.
- `FROM_SEGMENT` uses the authorized ended segment from which history begins.
- A persistent chat is a new contact with new Participant join material. Never
  reuse an expired Participant token as identity.
- Fetch past transcript with the returned `NextToken`, subsequent requests in
  `BACKWARD` direction, and a loop bound. The snapshot does not support
  `StartPosition`/contact filters for past persistent-chat items.
- Contact links are cumulative. Store and reconcile the chain; do not assume one
  `ContactId` represents the full customer journey.

The ownership table may be populated by contact events or message streaming,
but neither delivery path is a durable identity. Use the signed subject and
periodic reconciliation. Do not accept `SourceContactId` directly from the
browser.

## Agent custom CCP adapter

Approve the exact agent-app HTTPS origin for the Connect instance. Keep the CCP
iframe mounted for the complete agent session. Streams uses the agent's Connect
browser session; it is not an IAM client.

```ts
import "amazon-connect-streams";

const container = document.getElementById("ccp");
if (!container) throw new Error("missing stable CCP container");

connect.core.initCCP(container, {
  ccpUrl: mustBuildEnv("CONNECT_CCP_URL"),
  region: mustBuildEnv("CONNECT_REGION"), // required for chat media setup
  loginPopup: true,
  loginPopupAutoClose: true,
  softphone: { allowFramedSoftphone: true, disableRingtone: false },
  pageOptions: {
    enableAudioDeviceSettings: true,
    enablePhoneTypeSettings: true,
  },
});

const contactSubscriptions = new Map<string, connect.Subscription[]>();

connect.contact((contact) => {
  if (contact.getType() !== connect.ContactType.CHAT) return;
  const contactId = contact.getContactId();
  if (contactSubscriptions.has(contactId)) return;

  const subscriptions = [
    contact.onIncoming(() => renderOffer(contactId, {
      accept: () => oneFlight(
        contactId,
        () => new Promise<void>((resolve, reject) =>
          contact.accept({ success: resolve, failure: reject }),
        ),
      ),
    })),
    contact.onConnected(async () => {
      // The pinned declaration returns BaseConnection even for a CHAT contact;
      // narrow only after the runtime contact-type guard above.
      const connection = contact.getAgentConnection() as connect.ChatConnection;
      const agentChat = await connection.getMediaController();
      attachAgentChatAdapter(contactId, agentChat);
      renderCurrentSnapshot(contactId, contact.getState());
    }),
    contact.onEnded(() =>
      renderCurrentSnapshot(contactId, contact.getState())),
  ];
  contactSubscriptions.set(contactId, subscriptions);

  contact.onDestroy(() => {
    for (const subscription of contactSubscriptions.get(contactId) ?? []) {
      subscription.unsubscribe();
    }
    contactSubscriptions.delete(contactId);
    destroyAgentChatAdapter(contactId);
    removeContactUi(contactId);
  });
});
```

`connect.contact` reports restored as well as new contacts. Key state by contact
ID, register once, reread current snapshots in handlers, and make reducers and
actions idempotent. Every mutation needs pending/success/failure behavior. End
or clear agent contacts through Streams; customer-only
`disconnectParticipant()` is unavailable by design. Call
`connect.core.terminate()` only for a real runtime teardown.

Any application-owned cross-window bridge must check the exact
`event.origin`, expected `event.source`, and a closed versioned schema, and must
reply to an exact target origin. Do not copy the legacy Chat Interface listener.
Gate each action with both the agent's Connect permission and current contact
state; UI hiding is not authorization. **LIVE VERIFY:** pinned Streams/ChatJS
compatibility, CCP URL/auth mode, browser/privacy support, security-profile
permission names, and agent contact APIs.

## Trust boundaries

| Boundary | Capability | Controls |
|---|---|---|
| Public browser -> backend | Signed anonymous/authenticated session | Same-origin and CSRF policy, closed schema, body/time limits, WAF, per-subject/network rate limits, no client routing IDs, `no-store` |
| Backend -> Connect | Short-lived workload role, SigV4 | Fixed account/Region/instance/flow, least-privilege verified action/resources, SDK deadline/retry, CloudTrail |
| Backend -> state/KMS | Workload role | Conditional writes, table SSE, application-layer KMS ciphertext, TTL, opaque encryption context, no general read API |
| Customer -> Participant | Participant then connection token | Memory where practical, expiry, no logs/storage/analytics/URLs/cross-tenant return |
| Customer/agent -> attachment S3 | Presigned URL and required headers | Exact CORS, private bucket, scanner, safe filename/download, no credential logging |
| Agent parent -> CCP iframe | Connect authenticated session/cookies | Approved exact origin, source+origin+schema validation, CSP/frame policy, stable iframe |
| Connect -> scanner/storage/events | Service/resource policies | Source account/instance where supported, least privilege, KMS/S3 policy, DLQ, replay and dedupe |
| All planes -> telemetry | Logs, events, metrics, traces | Data inventory, redaction, retention, encrypted destinations, restricted readers, deletion evidence |

Safe operational fields generally include correlation/request ID, contact ID
where policy permits, operation/plane, content type, byte-size bucket, state,
latency, retry count, error class, build/browser version, queue ID, event time,
and ingestion time. Never log message text, transcripts, display names, contact
attributes, phone/email/profile data, tokens, authorization payloads, CCP
cookies, or presigned URLs/headers.

## Failure and idempotency matrix

| Failure | Required behavior |
|---|---|
| Duplicate start click/request | Same subject/key/hash replays one encrypted result; changed body conflicts; pending UI and lease prevent parallel starts. |
| Timeout after Connect may accept | Mark retryable/ambiguous, preserve the service token, reacquire lease, repeat/reconcile the same logical attempt; never mint a new token. |
| Throttling/retryable service error | SDK jittered retry with capped attempts, elapsed deadline, stable token, and bounded concurrency; alert when sustained. |
| Validation/auth/quota/config error | Do not retry unchanged. Return safe class/correlation ID; retain AWS request ID internally; fix authorization/config/capacity. |
| Attempt store unavailable | Fail closed before calling Connect unless an existing lease proves the call already began; never bypass idempotency state. |
| KMS encrypt fails after start | Preserve retryable attempt/contact metadata without plaintext; retry encryption under the lease. Do not return untracked join material. Escalate if token recovery expires. |
| Full page reload | Recover encrypted join only for the same subject and verified token window; otherwise `410`, no second active contact. Offer persistent resume only after end/readiness. |
| In-page socket loss | Same ChatJS session enters reconnecting; no new start; freeze/queue deliberately; repaginate/dedupe after restore. |
| Participant credential expires | End active-recovery path. Do not silently create a contact. If owned contact ended, offer a new persistent start when ready. |
| Message send ambiguous | Do not infer delivery/read. Reconcile transcript/receipts before retry; use an installed-API client token only if supported. |
| Attachment start succeeds, PUT fails | Mark failed/abandoned; do not complete. Retry only while exact presigned request remains valid, otherwise start a new operation. |
| PUT succeeds, complete fails | Retain attachment ID ephemerally, boundedly retry complete, never display as sent before authoritative item. |
| Scanner rejects/errors | Safe rejected state, no raw scanner output; monitor invocation/retry/rejection and documented cleanup. |
| Duplicate/out-of-order event | Dedupe outer event ID or documented compound fallback; preserve raw; upsert by event time with bounded lateness; ignore additive fields/types. |
| Missing `COMPLETED` | Reconcile stale disconnected/ACW state; the bundled snapshot documents this chat edge case when an agent goes offline without clearing. |
| Duplicate Streams snapshot | Map by contact ID, register once, reread snapshots, one-flight mutations, unsubscribe/destroy adapters. |
| Popup blocked/session expires | Explain recovery action, avoid popup loops, retain stable iframe, emit redacted auth-state telemetry. |
| Page unload | Do not rely on asynchronous unload cleanup. Only explicit customer end calls `disconnectParticipant`; reconcile abandoned contacts server-side. |

## Observability and operational model

Choose each source for its semantics:

- Admission/client telemetry: starts, validation/rate rejection, dependency
  latency, reconnects, transcript repair, upload phases, origin/schema rejects.
- `AWS/Connect` CloudWatch metrics: successful starts, active-chat quota use and
  breaches, flow errors/fatal errors, queue size/capacity/longest wait.
- EventBridge contact events: initiated, queued, connected, disconnected,
  completed, and updates. They are best effort and unordered.
- Contact records: authoritative per-contact/chain reconciliation, agent first
  response, turn counts, transfers, ACW, and corrections.
- CloudTrail: who/what called public Connect APIs. It is not an ordered contact
  lifecycle stream.

Event consumer pattern:

```text
EventBridge envelope
  -> reject wrong account/Region/instance at first line
  -> archive the original envelope in a versioned, access-controlled bucket
     (use Object Lock/WORM only when explicitly configured and required)
  -> conditional dedupe by outer event ID
  -> parse known fields, preserve event + ingestion time
  -> upsert contact/conversation state
  -> emit safe counters/latencies
  -> reconcile gaps/stale states separately
```

Consumers must accept unknown fields and event types. Correlate chains through
initial/previous/related identifiers, not only contact ID. Do not rely solely on
`COMPLETED`; reconcile missing completion/ACW cases.

Alarm on sustained admission error/latency, dependency throttling, WAF/rate
rejection spikes, active-chat quota percentage, quota breaches, flow errors,
queue capacity/longest wait, event queue age, DLQ depth, reconciliation lag,
scanner failures/rejections, and reconnect failure. Pair every alarm with volume,
a dashboard, owner, and runbook. **LIVE VERIFY:** exact metric names,
dimensions, statistics, periods, quota thresholds, and retention.

## Conservative CDK v2 foundation

This stack creates application-owned foundations only: state, encryption,
admission API, scanner code location, event queue/consumer, archive/audit
buckets, CloudTrail, and base alarms. It intentionally does **not** create or
mutate the Connect instance, associate attachment storage/scanner, publish a
flow, configure allowed origins, or claim exact IAM scoping. Those operations
need target-specific review and live service-model verification.

Build Lambda assets into the three supplied directories before synthesis. Pass
an explicitly supported Lambda runtime and a pre-verified list of IAM resource
ARNs for `connect:StartChatContact`; never make the stack guess.

```ts
import * as path from "node:path";
import * as cdk from "aws-cdk-lib";
import { Construct } from "constructs";
import * as apigw from "aws-cdk-lib/aws-apigateway";
import * as cloudtrail from "aws-cdk-lib/aws-cloudtrail";
import * as cloudwatch from "aws-cdk-lib/aws-cloudwatch";
import * as dynamodb from "aws-cdk-lib/aws-dynamodb";
import * as events from "aws-cdk-lib/aws-events";
import * as targets from "aws-cdk-lib/aws-events-targets";
import * as iam from "aws-cdk-lib/aws-iam";
import * as kms from "aws-cdk-lib/aws-kms";
import * as lambda from "aws-cdk-lib/aws-lambda";
import * as lambdaEvents from "aws-cdk-lib/aws-lambda-event-sources";
import * as logs from "aws-cdk-lib/aws-logs";
import * as s3 from "aws-cdk-lib/aws-s3";
import * as sqs from "aws-cdk-lib/aws-sqs";

export interface PublicWebChatFoundationProps extends cdk.StackProps {
  readonly publicOrigin: string;              // exact https origin
  readonly agentOrigin: string;               // exact https origin
  readonly connectInstanceId: string;
  readonly connectInstanceArn: string;
  readonly connectContactFlowId: string;
  readonly connectStartChatResources: string[]; // LIVE VERIFY
  readonly attachmentStagingPrefix: string;     // exact known prefix only
  readonly lambdaRuntime: lambda.Runtime;        // LIVE VERIFY current support
  readonly lambdaAssetRoot: string;
}

export class PublicWebChatFoundation extends cdk.Stack {
  constructor(
    scope: Construct,
    id: string,
    props: PublicWebChatFoundationProps,
  ) {
    super(scope, id, props);

    requireExactHttpsOrigin(props.publicOrigin);
    requireExactHttpsOrigin(props.agentOrigin);
    if (!props.attachmentStagingPrefix ||
        props.attachmentStagingPrefix.startsWith("/") ||
        !props.attachmentStagingPrefix.endsWith("/") ||
        props.attachmentStagingPrefix.includes("..") ||
        props.attachmentStagingPrefix.includes("//")) {
      throw new Error(
        "attachmentStagingPrefix must be one exact relative prefix ending in /",
      );
    }
    if (props.connectStartChatResources.length === 0) {
      throw new Error("provide live-verified StartChatContact IAM resources");
    }

    const stateKey = new kms.Key(this, "StateKey", {
      enableKeyRotation: true,
      removalPolicy: cdk.RemovalPolicy.RETAIN,
    });

    const attempts = new dynamodb.Table(this, "StartAttempts", {
      partitionKey: { name: "subjectKey", type: dynamodb.AttributeType.STRING },
      sortKey: { name: "attemptKey", type: dynamodb.AttributeType.STRING },
      billingMode: dynamodb.BillingMode.PAY_PER_REQUEST,
      encryption: dynamodb.TableEncryption.CUSTOMER_MANAGED,
      encryptionKey: stateKey,
      pointInTimeRecoverySpecification: {
        pointInTimeRecoveryEnabled: true,
      },
      timeToLiveAttribute: "expiresAtEpoch",
      removalPolicy: cdk.RemovalPolicy.RETAIN,
    });

    const conversations = new dynamodb.Table(this, "Conversations", {
      partitionKey: { name: "subjectKey", type: dynamodb.AttributeType.STRING },
      sortKey: { name: "conversationKey", type: dynamodb.AttributeType.STRING },
      billingMode: dynamodb.BillingMode.PAY_PER_REQUEST,
      encryption: dynamodb.TableEncryption.CUSTOMER_MANAGED,
      encryptionKey: stateKey,
      pointInTimeRecoverySpecification: {
        pointInTimeRecoveryEnabled: true,
      },
      timeToLiveAttribute: "expiresAtEpoch",
      removalPolicy: cdk.RemovalPolicy.RETAIN,
    });

    const attachmentBucket = new s3.Bucket(this, "AttachmentBucket", {
      blockPublicAccess: s3.BlockPublicAccess.BLOCK_ALL,
      enforceSSL: true,
      encryption: s3.BucketEncryption.S3_MANAGED,
      versioned: true,
      removalPolicy: cdk.RemovalPolicy.RETAIN,
      cors: [{
        allowedOrigins: [props.publicOrigin, props.agentOrigin],
        allowedMethods: [s3.HttpMethods.GET, s3.HttpMethods.PUT],
        allowedHeaders: ["*"],
      }],
      lifecycleRules: [{
        id: "ExpireAttachmentStagingOnly",
        prefix: props.attachmentStagingPrefix,
        expiration: cdk.Duration.days(1),
        noncurrentVersionExpiration: cdk.Duration.days(1),
      }],
    });

    const rawEvents = new s3.Bucket(this, "RawContactEvents", {
      blockPublicAccess: s3.BlockPublicAccess.BLOCK_ALL,
      enforceSSL: true,
      encryption: s3.BucketEncryption.S3_MANAGED,
      versioned: true,
      removalPolicy: cdk.RemovalPolicy.RETAIN,
    });
    // Versioning and RETAIN do not make this bucket immutable. If policy needs
    // WORM retention, enable and govern S3 Object Lock when the bucket is first
    // created, then validate retention/legal-hold and deletion behavior.

    const auditBucket = new s3.Bucket(this, "Audit", {
      blockPublicAccess: s3.BlockPublicAccess.BLOCK_ALL,
      enforceSSL: true,
      encryption: s3.BucketEncryption.S3_MANAGED,
      versioned: true,
      removalPolicy: cdk.RemovalPolicy.RETAIN,
    });

    new cloudtrail.Trail(this, "Trail", {
      bucket: auditBucket,
      enableFileValidation: true,
      includeGlobalServiceEvents: true,
      isMultiRegionTrail: true,
    });

    const commonEnvironment = {
      ATTEMPTS_TABLE: attempts.tableName,
      CONVERSATIONS_TABLE: conversations.tableName,
      JOIN_STATE_KEY_ARN: stateKey.keyArn,
      CONNECT_INSTANCE_ID: props.connectInstanceId,
      CONNECT_INSTANCE_ARN: props.connectInstanceArn,
      CONNECT_CHAT_FLOW_ID: props.connectContactFlowId,
      EXPECTED_PUBLIC_ORIGIN: props.publicOrigin,
    };

    const startFunction = new lambda.Function(this, "StartFunction", {
      runtime: props.lambdaRuntime,
      handler: "index.handler",
      code: lambda.Code.fromAsset(
        path.join(props.lambdaAssetRoot, "chat-start"),
      ),
      timeout: cdk.Duration.seconds(12),
      memorySize: 512,
      tracing: lambda.Tracing.ACTIVE,
      environmentEncryption: stateKey,
      environment: commonEnvironment,
    });
    attempts.grantReadWriteData(startFunction);
    conversations.grantReadWriteData(startFunction);
    stateKey.grantEncryptDecrypt(startFunction);
    startFunction.addToRolePolicy(new iam.PolicyStatement({
      actions: ["connect:StartChatContact"],
      resources: props.connectStartChatResources,
    }));

    const accessLogs = new logs.LogGroup(this, "ApiAccessLogs", {
      retention: logs.RetentionDays.ONE_MONTH,
      removalPolicy: cdk.RemovalPolicy.RETAIN,
    });
    const api = new apigw.RestApi(this, "ChatApi", {
      endpointTypes: [apigw.EndpointType.REGIONAL],
      deployOptions: {
        metricsEnabled: true,
        tracingEnabled: true,
        loggingLevel: apigw.MethodLoggingLevel.ERROR,
        dataTraceEnabled: false,
        throttlingBurstLimit: 40, // LIVE VERIFY from load/abuse model
        throttlingRateLimit: 20,  // LIVE VERIFY from load/abuse model
        accessLogDestination: new apigw.LogGroupLogDestination(accessLogs),
        accessLogFormat: apigw.AccessLogFormat.jsonWithStandardFields({
          caller: false,
          user: false,
          requestTime: true,
          httpMethod: true,
          ip: true,
          protocol: true,
          resourcePath: true,
          responseLength: true,
          status: true,
        }),
      },
    });
    const chat = api.root.addResource("api").addResource("chat");
    const integration = new apigw.LambdaIntegration(startFunction, {
      proxy: true,
      allowTestInvoke: false,
    });
    chat.addResource("start").addMethod("POST", integration, {
      authorizationType: apigw.AuthorizationType.NONE,
    });
    chat.addResource("recover").addMethod("POST", integration, {
      authorizationType: apigw.AuthorizationType.NONE,
    });
    // NONE means the Lambda must enforce signed session, same-origin/CSRF,
    // closed input, and abuse policy. Route /api through the existing public
    // CDN for same-origin use. Add a regional WAF after live rate-rule review.

    const scanner = new lambda.Function(this, "AttachmentScanner", {
      runtime: props.lambdaRuntime,
      handler: "index.handler",
      code: lambda.Code.fromAsset(
        path.join(props.lambdaAssetRoot, "attachment-scanner"),
      ),
      timeout: cdk.Duration.seconds(20), // below verified Connect deadline
      memorySize: 1024,
      tracing: lambda.Tracing.ACTIVE,
    });
    attachmentBucket.grantRead(scanner);
    scanner.addPermission("AllowConnectInvoke", {
      principal: new iam.ServicePrincipal("connect.amazonaws.com"),
      sourceAccount: this.account,
      sourceArn: props.connectInstanceArn,
    });

    const eventDlq = new sqs.Queue(this, "ContactEventDlq", {
      encryption: sqs.QueueEncryption.SQS_MANAGED,
      retentionPeriod: cdk.Duration.days(14),
    });
    const eventDeliveryDlq = new sqs.Queue(this, "ContactEventDeliveryDlq", {
      // SSE-SQS lets EventBridge deliver without a customer-key policy. If a
      // CMK is required, explicitly grant events.amazonaws.com on that key.
      encryption: sqs.QueueEncryption.SQS_MANAGED,
      retentionPeriod: cdk.Duration.days(14),
    });
    const eventQueue = new sqs.Queue(this, "ContactEvents", {
      encryption: sqs.QueueEncryption.SQS_MANAGED,
      visibilityTimeout: cdk.Duration.minutes(2),
      retentionPeriod: cdk.Duration.days(4),
      deadLetterQueue: { queue: eventDlq, maxReceiveCount: 5 },
    });

    const eventConsumer = new lambda.Function(this, "EventConsumer", {
      runtime: props.lambdaRuntime,
      handler: "index.handler",
      code: lambda.Code.fromAsset(
        path.join(props.lambdaAssetRoot, "contact-event-consumer"),
      ),
      timeout: cdk.Duration.seconds(30),
      memorySize: 512,
      tracing: lambda.Tracing.ACTIVE,
      environmentEncryption: stateKey,
      environment: {
        CONVERSATIONS_TABLE: conversations.tableName,
        RAW_EVENTS_BUCKET: rawEvents.bucketName,
        EXPECTED_INSTANCE_ARN: props.connectInstanceArn,
      },
    });
    conversations.grantReadWriteData(eventConsumer);
    rawEvents.grantPut(eventConsumer);
    eventConsumer.addEventSource(new lambdaEvents.SqsEventSource(eventQueue, {
      batchSize: 10,
      reportBatchItemFailures: true,
    }));

    new events.Rule(this, "ContactEventRule", {
      eventPattern: {
        source: ["aws.connect"],
        detailType: ["Amazon Connect Contact Event"],
        // LIVE VERIFY the current detail path before narrowing by instance ARN.
        // The consumer rejects a mismatched instance before any state change.
      },
      targets: [new targets.SqsQueue(eventQueue, {
        deadLetterQueue: eventDeliveryDlq,
        maxEventAge: cdk.Duration.hours(2),
        retryAttempts: 12,
      })],
    });

    new cloudwatch.Alarm(this, "StartErrors", {
      metric: startFunction.metricErrors({ period: cdk.Duration.minutes(5) }),
      threshold: 1,
      evaluationPeriods: 1,
      treatMissingData: cloudwatch.TreatMissingData.NOT_BREACHING,
    });
    new cloudwatch.Alarm(this, "ContactEventDlqNotEmpty", {
      metric: eventDlq.metricApproximateNumberOfMessagesVisible({
        period: cdk.Duration.minutes(1),
      }),
      threshold: 1,
      evaluationPeriods: 1,
      treatMissingData: cloudwatch.TreatMissingData.NOT_BREACHING,
    });
    new cloudwatch.Alarm(this, "ContactEventDeliveryDlqNotEmpty", {
      metric: eventDeliveryDlq.metricApproximateNumberOfMessagesVisible({
        period: cdk.Duration.minutes(1),
      }),
      threshold: 1,
      evaluationPeriods: 1,
      treatMissingData: cloudwatch.TreatMissingData.NOT_BREACHING,
    });
    new cloudwatch.Alarm(this, "ContactEventOldestMessage", {
      metric: eventQueue.metricApproximateAgeOfOldestMessage({
        period: cdk.Duration.minutes(1),
      }),
      threshold: 300,
      evaluationPeriods: 2,
      treatMissingData: cloudwatch.TreatMissingData.NOT_BREACHING,
    });
    new cloudwatch.Alarm(this, "ChatQuotaBreached", {
      metric: new cloudwatch.Metric({
        namespace: "AWS/Connect",
        metricName: "ChatsBreachingActiveChatQuota", // LIVE VERIFY
        dimensionsMap: {
          InstanceId: props.connectInstanceId,
          MetricGroup: "Chats",
        },
        statistic: "Sum",
        period: cdk.Duration.minutes(1),
      }),
      threshold: 1,
      evaluationPeriods: 1,
      treatMissingData: cloudwatch.TreatMissingData.NOT_BREACHING,
    });

    new cdk.CfnOutput(this, "ChatApiId", { value: api.restApiId });
    new cdk.CfnOutput(this, "AttachmentBucketName", {
      value: attachmentBucket.bucketName,
    });
    new cdk.CfnOutput(this, "ScannerFunctionArn", {
      value: scanner.functionArn,
    });
  }
}

function requireExactHttpsOrigin(value: string): void {
  const url = new URL(value);
  if (url.protocol !== "https:" || url.username || url.password ||
      url.pathname !== "/" || url.search || url.hash) {
    throw new Error(`expected exact HTTPS origin, got ${value}`);
  }
}
```

Before applying this stack:

- compile it against the pinned CDK v2 version and supported Lambda runtime;
- inspect the synthesized template and IAM policies;
- provide only live-verified `StartChatContact` resources, or stop if the
  current action requires a different resource model;
- determine whether Connect can use the created bucket/key/prefix and add the
  exact current service/bucket/KMS policy before association;
- confirm scanner source ARN/account constraints and timeout;
- add WAF rate/bot rules from the actual abuse/load model;
- configure the existing CDN to route `/api/*` without caching request/response
  bodies and to preserve the chosen cookie/CSRF contract;
- add alarm notification destinations and runbook links;
- do not deploy Lambda assets that contain placeholder validation, storage, or
  error functions from the code skeletons above.

## Sample modernization and rejection rules

| Local pattern | Decision |
|---|---|
| Chat Interface 1.0.0 / React 16-era UI with ChatJS `^3.0.3` assumptions | Behavior reference only. Rebuild/modernize state, renderer, accessibility, dependencies, and adapter; test against pinned ChatJS. |
| Legacy global Chat Interface `message` listener | Reject. It lacks exact origin/source validation and reads the wrong event layer. |
| Browser-selected instance, flow, attributes, or `SourceContactId` | Reject. The backend owns routing and history authorization. |
| Browser AWS credentials for customer chat | Reject. Use the scoped backend role. |
| Raw Participant attachment example | Keep the three-phase invariant; add status/deadline/abort checks, validation, credential secrecy, phase state, scanner UX, and cleanup. Prefer ChatJS. |
| Direct Participant SDK as the default UI transport | Reject unless a measured need justifies owning connection, reconnect, transcript, events, receipts, and attachment state. |
| Streams global/callback API | Wrap in a typed adapter; pin versions, register once, key by contact ID, one-flight actions, and clean teardown. |
| Mechanical Streams-to-Workspace-SDK method replacement | Reject. Provider lifecycle, routes, events, and Promise/callback semantics differ. |
| Floating CDN/package versions or untested ChatJS/Streams combinations | Reject. Pin the compatibility graph and run browser/live tests. |
| Old message-streaming sample using CDK v1, SDK v2, and Node.js 14 | Reject as deployable production code. Rebuild with current CDK/SDK/runtime plus encryption, exact CORS, DLQ, consistent TTL, idempotency, cleanup, constant-time verification, and redacted logs. |
| Tutorial `console.*` statements containing agent/session/contact data | Replace with structured redacted telemetry and retention/access policy. |

## Test and release gates

### Static and policy

- Pin and record ChatJS, Streams, renderer, SDK v3, CDK v2, and runtime versions.
- Type-check/lint/unit-test all code; synthesize and inspect IaC.
- Validate bucket/KMS/Lambda/EventBridge/SQS/CloudTrail policies, exact CORS,
  staging-only lifecycle, encryption, retention, DLQ, alarms, and retained data.
- Simulate backend/scanner roles with positive and forbidden calls. Test the
  actual least-privileged Connect agent profile, not an administrator.

### Backend and state

- Closed schema, origin/CSRF, display/message bounds, fixed routing IDs, rate
  limits, safe errors, and no-store behavior.
- Same key/body replay, changed-body conflict, concurrent claims, expired lease,
  ambiguous timeout, KMS failure, join expiry, and table outage.
- Cross-subject resume/recovery denial, raw-contact-ID rejection, not-ended and
  not-ready source rejection, correct entire/segment selection.
- Log/trace snapshots prove no PII, content, token, ciphertext, or presigned data
  leaks.

### Customer browser

- Starting, connecting, active, reconnecting, upload phases, ending, ended,
  failed, reload-recovery, and persistent-resume states.
- Early, duplicate, replayed, and out-of-order transcript/socket items; bounded
  `NextToken`; receipts/typing/event handling; unknown schema/content.
- Markdown/XSS/URL corpus, malformed interactive payloads, filenames/MIME/size,
  safe download, object-URL revocation, CSP, and origin rejection.
- Keyboard, focus return, live regions, screen reader, reduced motion, high
  contrast, 200-percent zoom, mobile safe areas, and long transcripts.

### Agent browser

- Approved-origin CCP bootstrap, popup blocked/recovered, session expiry,
  restored contact at startup, duplicate callback, one-flight accept/action,
  agent chat/attachment, end/ACW/clear, cleanup, and logout teardown.
- Reject wrong origin, right origin/wrong source, wrong schema, and wildcard
  response target. Test actual supported browsers/privacy modes.

### Failure injection and eventing

- Backend delay after service acceptance, throttling, transient service error,
  invalid flow, quota breach, conditional-write conflict, KMS latency/error.
- Offline/online during connect/message/transcript/each attachment phase,
  duplicate WebSocket items, and expired credential.
- Scanner timeout/malformed/explicit reject, duplicate/out-of-order/unknown
  event, SQS redelivery, partial batch failure, DLQ replay, archive failure, and
  missing-completion reconciliation.

### AWS sandbox proof

- Start from the exact public origin and prove no AWS credentials or selectable
  production instance/flow reach the browser.
- Observe initiated -> queued -> connected; accept in the embedded CCP as the
  least-privileged agent; exchange and end from each side in separate tests.
- Upload representative allowed types; prove exact CORS, all three phases,
  scanner approve/reject, safe download, and documented cleanup.
- Break the network and prove reconnect without a second contact and without
  duplicate transcript items.
- Reload and prove the selected active-recovery policy. If enabled, prove same
  subject, valid join material, and no token storage; otherwise prove safe `410`.
- End, wait at least the bundled 30-60 second guidance, start a new owned
  persistent chat, and prove new join material, expected linkage, and paginated
  history for each selected rehydration type.
- Correlate one contact through redacted app telemetry, CloudTrail, CloudWatch,
  EventBridge, raw archive, conversation map, and contact records.

### Capacity and release

- Verify live quotas and run an authorized ramp below them. Measure start
  latency/error, queue wait, active-chat percentage, agent concurrency,
  reconnect, attachment, scanner, and consumer lag.
- Release to a bounded canary origin/traffic slice with dashboards/runbooks.
- Roll back application builds independently; restore/re-publish previous
  known-good flow content under change control. Never "roll back" by deleting
  transcript, attachment, event, or audit evidence.
- A unit/Storybook pass is insufficient. Release requires a real routed sandbox
  contact, security-negative tests, failure recovery, and observable cleanup.

## Live-verification register

Do not remove these gates from an implementation plan:

- `StartChatContact` members, client-token semantics/window, errors, content
  types, timeouts, Participant token validity, and service endpoints;
- Connect IAM action/resource/condition support, scanner invocation constraints,
  service-linked roles, bucket/KMS policies, and security-profile permissions;
- Region/channel/attachment/scanner/persistence availability and current quotas;
- supported attachment types/sizes, CORS requirements, staging/final behavior,
  scanner retry/deletion, and Object Lock constraints;
- ChatJS, Streams, CCP authentication, browser/privacy, and package compatibility;
- EventBridge envelope/detail path and delivery behavior; CloudWatch metric names,
  dimensions, periods, statistics, and retention; contact-record reconciliation;
- supported CDK v2/Lambda runtime, construct properties, WAF limits, CloudTrail
  behavior, and all synthesized policies.

## Packaged evidence

- [ChatJS skill](../SKILL.md)
- [Chat, Tasks, and customer UI field guide](../../../references/repositories/chat-tasks-ui-field-guide.md)
- [Execution planes and authentication](../../../references/repositories/execution-planes-and-authentication.md)
- [Version drift, gaps, and testing](../../../references/repositories/version-drift-gaps-and-testing.md)
- [Streams and custom CCP skill](../../amazon-connect-streams-ccp/SKILL.md)
- [Security and IAM skill](../../amazon-connect-security-and-iam/SKILL.md)
- [Metrics and events skill](../../amazon-connect-metrics-and-events/SKILL.md)
- [Instance and channels skill](../../amazon-connect-instance-and-channels/SKILL.md)
- [API automation skill](../../amazon-connect-api-automation/SKILL.md)
- [Enable attachments](../../../references/aws-docs/administrator-guide/pages/0040-enable-attachments-to-share-files.md)
- [Attachment scanning](../../../references/aws-docs/administrator-guide/pages/0041-set-up-attachment-scanning.md)
- [API-started chat](../../../references/aws-docs/administrator-guide/pages/0095-start-chats-in-your-applications-by-using-connect-customer-apis.md)
- [Persistent chat](../../../references/aws-docs/administrator-guide/pages/0109-enable-persistent-chat.md)
- [Embed a custom CCP](../../../references/aws-docs/administrator-guide/pages/0235-embed-a-custom-ccp.md)
- [Contact events](../../../references/aws-docs/administrator-guide/pages/0527-contact-events.md)
- [CloudWatch metrics](../../../references/aws-docs/administrator-guide/pages/0548-monitor-cloudwatch-metrics.md)
- [CloudTrail](../../../references/aws-docs/administrator-guide/pages/0549-logging-service-api-calls.md)
