---
name: amazon-connect-streams-ccp
description: Embed, extend, migrate, or troubleshoot an Amazon Connect Contact Control Panel with amazon-connect-streams, including agent/contact events, runtime actions, authentication popups, softphone ownership, cross-tab behavior, and global resiliency. Use for browser CCP and Streams object-model work; not for customer Participant chat, Agent Workspace SDK apps, or Connect resource administration.
---

# Amazon Connect Streams and CCP

Build a stable agent runtime around the authenticated CCP. Treat Streams as a
browser runtime/event layer, never as an IAM-authorized control-plane client.

## Read the relevant evidence

- Read [the workspace runtime field guide](../../references/repositories/workspace-runtime-field-guide.md)
  for `initCCP`, subscriptions, contact actions, state changes, global
  resiliency, and the Streams-to-modern-SDK bridge.
- Read [execution planes and authentication](../../references/repositories/execution-planes-and-authentication.md)
  before changing login, iframe, token, or `postMessage` behavior.
- Read [version drift, gaps, and testing](../../references/repositories/version-drift-gaps-and-testing.md)
  when composing Streams with ChatJS, TaskJS, the workspace SDK, or Connect RTC.
- For current AWS console/network/widget prerequisites, use the generated
  [AWS source map](references/source-map.md). Repository evidence is frozen at
  `amazon-connect-streams@1ce043822168` (`2.29.0`).

Use `$amazon-connect-workspace-sdk` for modular provider/client applications,
`$amazon-connect-chatjs` for Participant sessions, and
`$amazon-connect-rtc-and-chime` for media internals.

## Establish the runtime contract

Resolve before implementation:

1. Instance alias/ID, Region, exact CCP URL, parent origin, and how that origin
   is approved for the Connect instance.
2. Authentication mode, login-popup ownership, popup-blocker UX, session-expiry
   behavior, and whether global sign-in/global resiliency is involved.
3. Channels and actions the UI exposes. Do not render voice-only controls for a
   chat/task/email contact or expose monitor/barge/transfer without permission.
4. Media owner: framed CCP by default, or explicitly parent-page Connect RTC.
5. One CCP per page/runtime unless using the dedicated global-resiliency path.
6. Lifecycle owner and cleanup point for iframe, subscriptions, timers, audio,
   and application event handlers.

Never interpret “embed the CCP” as permission to redesign authentication or
change production agent behavior.

## Initialize once and wait for data

- Mount a stable container before `connect.core.initCCP` and keep it mounted.
- Pass a full URL, not an instance alias. Keep environment values outside the
  client bundle when they are deployment-specific.
- Configure `softphone.allowFramedSoftphone` deliberately. If false, initialize
  the parent softphone manager and supply the required audio element.
- `connect.agent(callback)` can invoke synchronously when agent data already
  exists. Make setup safe in either order.
- `connect.contact(callback)` sees restored/existing contacts as well as new
  arrivals. Key UI state by contact ID and make handlers idempotent.
- Capture returned subscriptions and call `unsubscribe()` when application-owned
  state is removed. Do not register handlers during every render.
- Use `connect.core.terminate()` only for a real teardown; remove the CCP iframe
  after termination and do not expect active contacts/media to survive.

## Model state from snapshots and events

Treat Streams objects as current views over upstream state:

- Re-read agent/contact/connection state inside event handlers rather than
  retaining an old object field indefinitely.
- Distinguish incoming, connecting, accepted/connected, ACW, ended, and cleared.
  A contact ending is not identical to the agent clearing ACW.
- Deduplicate contacts and transcript/media controllers after reconnect or
  failover.
- Use the agent's returned state objects and endpoint/quick-connect objects for
  mutations. Do not invent ARNs from names.
- Pair every mutation with success/failure handling and render pending state so
  repeated clicks cannot create duplicate transfers or outbound calls.

## Keep channel adapters separate

Use a shared contact lifecycle reducer, then dispatch by connection type:

- Voice: Streams actions and framed softphone/Connect RTC media.
- Chat: `ChatConnection.getMediaController()` yields an agent ChatJS session.
- Task: TaskJS extends the connection/session and agent APIs.
- Email: use Streams connection data or the modern email client as supported by
  the installed versions.

Do not call customer-only `disconnectParticipant()` on an agent ChatJS session.
Do not treat a preview campaign contact as ConnectCampaigns administration.

## Global resiliency

Use `connect.globalResiliency.initGRCCP` and both regional CCP URLs rather than
two independent initializations. Surface detected, pending, and completed
failover separately. After a switch, reconcile agent/contact/media state and
assume active softphone sessions may be cleared. Keep handlers idempotent across
snapshot replay. Verify the installed Streams authentication constraint before
enabling this path.

## Security and privacy

- Accept messages only from the expected iframe window and exact origin; validate
  the message schema before acting.
- Do not log CCP cookies, authorization payloads, contact tokens, phone numbers,
  message bodies, transcripts, or media signaling secrets.
- Gate action buttons with both the relevant Connect permission and current
  contact state. UI hiding is not authorization.
- Validate E.164 numbers, external URLs, and custom attributes at a trusted
  boundary.
- Keep third-party scripts and broad browser extensions away from authenticated
  agent pages where feasible; enforce CSP.

## Diagnose in layers

1. CCP iframe load and approved origin.
2. Popup/sign-in and ACK/authorization events.
3. First agent snapshot and cross-tab conduit/SharedWorker state.
4. Contact snapshot and connection subtype.
5. Requested runtime action and its callback error/request ID.
6. Participant or media layer only after the runtime contact is correct.
7. Region/failover state when the contact and CCP regions differ.

Record Streams version, browser, instance/Region, contact ID, channel, lifecycle
sequence, and redacted error metadata. An import succeeding is not proof the CCP
authenticated or a contact routed.

## Deliverables

For implementation work, return:

- initialization and teardown code;
- explicit environment/origin/auth/media assumptions;
- one subscription registry or adapter with cleanup;
- channel-aware state and action handling;
- permission/error/loading UI behavior;
- browser integration tests for restored contacts and duplicate handlers;
- live verification steps that prove authentication, one routed contact, the
  requested action, and cleanup without claiming production deployment.
