# Execution planes and authentication

Amazon Connect integrations fail in confusing ways when code uses a valid token
against the wrong plane. Classify every operation before choosing a package or
credential.

## Plane map

| Plane | Typical clients | Authentication | Representative operations |
|---|---|---|---|
| AWS management/control | AWS SDK `ConnectClient`, `QConnectClient`, `LexModelsV2Client`, CDK | SigV4 temporary or long-lived AWS credentials governed by IAM | `SearchContacts`, `DescribeContact`, `StartChatContact`, `StartWebRTCContact`, resource CRUD |
| Agent Workspace / CCP runtime | `amazon-connect-streams`, `@amazon-connect/*` workspace clients | Existing Connect browser session plus trusted iframe/`MessagePort` host | Agent state, contact accept/transfer/clear, hold, app launch, runtime email/file/AI messages |
| Participant runtime | ChatJS or AWS SDK Connect Participant client | `ParticipantToken` exchanged for `ConnectionToken`; bearer token, not normal application IAM | Message/event send, transcript, attachments, participant disconnect, WebSocket URL |
| Media | Connect RTC for agent softphone; Chime SDK for customer web calling | Contact signaling context or Chime attendee `JoinToken` | SDP/ICE/signaling, device selection, audio session, media telemetry |

The same word can occur in more than one plane. For example, a control-plane
`StartChatContact` creates the contact, while Participant APIs operate the
customer session and Streams operates the agent session.

## Control-plane browser credentials

The AI Lab demonstrates a browser-only administrative/test application. Its
flow is:

```text
Identity Center authorize endpoint
  -> authorization code + stored PKCE verifier/state
  -> SSO OIDC CreateToken
  -> SSO ListAccounts / ListAccountRoles
  -> SSO GetRoleCredentials
  -> temporary access key + secret + session token
  -> ordinary SigV4 AWS SDK v3 clients
```

The essential callback checks are shown below. Keep the OIDC access token and
PKCE material out of URLs, logs, and durable browser storage.

```ts
const expectedState = sessionStorage.getItem("oidc_state");
if (!expectedState || state !== expectedState) {
  throw new Error("Security error: state mismatch");
}

const verifier = sessionStorage.getItem("oidc_code_verifier");
if (!verifier) throw new Error("Missing PKCE verifier");

const token = await new SSOOIDCClient({ region }).send(
  new CreateTokenCommand({
    clientId,
    clientSecret,
    grantType: "authorization_code",
    code,
    redirectUri,
    codeVerifier: verifier,
  }),
);
```

Source evidence: `ai-agents-lab-amazon-connect@003610e50859/src/auth/oidc-client.ts`
and `src/credentials/sso-client.ts`.

The SSO portal APIs carry `accessToken` in their request and do not use the
eventual role credentials. Once `GetRoleCredentials` returns, include all three
credential fields when constructing service clients:

```ts
const connect = new ConnectClient({
  region,
  credentials: {
    accessKeyId: role.accessKeyId,
    secretAccessKey: role.secretAccessKey,
    sessionToken: role.sessionToken,
  },
});
```

Do not expose broad AWS credentials to arbitrary third-party scripts in the
browser. Constrain the Identity Center permission set, enforce CSP, avoid
untrusted dependencies, and prefer a backend when the user does not need direct
AWS access.

## Agent Workspace and CCP trust

Streams relies on the agent's authenticated Connect browser session. It embeds a
CCP iframe and registers/uses approved origins; it does not hand an AWS access key
to application code.

The modern SDK adds a provider abstraction over cross-context messaging. A
client such as `AgentClient` makes a route request through the provider proxy:

```ts
const { provider } = AmazonConnectApp.init({
  onCreate: async ({ context }) => {
    const agent = new AgentClient(context.provider);
    const name = await agent.getName();
    console.info(`Workspace app created for ${name}`);
  },
  onDestroy: async () => {},
});
```

Use the actual `provider` from the app or service lifecycle. Calling modern
clients without a provider is deprecated. Do not substitute an AWS SDK
credential object; the provider speaks workspace routes, not SigV4.

Important defenses in revision `f6f3f1516e17`:

- `site/src/proxy/site-proxy.ts` checks expected origin before accepting a port.
- `app-manager/src/host/iframe-runner.ts` checks `event.source` and exact or
  regional origin.
- `core/src/proxy/channel-manager.ts` validates provider identity before routing.
- `core/src/messaging/downstream-message-sanitizer.ts` removes request/response
  payloads from downstream log records.

When writing any replacement `postMessage` bridge, require all three:

```ts
if (event.source !== expectedWindow) return;
if (event.origin !== expectedOrigin) return;
if (!isExpectedMessage(event.data)) return;
```

The old Chat Interface listener in
`amazon-connect-chat-interface@40df506f4bc3/src/components/Chat/ChatInterface.js`
does not perform these checks and should not be copied.

## Participant token exchange

Only a trusted backend should call `StartChatContact`; the browser receives the
minimum result needed to join:

```json
{
  "ContactId": "...",
  "ParticipantId": "...",
  "ParticipantToken": "..."
}
```

ChatJS exchanges `ParticipantToken` through `CreateParticipantConnection` and
then uses the returned `ConnectionToken` for Participant requests. Its internal
AWS SDK client supplies empty access-key fields because Participant authentication
is bearer-based:

```js
const participant = new ConnectParticipantClient({
  region,
  endpoint,
  credentials: { accessKeyId: "", secretAccessKey: "" },
});

await participant.send(new SendMessageCommand({
  ConnectionToken: connectionToken,
  ContentType: "text/plain",
  Content: "Hello",
}));
```

Source evidence:
`amazon-connect-chatjs@968a552377fe/src/client/client.js`.

Participant and connection tokens are credentials. Never log them, put them in
analytics events, persist them without encryption and expiry, or return them to
another tenant. Presigned attachment URLs have the same sensitivity.

## Chime attendee and Connect RTC credentials

`StartWebRTCContact` returns Chime `Meeting` and `Attendee` data. The attendee
`JoinToken` authorizes that media attendee; it is not an IAM credential and must
not be shared among callers. Construct a Chime session from the response and
discard it at call teardown.

Connect RTC's agent softphone path receives signaling context through Streams.
ICE/TURN credentials are short-lived media credentials. Revision
`a2fba3277fde/src/credential_resolver.ts` detects a contact-provided ICE URL from
a different region and fetches same-region credentials through the supplied
transport callback.

## Logging rules by plane

Safe operational fields usually include operation name, request ID, contact ID
when policy permits, timing, channel, state transition, content type, byte size,
and retry count. Redact or omit:

- AWS secrets, session tokens, Identity Center access tokens, authorization codes,
  PKCE verifiers, participant/connection tokens, Chime join tokens, ICE passwords;
- message bodies, prompts, transcripts, evaluation justifications, phone numbers,
  email addresses, and customer profile values unless explicitly required and
  governed as customer content;
- presigned attachment URLs and HTTP headers returned with upload metadata.

Log the plane and operation together. “Connect request failed” is insufficient
to distinguish CCP runtime, Participant, Connect control-plane, Q, or media
failures.
