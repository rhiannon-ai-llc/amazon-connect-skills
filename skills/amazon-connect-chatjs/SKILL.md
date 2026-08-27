---
name: amazon-connect-chatjs
description: Implement or troubleshoot Amazon Connect customer and agent chat sessions with ChatJS and the Participant service, including StartChat handoff, tokens, WebSocket lifecycle, messages/events, transcript pagination, attachments, receipts, authentication, and persistent chat. Use for chat transport/session behavior; not for widget rendering, CCP embedding, or chat resource administration.
---

# Amazon Connect ChatJS

Build a complete Participant session around a trusted StartChat backend. Keep the
customer Participant plane separate from the agent Streams plane.

## Read the relevant evidence

- Read [the production public-web chat blueprint](references/production-public-web-chat-blueprint.md)
  when the request spans backend admission, customer ChatJS, a custom agent CCP,
  attachments, reload recovery, observability, testing, and CDK v2 deployment.
- Read [the chat, Tasks, and UI field guide](../../references/repositories/chat-tasks-ui-field-guide.md)
  for full customer/agent session code, transcript pagination, attachments,
  events, persistent chat, and Participant authentication.
- Read [execution planes and authentication](../../references/repositories/execution-planes-and-authentication.md)
  for the `ParticipantToken` → `ConnectionToken` boundary.
- Read [version drift, gaps, and testing](../../references/repositories/version-drift-gaps-and-testing.md)
  before combining ChatJS with Streams or the older Chat Interface.
- Use the generated [AWS source map](references/source-map.md) for snapshot-era
  quota, content-type, and Participant guidance, then verify volatile values
  live. Repository evidence is frozen at
  `amazon-connect-chatjs@968a552377fe` (`5.1.1`).

Use `$amazon-connect-chat-interface` for a rendered widget and
`$amazon-connect-streams-ccp` for agent contact control.

## Define the StartChat boundary

The browser calls a trusted application backend. The backend authenticates or
rate-limits the caller, chooses an allowlisted instance/flow, validates
attributes/display name/persistent-chat source, calls `StartChatContact` with
IAM, and returns only:

```text
ContactId, ParticipantId, ParticipantToken
```

Do not embed AWS credentials in customer JavaScript. Do not let arbitrary client
input select a production instance/flow or another customer's
`SourceContactId`. Treat all participant/connection tokens and presigned URLs as
secrets.

For a public or anonymous surface, make start admission a real security control:
layer WAF/bot protection and rate limits by IP, signed anonymous session or
authenticated subject, destination/tenant, and concurrent contacts. Require an
idempotency key; conditionally create a short-lived pending record before the AWS
call, pass the same supported service client token on retries, bind the result to
the same normalized request, and store join material encrypted. Apply hard
attribute/content allowlists, per-session message/attachment limits, and a cost/
concurrency circuit breaker. A cookie can prove continuity of an anonymous
browser, not customer identity.

## Build the session state machine

1. Call `ChatSession.setGlobalConfig` before creating sessions. Set Region,
   logging/CSM policy, network-online callback where needed, receipts, and user
   agent suffix deliberately.
2. Create a `CUSTOMER` session from the exact StartChat result.
3. Register connection/message/end/error handlers before or immediately around
   `connect()` so early transitions are not lost.
4. Await `connect()` before message, event, transcript, attachment, view, or
   authentication operations.
5. Maintain explicit connecting, connected, reconnecting, ending, ended, and
   failed UI states. Prevent duplicate sends during transitions.
6. Call `disconnectParticipant()` only when the customer deliberately ends the
   session. Page unload is not a reliable async cleanup hook.

For agent chat, obtain the media controller from the Streams agent connection.
End the agent contact through Streams; customer disconnect is unavailable by
design.

## Reconcile messages and transcript

- Exhaust or intentionally bound `NextToken` pagination. Keep the token with the
  exact request shape that produced it.
- Deduplicate by transcript item `Id`; do not use timestamp or content text.
- Merge optimistic sends with authoritative items without rendering twice.
- Treat MESSAGE, EVENT, ATTACHMENT, and connection acknowledgments differently.
- Use `ParticipantRole`/display name as presentation data, not authorization.
- Render the transcript after connection and reconcile later message/reconnect/
  rehydration events.

Typing, participant join/leave, idle/returned, autodisconnect, authentication,
display-name update, and chat-ended records are events. Do not display all events
as customer messages.

## Send safely

- Allow only supported content types configured for the contact.
- Bound text size and reject empty/whitespace messages client-side while treating
  service validation as authoritative.
- Use a stable client token when the installed API supports one so retries do not
  duplicate a send.
- Typing events are throttled. Receipts should refer to a message actually
  delivered/rendered; local API completion is not proof another participant read
  it.
- Report throttling and expired/disconnected state distinctly from validation or
  authorization errors.

## Attachments

`sendAttachment({ attachment, metadata })` performs start-upload, presigned S3
PUT with all required headers, then complete-upload. Validate name, MIME, size,
policy, and connection state first. Treat returned URLs/headers as credentials.
Revoke object URLs after download rendering, and never inline an untrusted file
solely from its claimed MIME type.

If implementing directly with the Participant SDK, preserve the three-phase
transaction and surface an abandoned-upload state. Starting an upload is not
success.

## Persistent chat, authentication, and views

- Persistent chat is selected in `StartChatContact` with an authorized source
  contact and rehydration mode; do not reuse expired participant tokens.
- Distinguish ChatJS WebSocket reconnect, active-contact page reload, and
  persistent history after a contact ends. ChatJS handles the first in memory.
  A reload needs an explicit product contract: either declare it unsupported, or
  recover the original active join material from a short-lived encrypted backend
  record bound to an authenticated/signed browser session, obtain a fresh
  connection, and reconcile transcript IDs. Never solve reload by blindly
  starting a second contact or storing bearer tokens indefinitely in
  `localStorage`. If the original contact ended or join material is no longer
  valid, start a new contact and use authorized persistent-chat history instead.
- Use authentication initiated/succeeded/failed/timeout/expired/canceled events
  to drive UI. Redirect URIs must be allowlisted and cannot come from message
  content.
- `DescribeView` returns a guide/view resource. Validate the schema and render
  only supported components; keep the view token transient.

## Privacy and diagnostics

Log contact ID where policy permits, Participant operation, request ID, content
type, byte size, retry count, connection state, and latency. Never log tokens,
WebSocket credentials, message content, transcript, attachment URL/headers, or
authentication URL.

Diagnose in order: StartChat backend response, Region/endpoint, create-connection
result, WebSocket establishment, connection token expiry, requested Participant
operation, and agent routing. A connected customer socket does not prove an
agent was routed.

## Validation and deliverables

Test duplicate/replayed socket items, reconnect, transcript paging, message
deduplication, typing throttling, manual/automatic receipts, attachment phase
failure, expired token, persistent-chat authorization, authentication timeout,
customer versus agent teardown, and version compatibility.

Return a runnable session adapter plus the StartChat backend contract, state
machine, cleanup, token/logging rules, required content types, error UX, tests,
and explicit live validation steps for one routed chat and graceful end.
