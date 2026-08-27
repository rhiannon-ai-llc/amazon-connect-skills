---
name: amazon-connect-chat-interface
description: Build, customize, migrate, secure, or test an Amazon Connect customer chat widget or self-hosted chat UI, including hosted-widget integration, custom StartChat callbacks, rich interactive content, attachments, guides, accessibility, sanitization, and embedding. Use for rendered customer experiences; not for low-level Participant transport, agent CCPs, or Connect chat administration.
---

# Amazon Connect Chat Interface

Deliver a customer-facing UI whose StartChat, Participant, rendering, security,
and accessibility boundaries are explicit. Prefer the smallest ownership model
that satisfies the requested customization.

## Read the relevant evidence

- Read [the chat, Tasks, and UI field guide](../../references/repositories/chat-tasks-ui-field-guide.md)
  for integration modes, custom backend response, rich content, secure embedding,
  and source-backed UI behavior.
- Read [execution planes and authentication](../../references/repositories/execution-planes-and-authentication.md)
  before changing StartChat, tokens, iframes, or cross-window messaging.
- Read [version drift, gaps, and testing](../../references/repositories/version-drift-gaps-and-testing.md)
  before adopting the React 16 reference bundle or pairing it with current
  ChatJS.
- Use the generated [AWS source map](references/source-map.md) for current hosted
  widget, content-type, and website-security setup. Repository evidence is frozen
  at `amazon-connect-chat-interface@40df506f4bc3` (`1.0.0`).

Use `$amazon-connect-chatjs` when the request is transport/session code without a
rendered widget.

## Choose the ownership model

1. **Amazon-hosted widget:** prefer when console-managed branding/security and
   automatic service updates satisfy the request.
2. **Hosted shell with custom UI bundle:** use when Connect should still launch
   the widget but the transcript/composer experience is custom.
3. **Custom StartChat callback:** use when an application backend controls
   identity, attributes, persistent chat, or policy.
4. **Fully self-hosted UI:** use only when the team will own ChatJS lifecycle,
   rendering, accessibility, security, dependency updates, and browser support.

Do not choose full self-hosting merely to change colors or labels.

## Define the backend contract

The browser sends business input, not authoritative instance/flow selection. The
backend authenticates/rate-limits, validates, supplies the configured instance
and flow, calls `StartChatContact`, and returns:

```ts
{
  startChatResult: { ContactId, ParticipantId, ParticipantToken },
  featurePermissions: {
    MESSAGING_MARKDOWN: boolean,
    ATTACHMENTS: boolean,
  },
}
```

`featurePermissions` matters: advertising Markdown or attachment content types
alone may not enable the corresponding widget UI. Keep contact attributes,
initial message, duration, and persistent-chat source within strict size/schema/
ownership validation.

## Design the UI as states

Cover at least:

```text
closed, opening, pre-chat, starting, connecting, active
reconnecting, upload-in-progress, ending, ended, failed
```

Disable or queue actions deliberately during transitions. Preserve transcript
and unsent composer text across recoverable reconnects. Distinguish a contact
ending, customer ending, agent leaving, participant idle/autodisconnect, and a
temporary socket failure.

## Render authoritative content safely

The reference recognizes plain text, Markdown, attachments, events, interactive
messages/responses, and `ListPicker`, `TimePicker`, `Panel`, `QuickReply`,
`Carousel`, and `ViewResource` components.

- Sanitize Markdown/HTML with a maintained sanitizer and restrictive policy.
- Validate hyperlinks; default to `https:` and reject protocol-relative,
  backslash, control-character, `javascript:`, and `data:` ambiguity.
- Validate interactive payload schema, counts, labels, action values, and dates.
- Treat displayed label and submitted action value as separate fields.
- Render unknown content types as a safe unsupported-item notice, not raw HTML.
- Validate attachment name/type/size and provide a safe download rather than
  executing inline content.
- Deduplicate optimistic and authoritative items by ID.

## Accessibility and responsive behavior

- Keep a visible label for the composer and every interactive control.
- Announce incoming messages, connection changes, upload status, and errors with
  appropriate live-region politeness without rereading the full transcript.
- Preserve logical focus when opening/closing, after sending, and when a guide or
  picker appears. Return focus to the launch control on close.
- Support keyboard-only selection, Escape semantics where safe, reduced motion,
  high contrast, text zoom, narrow mobile viewports, and safe-area insets.
- Keep the transcript virtualized or incrementally rendered for long sessions
  while retaining screen-reader access and stable scroll position.

## Secure embedding

The repository's legacy global `message` listener does not validate
`event.origin` or `event.source` and should not be copied. For every message:

1. Match the exact trusted origin.
2. Match the expected window object.
3. Validate a versioned message `type` and payload schema.
4. Reject caller-supplied callbacks, URLs, instance/flow overrides, or executable
   values.
5. Send responses with an exact target origin, never `*`.

Use CSP, frame-ancestor policy, approved widget domains, Subresource Integrity
where applicable, dependency pinning, and no customer content in analytics.

## Integrate ChatJS through an adapter

Keep rendering independent from the global `connect` object. An adapter should
own session creation, event subscription, transcript reconciliation, sends,
attachments, authentication, and disconnect; expose typed domain events to the
UI. This makes the old reference UI replaceable and allows ChatJS version tests.

Do not assume Chat Interface's declared ChatJS `^3.0.3` behavior matches the
`5.1.1` repository snapshot. Compile and run the actual combination.

## Validation

Test pre-chat validation, backend rejection/rate limit, popup/iframe embedding,
every session state, duplicate/replayed transcript items, reconnect, long
transcripts, Markdown/URL attacks, malformed interactive payloads, attachment
errors, authentication/views, screen reader/keyboard/focus, mobile/zoom, CSP,
origin/source rejection, and teardown.

A live proof needs the exact deployed origin approved, a real routed chat, text
and each enabled rich feature, agent/customer end behavior, and no console/token
leak. Storybook or Jest alone is insufficient.

## Deliverables

Return the chosen integration mode, configuration/backend contract, typed UI
state model, transport adapter boundary, secure renderer, accessibility behavior,
responsive implementation, error/loading states, dependency versions, and
static/browser/live validation evidence.
