# Chat, Tasks, and customer UI field guide

Source snapshots:

- `amazon-connect-chatjs@968a552377fe`, package `5.1.1`.
- `amazon-connect-chat-interface@40df506f4bc3`, package `1.0.0`.
- `amazon-connect-taskjs@0385177a4e91`, package `2.1.0`.

ChatJS is the Participant transport/session library. Chat Interface is an older
React rendering layer over ChatJS. TaskJS extends Streams for agent-side Task
contacts. They solve different parts of an experience and do not provision
queues, flows, task templates, or chat widgets in the Connect control plane.

## End-to-end chat sequence

```text
browser -> trusted backend: authenticated request to start chat
backend -> Connect control plane: StartChatContact (SigV4/IAM)
backend -> browser: ContactId, ParticipantId, ParticipantToken
browser -> Participant: CreateParticipantConnection
Participant -> browser: WebSocket URL and ConnectionToken
browser <-> Participant: messages/events/transcript/attachments
Connect -> agent: routed contact handled through Streams/Agent Workspace
browser -> Participant: DisconnectParticipant when customer ends chat
```

Never call `StartChatContact` from unauthenticated arbitrary browser input using
embedded AWS credentials. On the backend, allowlist the instance and flow,
validate attributes and display name, impose abuse controls, generate a request
correlation ID, and return only the participant join material.

## Public start admission and idempotency

An anonymous chat endpoint is also a paid-resource and contact-center capacity
endpoint. Put it behind WAF/bot controls and a backend admission layer. Enforce
limits at several keys—network/IP, signed anonymous browser or authenticated
subject, tenant/site, destination, and active-contact count—because any one key
can be rotated or shared. Apply message and attachment budgets after admission
as well.

Keep instance, flow, queue/routing policy, supported content types, and allowed
attributes in server configuration. Normalize the accepted request, compute a
server-keyed HMAC fingerprint, and bind one idempotency key to exactly that
normalized request and subject:

```ts
type StartIntent = {
  idempotencyKey: string;
  subjectKey: string; // account ID or server-issued anonymous-session ID
  displayName: string;
  attributes: Record<string, string>;
};

async function startChat(intent: StartIntent) {
  const input = normalizeAndAllowlist(intent); // closed schema and size caps
  await admission.assertWithinLimits(input.subjectKey, requestIp());

  const key = keyedHash(`${input.subjectKey}\0${input.idempotencyKey}`);
  const requestFingerprint = await keyedRequestHmac(canonicalJson(input));
  const claim = await starts.claimOrRead(key, requestFingerprint, {
    ttlSeconds: 900,
  });

  if (claim.requestFingerprint !== requestFingerprint) {
    throw conflict("idempotency mismatch");
  }
  if (claim.state === "COMPLETE") return decryptJoinMaterial(claim.envelope);
  if (claim.state === "IN_PROGRESS" && !claim.leaseOwned) return accepted();

  const result = await connect.send(new StartChatContactCommand({
    InstanceId: CHAT_INSTANCE_ID,
    ContactFlowId: CHAT_FLOW_ID,
    ParticipantDetails: { DisplayName: input.displayName },
    Attributes: input.attributes,
    ClientToken: stableServiceClientToken(key),
    SupportedMessagingContentTypes: ALLOWED_CONTENT_TYPES,
  }));

  const join = pickJoinMaterial(result); // ContactId, ParticipantId, ParticipantToken
  await starts.complete(key, requestFingerprint, encryptJoinMaterial(join));
  return join;
}
```

`claimOrRead`, encryption, and the stable service-token derivation are
application responsibilities. Match `ClientToken` format/lifetime and all
request members to the installed SDK model; do not assume the illustrative
helper output is accepted. A conditional pending record plus the same service
client token makes a timeout-after-submit retry safe where the live API honors
that token. Persist the token's issuance time and verified retry deadline; after
an ambiguous attempt reaches that deadline, fail closed for reconciliation
instead of issuing a new token. Never bind the same key to changed attributes.
Use KMS `GenerateMac` or a managed server-side HMAC key for request/subject
fingerprints; plain SHA-256 of low-entropy names or message text permits offline
guessing.

For anonymous continuity, issue a random opaque cookie marked `Secure`,
`HttpOnly`, and an appropriate `SameSite` value; store only a keyed hash as the
lookup key. It proves possession of that browser cookie, not legal identity.
Rotate it after start/resume and atomically re-key the state record (or retain a
short-lived, one-use alias from the prior keyed hash), reject cross-site
requests, and add an accessible fallback for customers blocked by bot checks or
cookies. Do not log the cookie, participant token, connection token, or
encrypted envelope.

## Minimal customer ChatJS session

```ts
import "amazon-connect-chatjs";

type StartChatResult = {
  ContactId: string;
  ParticipantId: string;
  ParticipantToken: string;
};

connect.ChatSession.setGlobalConfig({
  region: "us-west-2",
  features: {
    messageReceipts: {
      shouldSendMessageReceipts: true,
      throttleTime: 5_000,
    },
  },
});

const response = await fetch("/api/chat/start", {
  method: "POST",
  headers: { "content-type": "application/json" },
  body: JSON.stringify({ displayName: "Customer" }),
});
if (!response.ok) throw new Error(`start chat failed: ${response.status}`);
const details = (await response.json()) as StartChatResult;

const session = connect.ChatSession.create({
  chatDetails: {
    contactId: details.ContactId,
    participantId: details.ParticipantId,
    participantToken: details.ParticipantToken,
  },
  options: { region: "us-west-2" },
  type: "CUSTOMER",
  disableCSM: false,
});

session.onConnectionEstablished(async () => {
  const page = await session.getTranscript({
    scanDirection: "BACKWARD",
    sortOrder: "ASCENDING",
    maxResults: 100,
  });
  renderTranscript(page.data?.Transcript ?? []);
});
session.onMessage(({ data }) => data && renderTranscriptItem(data));
session.onTyping(({ data }) => showTyping(data?.DisplayName));
session.onConnectionBroken((event) => showRecovering(event));
session.onEnded(() => disableComposer());

await session.connect();
await session.sendMessage({
  contentType: "text/plain",
  message: "Hello",
});

// Invoke from an explicit end-chat action, not merely page navigation.
await session.disconnectParticipant();
```

Source evidence: `amazon-connect-chatjs@968a552377fe/README.md` and
`src/core/chatSession.js`.

The actual event surface also includes delivered/read receipts, idle/returned,
participant join/leave, autodisconnect, deep heartbeat, participant
authentication lifecycle, display-name update, chat rehydration, and transcript
update. Subscribe only to events the UI can reconcile; an event is not a reason
to append a duplicate transcript item.

## Transcript pagination and identity

Keep the Participant response's `NextToken` and request more pages until the UI
has enough history or the token is absent. Use transcript item `Id` as the
deduplication key. `AbsoluteTime` is presentation/order data, not a unique key.

```ts
async function loadTranscript(session, maxPages = 20) {
  const items = new Map();
  let nextToken;

  for (let page = 0; page < maxPages; page += 1) {
    const result = await session.getTranscript({
      scanDirection: "BACKWARD",
      sortOrder: "ASCENDING",
      maxResults: 100,
      nextToken,
    });
    for (const item of result.data?.Transcript ?? []) items.set(item.Id, item);
    nextToken = result.data?.NextToken;
    if (!nextToken) break;
  }

  return [...items.values()].sort((a, b) =>
    String(a.AbsoluteTime).localeCompare(String(b.AbsoluteTime))
  );
}
```

Bound pagination so a corrupt token loop cannot run forever.

## Events and receipts

Typing is an event, not a message. ChatJS throttles typing events. For manual
receipt control use `sendMessageReceipt`, and send receipts only for message IDs
actually displayed or delivered:

```ts
await session.sendEvent({
  contentType: "application/vnd.amazonaws.connect.event.typing",
});

await session.sendMessageReceipt({
  event: "read",
  messageId,
});
```

Do not synthesize delivery/read state from local send completion. Successful
`SendMessage` means Participant accepted the request, not that another human read
it.

## Attachment state machine

ChatJS implements all three phases internally:

```ts
const file = fileInput.files?.[0];
if (!file) throw new Error("No file selected");

const upload = await session.sendAttachment({
  attachment: file,
  metadata: { localId: crypto.randomUUID() },
});
console.info("attachment accepted", upload.data?.AttachmentId);
```

Internally, revision `968a552377fe/src/client/client.js` performs:

1. `StartAttachmentUpload` with name, MIME type, size, and connection token.
2. HTTP `PUT` to `UploadMetadata.Url` with every `HeadersToInclude` value.
3. `CompleteAttachmentUpload` with the returned attachment ID.

Download safely:

```ts
const blob = await session.downloadAttachment({ attachmentId });
const objectUrl = URL.createObjectURL(blob);
try {
  renderDownload(objectUrl, safeFileName);
} finally {
  // Revoke only after the renderer no longer needs it.
  URL.revokeObjectURL(objectUrl);
}
```

Treat upload/download URLs and headers as credentials. Validate size, type, and
name before upload; never render an untrusted attachment inline solely because
its MIME type claims to be safe.

## Participant authentication and guides

ChatJS exposes `getAuthenticationUrl`, `cancelParticipantAuthentication`, and
authentication initiated/succeeded/failed/timeout/expired/canceled events. Bind
the redirect URI to an approved value on the backend or Connect configuration;
do not accept an arbitrary redirect destination from chat content.

`describeView({ viewToken })` retrieves a step-by-step guide view. The customer
interface renders `ViewResource` alongside interactive content. Treat the view
token as transient and render only known component schemas.

## Agent chat

Streams supplies a `ChatConnection`; its media controller is the Agent ChatJS
session:

```js
connect.contact((contact) => {
  if (contact.getType() !== connect.ContactType.CHAT) return;

  contact.onConnected(async () => {
    const connection = contact.getAgentConnection();
    const session = await connection.getMediaController();

    session.onMessage(({ data }) => data && renderAgentMessage(data));
    await session.sendMessage({
      contentType: "text/plain",
      message: "Hello, how can I help?",
    });
  });
});
```

For an agent, end the contact through Streams (`contact.destroy()` or the
appropriate contact action). `disconnectParticipant()` belongs to customer
sessions and is intentionally unavailable on the agent session.

## Persistent chat

Persistent chat is configured when the backend invokes `StartChatContact`, not
by reusing an expired Participant token:

```json
{
  "PersistentChat": {
    "SourceContactId": "previous-contact-id",
    "RehydrationType": "ENTIRE_PAST_SESSION"
  }
}
```

Make the backend authorize ownership of `SourceContactId`. A user-controlled
contact ID must never expose another customer's transcript.

## Active-contact reload and recovery

Three mechanisms solve different failures:

1. **Socket interruption in a mounted page**: let ChatJS reconnect and
   reconcile transcript items by ID.
2. **Full page reload while the same contact is active**: explicitly recover
   the original participant join material, create a new ChatJS session and
   Participant connection, then reconcile the transcript. This is optional
   product functionality, not automatic persistent chat.
3. **A later chat after the old contact ended**: call `StartChatContact` for a
   new contact with an authorized `PersistentChat.SourceContactId`; do not reuse
   an old participant token.

A safe reload-capable backend state machine is:

```text
PENDING_START -> ACTIVE -> ENDING -> ENDED
                    |                    |
                    +-> EXPIRED          +-> eligible persistent-history source
```

The `ACTIVE` record contains subject/session binding, contact and participant
IDs, encrypted participant token, creation/expiry bounds, last issued resume
handle, and a short lease. A resume endpoint can return the original join
material only to the bound subject/browser while the record and token are still
valid:

```ts
async function resumeChat(resumeCookie: string, subjectKey: string) {
  const record = await activeChats.readForUpdate(keyedHash(resumeCookie));
  if (!record || record.subjectKey !== subjectKey) throw notFound();
  if (record.state !== "ACTIVE" || record.expiresAt <= Date.now()) throw gone();

  const lease = await activeChats.rotateResumeLease(record.id);
  if (!lease.acquired) throw conflict("resume already in progress");
  return decryptJoinMaterial(record.envelope);
}
```

After the browser recreates the session, it obtains a new connection/WebSocket
through `connect()`, pages the authoritative transcript, deduplicates by item
ID, and discards optimistic state that cannot be reconciled. Test whether a new
connection invalidates an older tab and decide whether the product permits
multiple tabs. Mark the record ended from both client end confirmation and a
trusted backend event/reconciliation path; page unload alone is not reliable.

If the application will not escrow join material, say clearly that a full page
reload cannot resume the active chat safely. Never use indefinite
`localStorage`/IndexedDB bearer-token persistence as an accidental recovery
design. Exact participant-token lifetime, simultaneous-connection behavior,
and active-resume semantics require validation against the live service and
chosen ChatJS version.

## Chat Interface integration modes

The repository supports three meaningful modes:

1. Amazon-hosted widget snippet with console-managed appearance/security.
2. Hosted widget shell loading a custom self-hosted UI bundle.
3. Fully self-hosted Chat Interface using a custom StartChat proxy.

The fully self-hosted global API is:

```html
<div id="chat-root"></div>
<script src="/assets/amazon-connect-chat-interface.js"></script>
<script>
  connect.ChatInterface.init({ containerId: "chat-root" });

  connect.ChatInterface.initiateChat({
    name: "Customer",
    region: "us-west-2",
    apiGatewayEndpoint: "/api/chat/start",
    contactFlowId: "configured-on-server",
    instanceId: "configured-on-server",
    contactAttributes: JSON.stringify({ source: "help-page" }),
    supportedMessagingContentTypes: "text/plain,text/markdown",
    featurePermissions: { ATTACHMENTS: true },
  }, onStarted, onFailed);
</script>
```

Prefer keeping instance and flow selection on the backend even if the legacy API
accepts them from the browser. A custom hosted-widget `customStartChat` callback
must return:

```ts
{
  startChatResult: { ContactId, ParticipantId, ParticipantToken },
  featurePermissions: {
    MESSAGING_MARKDOWN: true,
    ATTACHMENTS: true,
  },
}
```

Without `featurePermissions`, rich messaging and attachments may remain disabled
even when content types were advertised.

## Rich content rendering

`src/components/Chat/datamodel/Model.js` recognizes:

```text
ListPicker, TimePicker, Panel, QuickReply, Carousel, ViewResource
```

The content types include plain text, Markdown, interactive messages/responses,
common document/image/audio/video attachments, and authentication/event types.
Apply these rendering rules:

- Sanitize Markdown/HTML output and hyperlink URLs. The repository uses
  DOMPurify; preserve an equally strong boundary if replacing it.
- Require `https:` for external hyperlinks unless the product explicitly allows
  another scheme. Reject protocol-relative and slash/backslash ambiguities.
- Validate interactive payload shape and cap item/label length before rendering.
- Send the documented action value, not the displayed label, as an interactive
  response.
- Keep keyboard focus, labels, status announcements, and mobile overflow usable.
- Deduplicate optimistic sends against the authoritative transcript item ID.

The legacy global listener in
`src/components/Chat/ChatInterface.js` neither verifies `event.origin` nor
`event.source` and inspects the `MessageEvent` object incorrectly. Replace it
with an explicit contract:

```js
window.addEventListener("message", (event) => {
  if (event.origin !== CHAT_HOST_ORIGIN) return;
  if (event.source !== expectedWidgetWindow) return;
  if (event.data?.type !== "amazon-connect:init-chat") return;
  connect.ChatInterface.initiateChat(
    validateChatInput(event.data.payload),
    onStarted,
    onFailed,
  );
});
```

## TaskJS load order and runtime

TaskJS mutates `connect.Agent.prototype`, so Streams must load first. TaskJS v2
requires Streams v2.2 or later; validate against the actual installed pair.

```html
<script src="amazon-connect-streams.js"></script>
<script src="amazon-connect-task.js"></script>
```

Create a non-templated task using an endpoint returned by the current agent:

```js
connect.agent((agent) => {
  agent.getEndpoints(agent.getAllQueueARNs(), {
    success: ({ endpoints }) => {
      const queue = endpoints.find((x) => x.type === "queue");
      if (!queue) throw new Error("No task-capable queue endpoint");

      agent.createTask({
        name: "Follow up with customer",
        description: "Verify the requested account change",
        endpoint: queue,
        references: {
          CaseLink: {
            type: connect.ReferenceType.URL,
            value: "https://app.example.test/cases/123",
          },
        },
      }, {
        success: ({ contactId }) => console.info("task created", contactId),
        failure: (error) => console.error("task creation failed", error),
      });
    },
    failure: (error) => console.error("endpoint lookup failed", error),
  });
});
```

For a templated task, provide `taskTemplateId`; TaskJS normalizes field casing
and converts a supplied endpoint to `quickConnectId`. `references` support URL,
EMAIL, NUMBER, STRING, and DATE. A non-templated task supports only the subset
accepted by that runtime path, so validate against the configured task behavior.

Task session events:

```js
const taskConnection = contact.getAgentConnection();
const taskSession = await taskConnection.getMediaController();

taskSession.onTransferInitiated(renderEvent);
taskSession.onTransferSucceeded(renderEvent);
taskSession.onTransferFailed(renderEvent);
taskSession.onTaskExpiring(renderEvent);
taskSession.onTaskExpired(renderEvent);
taskSession.onConnectionBroken(showOffline);
taskSession.onConnectionEstablished(showOnline);
```

`agent.listTaskTemplates`, `agent.getTaskTemplate`, and `agent.updateContact` are
callback-style runtime endpoints. TaskJS does not create or administer templates.
Because it patches global prototypes, isolate it behind a small adapter and test
load order instead of importing it throughout an application.
