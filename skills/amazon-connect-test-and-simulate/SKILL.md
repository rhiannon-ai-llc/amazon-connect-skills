---
name: amazon-connect-test-and-simulate
description: Author, execute, and diagnose Amazon Connect flow test cases and simulations, including observations, checks, actions, dependency overrides, queue isolation, permissions, retention, and dashboard interpretation. Use for service-side flow verification rather than general unit tests.
---

# Test and simulate Connect flows

Treat a simulation as a real service contact with controlled observations and dependency overrides. Isolate it from live routing, end it explicitly, and assert customer-visible behavior as well as block execution.

## Workflow

1. Read [the test model](references/operations.md#test-model) to choose observations, checks, and actions.
2. Use [patterns and examples](references/operations.md#patterns) for DTMF, utterance, Lambda/Lex/queue/hours overrides, and asynchronous expectations.
3. Apply [execution safety](references/operations.md#execution-safety) for permissions, queue isolation, concurrency, retention, and failure triage.
4. Use <code>$amazon-connect-testing-language</code> when exact test-definition JSON is required.

## Preserve these invariants

- The simulator creates a real simulated contact. If a test reaches Transfer to queue without being ended or substituted, it can reach a live agent.
- Each interaction group is expected exactly once. Multiple start observations may run in parallel; do not force independent events into an artificial sequence.
- An active, unfulfilled observation times out after five minutes. Message-received observation support is currently English-only.
- At most five tests execute concurrently; the queue holds 100 including the active five; each execution is limited to five minutes.
- Use a dedicated test queue or override the queue action. End the test proactively on the intended terminal observation.
- Tests created on or after February 9, 2026 are retained indefinitely; older tests have a 30-day retention rule in this snapshot.

## Deliverable

Return the test graph, preconditions, overrides, assertions, isolation mechanism, expected event order where meaningful, cleanup, and exact evidence for failures. Separate a flow defect from an invalid test assumption or missing security-profile permission.

Running tests against an instance is a mutation that can create contacts. Require an explicit instance and authorization.

## Sources

- [Focused simulation operations and examples](references/operations.md)
- [Complete owned-page source map](references/source-map.md)
- [Raw simulation concepts](../../references/aws-docs/administrator-guide/pages/0456-simulation-concepts.md)
- [Raw execution limits](../../references/aws-docs/administrator-guide/pages/0464-execute-test-cases.md)
