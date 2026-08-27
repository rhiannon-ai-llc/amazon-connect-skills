---
name: amazon-connect-testing-language
description: Author, transform, validate, review, or troubleshoot Amazon Connect Customer Testing language JSON for flow simulations. Use for observation graphs, expected events, DTMF or utterance instructions, assertions, mocked Lambda/Lex/hours/queue behavior, resource substitution, and test control; do not use for production flow JSON or ordinary unit-test frameworks.
---

# Amazon Connect Testing Language

Build deterministic simulation scenarios that observe one runtime event at a time,
then assert state, inject actor behavior, mock dependencies, or control execution.

## Load focused references

- Read [references/testing-schema.md](references/testing-schema.md) for the root
  document, observation/action graphs, a complete strict-JSON scenario, and
  structural validation.
- Read [references/events-actions-overrides.md](references/events-actions-overrides.md)
  to choose an event, instruction, assertion, override strategy, or control
  command and then follow its linked local AWS source.
- The [complete Developer Guide snapshot](../../references/aws-docs/developer-guide/README.md)
  preserves the Testing language pages `0123`–`0136` as captured on 2026-08-27
  UTC.

Use `$amazon-connect-flow-language` to change the production flow itself. A
Testing language `FlowActionStarted` event observes a Flow language action; it
does not define or replace that action.

## Mental model: two linked graphs

The root uses `Version: "2019-10-30"`, optional `Metadata`, and an
`Observations` array. Each observation contains:

- unique `Identifier`;
- one expected `Event`;
- zero or more `Actions` to run after the event is observed;
- optional `Usage` cardinality;
- `Transitions.NextObservations` for the next possible observations.

Inside one observation, `Actions[].Transitions.NextAction` sequences actions.
Across observations, `NextObservations` sequences expected system events. Do not
put an observation identifier in `NextAction` or an action identifier in
`NextObservations`.

## Author from behavior, not implementation order

1. State the scenario as alternating system events and simulated responses.
2. Use `TestInitiated` for setup overrides that must exist before flow execution.
3. Choose the narrowest observable event. Match a prompt with `MessageReceived`;
   detect a Lambda, hours, transfer, or Lex action with `FlowActionStarted`.
4. Attach actions: `SendInstruction`, `Assert`, `OverrideSystemBehavior`, or
   `TestControl`.
5. Connect action chains and observation branches explicitly. End intentionally
   with `EndTest`, a `TestCompleted` observation, or a documented natural end.
6. Add negative paths: external error, timeout, queue capacity, unexpected
   attribute, wrong DTMF, or missing event. A happy-path-only simulation does not
   validate failure routing.

## Exact discriminators matter

- Event actors in this guide are `System`; simulated customer instructions use
  `Actor: "Customer"`.
- Event `Identifier` is required for correct UI rendering even where runtime
  semantics might appear not to need it.
- `Usage.Type` is case-sensitive: `Exactly`, `AtLeast`, `AtMost`, or `Always`.
  `Times` is required except for `Always`.
- `MessageReceived.Properties.MatchingCriteria.Type` is `Similarity` or
  `Inclusion`. Provide one applicable message source (`PromptId`, `Text`, `SSML`,
  or `Media`) rather than contradictory alternatives.
- `Assert` uses `Namespace`, `Operator`, and normally `Operand`. `Exists` omits
  the operand.
- `SendInstruction` supports `DtmfInput`, `Utterance`, and `Disconnect` in this
  snapshot. DTMF is a string so `"#"`, `"*"`, and leading zeros survive.
- Override `Strategy.Type` is `SubstituteResource` or `MockResponse`. A successful
  Lambda/Lex mock's `LoadedData` is serialized JSON text, not an unquoted object.
- Preserve the testing override discriminator
  `DequeueAndTransferToQueue`; the production Flow action is named
  `DequeueContactAndTransferToQueue`.

## Keep tests deterministic

- Prefer mock responses for external dependency behavior; use substitution only
  when exercising a controlled replacement resource is the purpose of the test.
- Set explicit mock delay only when timing/timeout behavior is under test.
- Match messages by stable intent. Exact prompt IDs are appropriate for prompt
  identity; `Inclusion` is useful for stable text fragments; semantic
  `Similarity` can be less deterministic and should be justified.
- Assert the externally meaningful state after routing (`$.Queue.Name`, contact
  attributes, external result), not only that an action began.
- Use `LogData` for diagnosis, not as a substitute for `Assert`.
- Keep real customer data, credentials, production Lambda side effects, and live
  phone numbers out of test fixtures.

## Validate before submitting

- Parse as strict JSON; remove documentation comments, ellipses, `Number`
  placeholders, and union expressions.
- Check exact version, unique observation/event/action identifiers, and every
  `NextObservation`/`NextAction` target.
- Check reachability and intentional termination; flag cycles without bounded
  `Usage` or a terminating branch.
- Validate event actor/type/properties and action type/parameters together.
- Validate assertion operator/operand rules and override action/strategy/response
  combinations.
- Cross-check every observed or overridden Flow action against the flow content
  so ARN/ID selectors are not stale.

For delivery, include the strict-JSON test, a short event/action trace, the mocks
and assumptions, and what was actually executed. Do not claim a test passed from
schema inspection alone; report simulator execution ID/result when available, or
state that validation was local only.
