# AI Agents Lab field guide

Source snapshot: `ai-agents-lab-amazon-connect@003610e50859`.

The repository is a browser-only React/Vite engineering lab for Amazon Connect
AI Agents. It obtains temporary AWS credentials through IAM Identity Center,
calls AWS SDK v3 services directly, visualizes Q in Connect spans, runs scripted
chat/voice conversations, provisions a Lex/Q test path, and evaluates contacts
using Contact Lens output. It is not a multi-tenant production console.

## Implemented service commands

Actual command construction was found for:

```text
Connect:
  ListInstances, DescribeInstance, SearchContacts, DescribeContact
  StartChatContact, StartWebRTCContact, AssociateBot
  ListContactFlows, CreateContactFlow, UpdateContactFlowContent
  ListInstanceStorageConfigs

Connect Participant:
  CreateParticipantConnection, SendMessage, DisconnectParticipant

QConnect:
  ListAssistants, ListSpans, ListAIAgents, GetAIAgent, GetAIPrompt, GetAssistant

Connect evaluations:
  CreateEvaluationForm, ActivateEvaluationForm, SearchEvaluationForms
  StartContactEvaluation, DescribeContactEvaluation

Lex V2:
  ListBots, CreateBot, CreateBotLocale, BuildBotLocale, DescribeBotLocale
  ListBuiltInIntents, CreateIntent, CreateBotVersion
  CreateBotAlias, ListBotAliases

Supporting services:
  SSO/OIDC, STS, IAM simulation, S3, Polly, Bedrock Runtime, resource tagging
```

`SearchSessions`, `ListRealtimeContactAnalysisSegmentsV2`, and
`ListContactEvaluations` appear in documentation or permission declarations but
are not constructed in the source. Do not claim those workflows are implemented.

## Authentication architecture

The application uses:

```text
Authorization Code + PKCE
  -> Identity Center OIDC access token
  -> accounts and roles available to the user
  -> temporary role credentials
  -> direct SigV4 browser clients
```

The implementation validates OIDC `state`, stores verifier/state only in
`sessionStorage`, and holds the OIDC token through its token store. SSO portal
requests use the OIDC bearer token; service clients use role credentials.

For a production derivative:

- Register exact redirect URIs for deployed origins, not only the local
  `http://127.0.0.1:5173/oauth/callback` used by the stack.
- Do not expose a confidential client secret as though it were protectable in a
  browser. The stack registers a public client; treat returned secret material
  accordingly and verify current Identity Center requirements.
- Restrict the permission set to the enabled lab features.
- Enforce CSP and dependency integrity because the SPA holds AWS credentials.
- Clear OIDC and role credentials on logout/expiry and distinguish an expired SSO
  access token from an expired role session.
- Development Vite proxies for SSO/OIDC CORS are local-development behavior, not
  a deployment architecture.

## Workspace discovery

The app discovers Connect instances across selected regions and lists Q
assistants. Persist only stable IDs plus account and region:

```ts
type WorkspaceIdentity = {
  accountId: string;
  region: string;
  instanceId: string;
  assistantId: string;
};
```

Never use an instance alias alone as a cross-account key. Recreate clients when
the user changes account, role, region, or credentials.

## Contact to Q session resolution

`src/contacts/contacts-client.ts` uses `SearchContacts` and `DescribeContact`.
The session ARN comes from `Contact.WisdomInfo.SessionArn`; AI-agent metadata
comes from `Contact.WisdomInfo.AiAgents`. `src/sessions/session-resolver.ts`
parses the ARN and builds a parent/child span tree.

```ts
const contact = await connect.send(new DescribeContactCommand({
  InstanceId: instanceId,
  ContactId: contactId,
}));

const sessionArn = contact.Contact?.WisdomInfo?.SessionArn;
if (!sessionArn) throw new Error("Contact has no AI Agents session ARN");

const sessionId = sessionArn.slice(sessionArn.lastIndexOf("/") + 1);
```

Parse ARNs with a tested helper in production; the compact example shows the
data relationship, not every partition/resource format.

## Paginating spans

The repository caps pagination at 50 pages, supports cancellation, and retries
throttling. A portable core:

```ts
async function listSpans({ client, assistantId, sessionId, signal }) {
  const spans = [];
  let nextToken;

  for (let page = 0; page < 50; page += 1) {
    if (signal?.aborted) throw new DOMException("Aborted", "AbortError");

    const response = await client.send(new ListSpansCommand({
      assistantId,
      sessionId,
      nextToken,
    }), { abortSignal: signal });

    spans.push(...(response.spans ?? []));
    nextToken = response.nextToken;
    if (!nextToken) return spans;
  }

  throw new Error("ListSpans exceeded the safety page limit");
}
```

The mapped fields include span/parent IDs, name/type/status/timestamps, agent
ARN/name/type/version/use case, model, max tokens, temperature, finish reasons,
input/output/cache tokens, time to first token, input/output messages, system
instructions, and prompt identity/version.

Treat prompt text, messages, tool arguments/results, and knowledge citations as
customer-sensitive content. Default exports should redact or omit them.

## Waterfall construction

Normalize timestamps before visualization and preserve orphans rather than
discarding them:

```ts
function buildSpanTree(spans) {
  const nodes = new Map(spans.map((span) => [span.spanId, {
    span,
    children: [],
  }]));
  const roots = [];

  for (const node of nodes.values()) {
    const parent = node.span.parentSpanId && nodes.get(node.span.parentSpanId);
    (parent ? parent.children : roots).push(node);
  }
  return roots;
}
```

Calculate duration from timestamps only when both are valid and end is not
before start. Use `originRequestId`/`requestId` for diagnostics, not as a
parent-child substitute.

## Resolve agent and prompt versions

`src/test-harness/agent-client.ts`:

1. Lists `SELF_SERVICE` and `ORCHESTRATION` agents.
2. Retrieves the selected assistant.
3. Gets the versioned AI agent.
4. Resolves the versioned AI prompt for system instructions.

Keep ARNs and versions together in exported tests. A name alone is not enough to
reproduce behavior after a new version is published.

## Chat harness

`src/test-harness/chat-client.ts` implements a raw Participant session without
ChatJS:

```ts
const start = await connect.send(new StartChatContactCommand({
  InstanceId: instanceId,
  ContactFlowId: contactFlowId,
  ParticipantDetails: { DisplayName: "Test Customer" },
  Attributes: { testRunId },
}));

const connection = await participant.send(
  new CreateParticipantConnectionCommand({
    ParticipantToken: start.ParticipantToken,
    Type: ["WEBSOCKET", "CONNECTION_CREDENTIALS"],
  }),
);

const socket = new WebSocket(connection.Websocket?.Url);
const connectionToken = connection.ConnectionCredentials?.ConnectionToken;
if (!connectionToken) throw new Error("Participant connection lacks token");

await participant.send(new SendMessageCommand({
  ConnectionToken: connectionToken,
  ContentType: "text/plain",
  Content: "I need help with my booking",
}));
```

The Participant service uses the connection token as bearer authentication. The
SDK object may still demand placeholder credential fields; those fields are not
the session authority.

For a product UI, prefer ChatJS's reconnection, transcript, event, and attachment
handling. The raw implementation is valuable for deterministic test harnesses.

## Voice harness

`src/test-harness/voice-client.ts` calls `StartWebRTCContact`, normalizes its
meeting/attendee data into a Chime `MeetingSessionConfiguration`, creates a
`DefaultMeetingSession`, registers observers and volume indicators, binds an
audio element, starts input/media, and enforces a 15-second start timeout.

Manual tests use push-to-talk. Scripted tests synthesize customer audio with
Polly, inject it turn by turn, and use silence detection to decide when the agent
has finished. Preserve these invariants:

- One call state machine per run: idle → connecting → in-call → ending → idle,
  with an explicit error state.
- Register observers before starting media.
- Stop every input track and remove audio nodes/elements on all exits.
- Wait for media stop or a teardown deadline before the next batch iteration.
- Do not equate “silence detected” with semantic completion; retain timeout and
  test-script stop conditions.

## Script and batch model

The YAML format is intentionally small:

```yaml
name: "Booking happy path"
turns:
  - customer: "I need a flight"
  - customer: "London to Paris next Friday"
    variations:
      - "Book London to Paris for next Friday"
```

Repository validation constrains name length, 1–50 turns, and customer text
length. Batch execution supports 1–1000 iterations and concurrency 1–50, with
live adjustment and graceful stop. A derivative should also specify:

- maximum wall-clock duration and cost;
- account/region/instance/flow/agent/prompt versions;
- seed or selected variation for reproducibility;
- per-run contact ID and termination reason;
- bounded retry rules that do not duplicate contacts after ambiguous failures;
- cleanup and export even when the batch is canceled.

Bedrock variation generation is one model call over the full conversation.
Validate returned YAML/JSON, deduplicate variations, preserve the original, and
store the configured model ID and temperature.

## Imperative Lex/Q/flow setup

`src/test-harness/setup-manager.ts` performs a real provisioning sequence:

```text
find or create Lex bot
create locale and wait for readiness
find built-in Q in Connect intent and create it
build locale and poll build status
create bot version and alias
tag resources
AssociateBot with Connect
create or update the test contact flow
```

The included `src/test-harness/flow-template.json` enables logging and Contact
Lens analytics, creates a Wisdom session, sets contact data, connects the Lex
bot, and sets a Polly voice.

Do not rerun this sequence blindly. Reconcile by stable tags/IDs, preserve
unowned resources, poll explicit states with deadlines, and expose a plan before
publishing a flow or changing an existing alias.

## Contact Lens transcript hydration

The lab implements post-contact S3 retrieval, not real-time analysis.
`src/evaluations/contact-lens-client.ts`:

1. Describes the contact.
2. Parses the S3 bucket from a recording location.
3. Builds date/channel candidates such as
   `Analysis/Chat/YYYY/MM/DD/` and `Analysis/Voice/ivr/YYYY/MM/DD/`.
4. Tries the exact analysis object key.
5. Falls back to `ListObjectsV2` by contact prefix.
6. Excludes redacted variants in its fallback and parses `Transcript`.
7. Accepts `ParticipantRole` or older `ParticipantId`, skips event rows, sorts by
   absolute time or offset.

```ts
function parseTranscript(jsonText) {
  const root = JSON.parse(jsonText);
  if (!Array.isArray(root.Transcript)) {
    throw new Error("Contact Lens JSON missing Transcript array");
  }

  return root.Transcript
    .filter((turn) => turn.Type !== "EVENT" && turn.Content?.trim())
    .map((turn) => ({
      role: turn.ParticipantRole ?? turn.ParticipantId,
      text: turn.Content.trim(),
      at: turn.AbsoluteTime
        ? Date.parse(turn.AbsoluteTime)
        : Number(turn.BeginOffsetMillis ?? 0),
    }))
    .filter((turn) => ["AGENT", "CUSTOMER", "SYSTEM"].includes(turn.role))
    .sort((a, b) => a.at - b.at);
}
```

S3 analysis creation is eventually consistent. Return an explicit
`awaiting_analysis` state and retry with a bounded schedule rather than treating
`NoSuchKey` as permanent failure.

## Automated evaluations

The repository creates a tagged evaluation form with automated evaluation,
activates it, searches forms, starts a contact evaluation, polls/describes it,
and maps form/question scores plus GenAI justifications.

An evaluation pipeline should persist:

```text
contact ID, evaluation ID, form ID/version, activation state
agent/prompt/model identifiers, transcript source object and version if known
start/completion timestamps, aggregate score, per-question answer/score
justification, errors, retry count, and software version
```

Use least privilege and customer-data controls: transcript, score, and
justification can all contain sensitive content. “Pass ≥ 90%” is the lab's UI
convention, not an Amazon Connect universal threshold.

## IAM simulation

`src/settings/permissions-checker.ts` calls STS `GetCallerIdentity`, derives the
IAM principal ARN from an assumed-role ARN, and invokes
`SimulatePrincipalPolicy` in batches of 50 actions. Simulation is diagnostic:

- It does not prove a resource policy, SCP, permissions boundary, session policy,
  KMS policy, or service condition will allow the live request.
- An action listed in the registry is not proof that the app implements it.
- A successful simulation is not authorization to mutate production.

Report simulated and live validation separately.

## Testing assets

The project uses Vitest/jsdom/fast-check, Playwright for a browser demo, Jest/CDK
assertions for infrastructure, mocked AWS clients, and live browser/AWS flows.
Unit tests prove parsing/state logic; only live runs prove Identity Center CORS,
IAM, Connect routing, Participant WebSocket, Chime media, Contact Lens delivery,
and evaluation completion.

