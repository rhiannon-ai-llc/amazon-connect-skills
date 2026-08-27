# Amazon Connect repository evidence bundle

This bundle captures implemented behavior from the eleven Git repositories that
were present beside this plugin when it was authored. It is intentionally not a
copy of their READMEs. The field guides identify executable surfaces, trust
boundaries, compatibility seams, and places where a repository contains only a
name or permission string rather than an implementation.

Use the repository guides for implementation patterns and the bundled AWS guide
snapshots for service semantics. A repository example proves how that revision
worked; it does not override a newer AWS service model.

## Frozen source census

Paths below are repository-relative source citations. The source repositories do
not need to be distributed with this plugin.

| Repository | Revision | Package snapshot | Main implementation |
|---|---|---|---|
| `AmazonConnectSDK` | `f6f3f1516e174720e15cc7f4cedfe8210bbd520a` (2026-07-24) | `1.0.14` | TypeScript Agent Workspace provider, clients, app hosting, secure proxying |
| `ai-agents-lab-amazon-connect` | `003610e50859c82729fe77651713de22e03e09c8` (2026-07-03) | `0.0.0` application | React/Vite AWS SDK v3 client, Identity Center OIDC, Q traces, test harness, evaluations, CDK v2 |
| `amazon-chime-sdk-component-library-react` | `cd1b3572974ee5cc8e5a4584f3c488a8021a8ca7` (2026-07-30) | `3.13.0` | Generic React meeting UI; no Connect service calls |
| `amazon-chime-sdk-js` | `78e8a23b68f43d274cc191d643f85594e65e348c` (2026-08-13) | `3.33.0` | Generic Chime meeting/media SDK used after `StartWebRTCContact` |
| `amazon-connect-chat-interface` | `40df506f4bc3ff9fa552d449b3ae40ab32880cb5` (2026-02-04) | `1.0.0` | React 16 customer chat UI layered on ChatJS |
| `amazon-connect-chatjs` | `968a552377fe09c6dc9a12fc02b325a3c5dbbdef` (2026-06-05) | `5.1.1` | Connect Participant client, WebSocket session, transcript, attachments, events |
| `amazon-connect-customer-profiles` | `afc641f2d68ab5e301434935b5c958f9899d5997` (2023-05-15) | `1.0.1` | Legacy six-operation agent-app proxy; analyzed but owned by another plugin skill |
| `amazon-connect-message-streaming-examples` | `fb5d659fee5ee14b438c25599608f4b57a1ced90` (2023-05-19) | `1.0.0` | SMS/Facebook/WhatsApp bridge using Connect chat streaming, SNS, Lambda, DynamoDB |
| `amazon-connect-streams` | `1ce0438221685d1b4b16bd00b8f9c847708f7802` (2026-08-21) | `2.29.0` | Embedded CCP, agent/contact runtime API, softphone orchestration, global resiliency |
| `amazon-connect-taskjs` | `0385177a4e9157b668efef11793322ff581c849b` (2026-05-07) | `2.1.0` | Streams prototype extension for task creation, templates, update, task events |
| `connect-rtc-js` | `a2fba3277fde18d74ef8e0beb007253aace98a6c` (2026-08-21) | `1.3.3` | Agent softphone signaling, WebRTC media, device handling, VDI strategies, telemetry |

The census found eleven independent clean repositories, no `.gitmodules`, no
submodules, and no nested `.git` indirection. Repository age matters: the 2023
Customer Profiles and message-streaming samples need modernization before use.

## Route by problem

- For identity and credential boundaries, read
  [execution-planes-and-authentication.md](execution-planes-and-authentication.md).
- For embedded CCP, Streams, Agent Workspace clients, contacts, apps, and global
  resiliency, read [workspace-runtime-field-guide.md](workspace-runtime-field-guide.md).
- For customer/agent chat, rich message rendering, participant attachments, and
  TaskJS, read [chat-tasks-ui-field-guide.md](chat-tasks-ui-field-guide.md).
- For agent softphone RTC versus customer web calling through Chime, read
  [media-rtc-chime-field-guide.md](media-rtc-chime-field-guide.md).
- For Q in Connect AI-agent trace inspection, testing, Lex/Q setup, Contact Lens
  transcripts, and evaluations, read
  [ai-agents-lab-field-guide.md](ai-agents-lab-field-guide.md).
- For SNS message streaming and the two infrastructure examples, read
  [message-streaming-iac-field-guide.md](message-streaming-iac-field-guide.md).
- Before choosing dependencies or claiming coverage, read
  [version-drift-gaps-and-testing.md](version-drift-gaps-and-testing.md).

## What the repositories implement well

| Capability | Evidence-backed implementation |
|---|---|
| Agent runtime | Streams `Agent`, `Contact`, connection subclasses; modern SDK `AgentClient`, `ContactClient`, `VoiceClient` |
| Agent Workspace apps | Modern SDK app/provider lifecycle, app catalog/manager, contact scope, settings, theme, interceptors |
| Customer chat | ChatJS Participant session plus Chat Interface rendering and custom StartChat proxy contract |
| Agent chat | Streams connection to ChatJS media controller |
| Tasks | TaskJS creation, template retrieval, task update, transfer/expiry events |
| Voice | Streams control plus Connect RTC agent softphone; AI Lab customer web calling through Chime |
| Email/files/responses | Modern SDK runtime clients |
| Q/AI agents | Modern SDK runtime messages; AI Lab assistants/agents/prompts/spans/test/evaluation workflow |
| Contact Lens | AI Lab post-contact S3 transcript parsing and automated evaluation |
| Digital channel bridge | SNS chat message streaming to SMS, Facebook, and WhatsApp starter integrations |
| Runtime security | Origin/source/provider validation in modern SDK; CCP origin registration; PKCE in AI Lab |

## What they do not implement

Do not turn string matches into false coverage. The repository set contains no
working implementation for:

- Connect Cases. `connectcases` in Streams is generated AWS service metadata.
- Connect outbound campaign administration or `PutDialRequestBatch`.
  Preview-campaign accept/reject is an agent-runtime feature, not campaign CRUD.
- Complete instance, user, hierarchy, security-profile, queue, hours, prompt,
  routing-profile, flow/module, rule, view, phone-number, or traffic-distribution
  administration.
- Connect analytics APIs such as current/historical metric retrieval,
  forecasting, or capacity planning.
- Real-time Contact Lens segment retrieval. The AI Lab permission registry names
  the operation, but source code never constructs the command.
- CTR or agent-event Kinesis streams, EventBridge Connect events, Firehose, or a
  Connect data lake. The streaming sample handles chat messages published to SNS.
- Full Customer Profiles administration. The legacy client exposes six methods.
- Complete Q knowledge/content/source, guardrail, assistant-association, or AI
  agent lifecycle management.
- An Amazon Connect emulator or LocalStack implementation.
- A production OpenTelemetry, CloudWatch dashboard/alarm, or X-Ray package.

Use the corresponding documentation-driven plugin skills for these areas.

## Evidence discipline

When applying a repository pattern:

1. Name the execution plane and credential type before selecting a client.
2. Record the cited repository revision and source path in design notes.
3. Verify the installed package version and current SDK type definitions.
4. Separate locally observed behavior from live-AWS verification.
5. Treat sample comments such as “production improvement” as an identified gap,
   not as implemented behavior.
6. If an operation occurs only in a permission list, README, generated service
   table, or test fixture, describe it as mentioned rather than implemented.
