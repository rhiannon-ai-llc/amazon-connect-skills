---
name: amazon-connect-routing-and-telephony
description: Design and troubleshoot Amazon Connect queues, routing profiles, priorities, delays, concurrency, transfers, callbacks, quick connects, hours, and inbound or outbound telephony. Use when contacts are routed, queued, dialed, transferred, or capacity-controlled.
---

# Engineer routing and telephony

Model the contact lifecycle before changing queues or flows. A correct plan names the initiation method, channel, entry flow, working queue, routing criteria, eligible routing profiles, agent concurrency slots, transfer/callback legs, and terminal state.

## Route the task

- Read [routing mechanics](references/operations.md#routing-mechanics) for FIFO, priority, delay, proficiency, and cross-channel concurrency.
- Read [queue and transfer controls](references/operations.md#queue-capacity-and-transfers) before changing capacity, quick connects, or transfer behavior.
- Read [telephony and callbacks](references/operations.md#telephony-and-callbacks) for caller ID, external transfers, outbound, and callback modes.
- Use <code>$amazon-connect-flows-and-lex</code> when the change is principally flow logic, and <code>$amazon-connect-metrics-and-events</code> to prove the result.

## Preserve these invariants

- Within an eligible queue, the oldest contact routes first; among eligible agents, the longest-idle agent is selected. Queue priority is evaluated within one agent's routing profile and does not globally make that agent preferred.
- Delay gates when a queue becomes eligible. Priority wins after eligibility; equal priority and delay fall back to age.
- Manually assigned queues and channels are never automatically routed.
- An agent quick-connect transfer preserves the original enqueue time. A queue-to-queue transfer receives a new enqueue time.
- Queue capacity is shared by every channel in a standard queue. Calls, callbacks, chat, task, and email can therefore consume the same limit.
- A queue-capacity value of zero makes the queue unusable. Connect retains a limited transfer/callback buffer, but it is not ordinary headroom.
- A transfer or callback can create additional contact records. Correlate initial, previous, next, and related contact identifiers instead of assuming one interaction equals one record.

## Deliverable

Provide a contact-leg diagram or compact state table, concrete queue/routing-profile settings, flow touchpoints, concurrency and quota assumptions, failure branches, observability queries, and a reversible rollout. State when a queue change alters customer ordering semantics.

Do not alter phone numbers, traffic distribution, caller ID, outbound settings, queues, or published flows without an explicit target and authorization.

## Sources

- [Focused routing and telephony operations](references/operations.md)
- [Complete owned-page source map](references/source-map.md)
- [Raw How routing works page](../../references/aws-docs/administrator-guide/pages/0203-how-routing-works.md)
- [Complete Administrator Guide navigation](../../references/aws-docs/administrator-guide/nav-tree.md)
