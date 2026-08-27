# Test and simulation operations

Amazon Connect simulations are event-driven service tests. They create a real simulated contact and can invoke or override external dependencies. Design isolation before execution.

## Test model

### Observe, Check, Action

An interaction group has:

~~~text
Observe: wait for a flow event
  -> Check: assert properties of that event
  -> Action: send input, override behavior, log, or end
~~~

Observation types in the snapshot:

- Test started;
- Test completed;
- Message received;
- Action triggered.

Multiple Test started observations can be active at the same time. This is how independent expectations run concurrently. An active observation that is not fulfilled times out after five minutes. Each expected interaction group is matched exactly once; frequency-changing assertions are unsupported.

Message received supports matching such as Similar and Contains and is English-only in this snapshot.

Checks include equality and string/numeric comparisons such as starts with, ends with, contains, greater than, less than, and related operators. Use type-correct comparisons and assert stable business output instead of brittle wording when wording is not the contract.

Actions include:

- send DTMF;
- send an utterance;
- override Lambda, Lex, queue, hours, and selected action results;
- write a test log;
- end the test.

Sources: [simulation concepts](../../../references/aws-docs/administrator-guide/pages/0456-simulation-concepts.md), [Observe](../../../references/aws-docs/administrator-guide/pages/0457-observe-block.md), [Check](../../../references/aws-docs/administrator-guide/pages/0458-check-block.md), [Action](../../../references/aws-docs/administrator-guide/pages/0459-action-block.md).

## Patterns

### Voice IVR with deterministic Lambda

~~~text
Group A (starts immediately)
  Observe: Test started
  Action: Override Lambda lookup response
    customerTier = gold

Group B (starts immediately)
  Observe: Message received, Contains "account"
  Action: Send DTMF "1"

Group C
  Observe: Action triggered, Transfer to queue
  Check: queue equals TEST-GOLD
  Action: End test
~~~

This separates the greeting from the routing assertion and prevents the queue transfer from reaching an agent.

### Chat with Lex

~~~text
1 Observe Test started
  -> Send utterance "I need to reset my password"
2 Observe Message received Contains "verify"
  -> Send utterance "yes"
3 Observe Action triggered Transfer to queue
  -> Check target queue is TEST-IDENTITY
  -> End test
~~~

The AWS sample uses sequential message expectations plus an independent queue-transfer observation. Keep independent events parallel when their ordering is not guaranteed.

### Hours and queue conditions

Override hours and queue/system behavior to cover conditions that are expensive or unsafe to reproduce:

| Scenario | Override | Expected |
|---|---|---|
| holiday closure | hours closed | closed message and disconnect |
| no staffing | staffing/queue state | callback or alternate channel |
| full queue | queue behavior | capacity branch, never live queue |
| Lambda degraded | Lambda error/timeout | apology plus safe fallback |
| Lex fallback | Lex result | bounded retry then agent route |

Do not over-override. An end-to-end test should leave the integration real when the integration contract is what needs validation.

Sources: [send-instruction actions](../../../references/aws-docs/administrator-guide/pages/0460-send-instruction-actions.md), [override actions](../../../references/aws-docs/administrator-guide/pages/0461-override-system-behavior-actions.md), [control actions](../../../references/aws-docs/administrator-guide/pages/0462-test-control-actions.md), [AWS example](../../../references/aws-docs/administrator-guide/pages/0466-simulation-example.md).

## Execution safety

### Isolation

The simulation creates a service contact. If it reaches a real Transfer to queue and the test has not ended or overridden the action, the contact can be routed to a live agent.

Use one or both:

- a dedicated queue with only test agents/routing profiles;
- an override for the queue-transfer action followed by End test.

Also isolate:

- phone numbers and customer-visible entry points;
- Lambda side effects;
- task or email creation;
- recording/transcript retention;
- outbound dialing;
- notifications and downstream event consumers.

Give synthetic customers unmistakable non-production identifiers and filter them from business KPIs by a documented test attribute.

### Limits and retention

Snapshot limits:

- five concurrent executions;
- queue capacity 100, including the active five;
- five-minute maximum execution.

Tests created before February 9, 2026 are retained for 30 days. Tests created on or after that date are retained indefinitely in this snapshot. Define lifecycle ownership; indefinite retention can preserve test inputs and logs longer than intended.

### Permissions

The Admin profile has required permissions by default. Least-privilege authors, executors, and viewers need the exact Test and simulate and dashboard permissions described by AWS. The dashboard requires Analytics dashboards access plus Test case view.

Separate:

- create/edit/delete test definition;
- execute test;
- view test and results;
- dashboard visibility;
- flow view/edit/publish;
- permission to invoke any real dependency not overridden.

Sources: [permissions](../../../references/aws-docs/administrator-guide/pages/0455-required-permissions.md), [create](../../../references/aws-docs/administrator-guide/pages/0463-create-test-cases.md), [execute and limits](../../../references/aws-docs/administrator-guide/pages/0464-execute-test-cases.md), [dashboard](../../../references/aws-docs/administrator-guide/pages/0465-test-and-simulate-dashboard.md).

## Test design checklist

For each test record:

~~~yaml
name: inbound-gold-routes-to-test-queue
flow_version: published-version-id
channel: voice
preconditions:
  queue: TEST-GOLD
  live_agents_assigned: false
isolation:
  queue_transfer: overridden
  external_calls: none
observations:
  - greeting
  - lambda_action
  - transfer_action
terminal_action: end-test
expected_duration_seconds: 20
evidence:
  - execution_id
  - interaction_log
  - flow_version
owner: contact-platform
~~~

Cover:

- success and every integration error branch;
- missing/empty/malformed attributes;
- timeout and maximum retry;
- open/closed/holiday hours;
- queue no staffing/full;
- each supported channel;
- unsupported-channel path;
- transfer/callback terminal safety;
- recording/redaction policy;
- published flow version and environment resource IDs.

## Failure triage

Classify before editing:

| Symptom | Likely class | Evidence |
|---|---|---|
| observation never matched | wrong event/order, unsupported language, flow never reached block | interaction log, flow log |
| check failed | expected value/type wrong or real defect | observed payload and operator |
| dependency result unexpected | override missing/mis-scoped or real integration used | action log, integration IDs |
| execution queued | concurrency five or queue 100 | dashboard/execution state |
| timeout at five minutes | unfulfilled observation or loop | last matched group, flow logs |
| live agent receives test | missing End/override/isolation | contact record and queue |
| dashboard unavailable | security-profile permission | assigned profiles |

Preserve execution ID, test definition version, flow version, UTC timestamps, interaction log, and relevant flow logs. Do not rerun a test with side effects until its isolation failure is fixed.
