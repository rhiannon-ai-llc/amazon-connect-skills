---
name: amazon-connect-flow-language
description: Author, transform, validate, review, or troubleshoot Amazon Connect Customer Flow language JSON for contact flows and flow modules. Use for the JSON graph accepted by flow content APIs, action parameters, transitions, conditions, channel restrictions, and cross-instance rewrites; do not use for visual-only flow design, Rules Function JSON, or Testing language JSON.
---

# Amazon Connect Flow Language

Produce valid, deployable JSON graphs while preserving the user's intended
channel, flow type, resource references, and failure behavior.

## Read only what the task needs

- Read [references/flow-grammar-and-validation.md](references/flow-grammar-and-validation.md)
  when creating, transforming, or validating a flow document.
- Read [references/action-routing.md](references/action-routing.md) to select an
  action, then open that action's linked local AWS page for its exact parameter,
  result, error, channel, and flow-type contract.
- For raw provenance or broad search, use the
  [complete Developer Guide snapshot](../../references/aws-docs/developer-guide/README.md).
  The Flow language occupies pages `0041`–`0105` in its ordered `pages/` tree.

Use `$amazon-connect-api-automation` only for the deployment/reconciliation
wrapper and `$amazon-connect-testing-language` for a simulator test. A testing
observation is not a flow action, even when both mention the same action type.

## Core document contract

- Emit strict JSON. AWS documentation examples contain comments and prose
  placeholders; remove them rather than copying them as literal input.
- Set top-level `Version` to the only documented value, `2019-10-30`.
- `StartAction` must equal one `Actions[].Identifier`.
- A flow contains at most 250 actions.
- Each action has `Identifier`, `Type`, `Parameters`, and `Transitions`.
- Identifiers must be unique, at most 50 characters, and must not contain
  `% : ( \\ / ) = $ , ; [ ] { }`. They also must not equal prototype-sensitive
  names including `__proto__`, `constructor`, `toString`, or `hasOwnProperty`.
- `Metadata` is non-runtime/UI data. Do not encode routing behavior only in
  positions or metadata.

## Build the graph deliberately

1. Determine channel and flow type before selecting actions. An action can be
   syntactically valid but unavailable in a whisper, hold, queue, module, voice,
   chat, or participant-less context.
2. Classify each action: contact, flow control, interaction, or participant.
   Contact and participant actions require their corresponding runtime context;
   control actions have no side effects; interactions have side effects without
   requiring contact/participant context.
3. Define success, each documented error branch, and any supported conditions.
   Do not invent generic branches for an action that does not support them.
4. Resolve every `NextAction`, error `NextAction`, condition `NextAction`, and
   `StartAction`; reject dangling references and unintended unreachable actions.
5. Keep terminal actions' `Transitions` as `{}`. For nonterminal actions, include
   only the transition members and error types allowed by that action page.
6. Review cycles intentionally. Loops are valid only when bounded by runtime
   state, a documented `Loop` action, a timeout, or a terminating event.

## Conditions are ordered control flow

`Transitions.Conditions` is evaluated in array order; the first true condition
wins. Each item points to a next action and contains an `Operator` plus
`Operands`. General operators are `Equals`, `TextStartsWith`, `TextEndsWith`,
`TextContains`, `NumberGreaterThan`, `NumberGreaterOrEqualTo`, `NumberLessThan`,
and `NumberLessOrEqualTo`, but individual actions often allow only a subset.

Conditions may nest no more than five levels and may contain no more than 50
subconditions in total. Never rely on a later broad condition after an earlier
condition already captures the same values. Include a documented
`NoMatchingCondition` error branch where required.

## Respect parameter evaluation modes

Each parameter is one of three kinds:

- **Static only:** JSONPath is forbidden.
- **Static or one JSONPath:** the entire value is either literal or one valid
  flow-data path such as `$.Attributes.customerTier`; interpolation like
  `"tier=$.Attributes.customerTier"` is invalid.
- **Static or dynamic:** literals and embedded dynamic paths are accepted.

The action page decides the mode field by field. Preserve scalar types: an
integer field is not made dynamic by quoting arbitrary prose, and documented
string booleans such as `"True"` are not interchangeable with JSON booleans.

## Important behavior boundaries

- `UpdateContactAttributes` is atomic: all attributes are set or none are.
- `TransferContactToQueue` uses the contact's existing `TargetQueue`; set the
  target first and handle both `QueueAtCapacity` and `NoMatchingError`.
- `InvokeLambdaFunction` has a 1–8 second static invocation limit. A successful
  response becomes available under `$.External`; `STRING_MAP` expects a flat
  string map, while `JSON` can retain nested JSON.
- `GetParticipantInput` with `StoreInput: "True"` has no condition result;
  without storage, conditions are supported only with `Equals` and single DTMF
  operands. Its documented implementation is voice-only.
- `Wait` is chat-only, has a maximum static timeout of 604,800 seconds, and
  requires conditions for `WaitCompleted` plus every configured interrupt event.
- `ShowView` is chat/inbound-workflow specific. Keep combined inputs and contact
  attributes at or below 16 KB.

## Validate before deployment

At minimum:

- parse as strict JSON;
- validate version, action count, identifiers, and graph references;
- verify action-specific required/exclusive parameters;
- verify supported results, condition operators, errors, channel, and flow type;
- verify every ARN/ID belongs to the intended partition, Region, account, and
  target instance, or is rewritten through an explicit migration map;
- diff normalized content against `DescribeContactFlow`/
  `DescribeContactFlowModule` output before an update;
- retain a known-good prior content/version and test failure branches as well as
  the happy path.

Do not claim publication or successful execution from local JSON validation.
Deployment requires the relevant create/update API call, a post-write read, and
behavioral evidence appropriate to the flow.
