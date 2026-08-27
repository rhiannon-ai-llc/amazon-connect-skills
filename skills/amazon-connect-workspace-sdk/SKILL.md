---
name: amazon-connect-workspace-sdk
description: Build, extend, migrate, or troubleshoot Amazon Connect Agent Workspace applications with the modular @amazon-connect SDK, including provider lifecycle, typed agent/contact/voice/email/file/AI clients, app management, themes, settings, and interceptors. Use for Agent Workspace provider/client integrations; not for legacy CCP embedding or AWS control-plane resource CRUD.
---

# Amazon Connect Agent Workspace SDK

Build against the provider supplied by Agent Workspace and make app lifecycle,
scope, permissions, and cross-frame trust explicit.

## Read the relevant evidence

- Read [the workspace runtime field guide](../../references/repositories/workspace-runtime-field-guide.md)
  for provider initialization, client inventory, lifecycle cleanup, typed runtime
  examples, app management, and interceptors.
- Read [execution planes and authentication](../../references/repositories/execution-planes-and-authentication.md)
  before implementing a host, iframe, proxy, or logging bridge.
- Read [version drift, gaps, and testing](../../references/repositories/version-drift-gaps-and-testing.md)
  when mixing workspace packages with Streams or Chime.
- Use the generated [AWS source map](references/source-map.md) for current Agent
  Workspace registration/configuration prerequisites. Repository evidence is
  frozen at `AmazonConnectSDK@f6f3f1516e17` (`1.0.14`).

Use `$amazon-connect-streams-ccp` for `initCCP` and the legacy object model. Use
`$amazon-connect-api-automation` when an IAM-authenticated management API is
required.

## Choose the provider mode

- `AmazonConnectApp.init`: an application embedded/launched by Agent Workspace,
  with required async `onCreate` and optional start/stop/destroy lifecycle.
- `AmazonConnectService.init`: a longer-lived service integration managed by its
  service lifecycle.
- Streams bridge: obtain the supported SDK configuration/provider bridge from
  the installed Streams version when incrementally migrating a custom CCP.

Do not instantiate clients with no provider; that compatibility path is
deprecated. Do not pass AWS access keys to workspace clients. They send typed
routes through the workspace provider, not SigV4 requests.

## Treat lifecycle as a resource boundary

Inside `onCreate`:

1. Read `context.instanceId`, `region`, `scope`, `parameters`, and `launchedBy`.
2. Verify the app is in the scope required by the requested operation.
3. Construct clients with `context.provider`.
4. Register stable handler functions and retain them by app instance/contact.
5. Initialize UI state from current client queries; do not wait only for future
   events.

Inside stop/destroy:

- pair each `on*` with the exact `off*` and the same handler/filter;
- abort requests, timers, uploads, and external observers;
- remove contact-scoped data and media/UI resources;
- never reuse a provider from a destroyed app instance.

Lifecycle handlers return `Promise<void>`. Throwing from fatal create handling
closes the app; report a concise user-facing reason and redacted diagnostics.

## Select the narrowest client

- `AgentClient`: identity, availability, routing profile, concurrency, extension,
  quick connects, routing queues, default outbound queue, permissions, network
  and configuration events.
- `ContactClient`: contact attributes/queue/channel, lifecycle, transfer/add,
  accept/reject/disconnect/clear, preview engagement, instance/region,
  participants, list/get contact.
- `VoiceClient`: outbound permission/call, numbers/countries, conference,
  self/participant hold-resume, voice-enhancement mode and paths.
- `EmailClient`: email data, drafts, thread, send, From addresses, events.
- `FileClient`: metadata and start/upload/complete/download/delete lifecycle.
- `MessageTemplateClient` and `QuickResponsesClient`: enablement, search, content.
- `AIAgentsClient`: runtime support/readiness, messages, cited knowledge content,
  message/status events.
- `SettingsClient`, theme, app controller/manager, agent app manager, and site
  packages for their named workspace concerns.

These clients do not create queues, users, instances, campaigns, Cases, or Q
knowledge bases. Route those to the appropriate control-plane skill.

## Event and mutation rules

- Subscribe globally only when needed; prefer a contact ID filter for
  contact-scoped handlers.
- Render an initial query before relying on events, then reconcile by stable ID.
- Preserve handler identity so unsubscribe succeeds.
- Treat `setAvailabilityState` results as `updated` or `queued`; do not announce
  immediate availability when the state is scheduled after active contacts.
- Require a current permission, channel, and state before action. Handle the
  server result as authoritative.
- For transfers, retain quick-connect type and ARN/ID as returned; do not match
  solely by display name.
- For file upload, complete all phases and clean abandoned uploads.

## Apps and extensibility

Use `AppControllerClient` to query/launch/focus/close catalog apps and
`AppManagerClient`/agent app manager for workspace-hosted app lifecycle and
contact scope. Use provider-scoped app-manager plugins when a child partition
has its own provider; global plugins affect every provider on the thread.

Use typed `ContactInterceptorService` for built-in quick-connect, outbound
dialer, and clear-contact actions. Interceptors must resolve quickly and return a
deliberate continue/block decision. Show agents why an action is blocked and
provide recovery; a failed network dependency must not trap the contact forever.

## Security invariants

- Preserve exact origin and `event.source` checks from the modern SDK host/proxy
  model; also validate provider ID and message schema.
- Use a strict CSP and an allowlisted app URL. Do not accept arbitrary launch
  URLs or redirect targets from contact attributes.
- Log route, request ID, duration, app/contact ID, and outcome only. Omit payloads,
  tokens, customer content, presigned URLs, prompts, and transcripts.
- `sanitize-data.ts` deep-clones data; its name is not proof of secret redaction.
- Treat app parameters and contact attributes as untrusted input.

## Validation

Test provider creation, create/start/stop/destroy ordering, duplicated/replayed
events, handler cleanup, contact-scope changes, permission denial, network status,
file failure between phases, interceptor timeout, cross-origin rejection, and
installed package type compatibility.

A live proof needs the app registered/launched in Agent Workspace, provider
handshake completion, the requested runtime query/action on a sandbox contact,
and clean destroy. A passing Jest test proves only local behavior.

## Deliverables

Return runnable typed code plus:

- package versions and app registration assumptions;
- provider/lifecycle ownership and subscription cleanup;
- client-to-capability mapping and execution plane;
- required workspace security-profile permissions;
- redacted error/telemetry fields;
- tests for lifecycle, scope, permission, and origin boundaries;
- explicit static versus live validation evidence.
