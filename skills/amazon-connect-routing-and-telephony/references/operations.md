# Routing and telephony operations

Use this playbook to make routing changes explicit and testable. Exact console procedures and feature details remain in the linked AWS-native pages.

## Routing mechanics

### Contact-to-agent decision

For each contact, resolve:

~~~text
entry channel/initiation method
  -> entry flow
  -> working queue
  -> queue hours/capacity
  -> priority + delay + routing criteria
  -> eligible routing profiles
  -> agent channel/concurrency/proficiency/status
  -> longest-idle eligible agent
  -> connected / timeout / error / transfer / callback
~~~

Within a queue, contacts are FIFO by effective age. For one agent, routing-profile queue priority is considered after the delay makes the queue eligible. Equal priority and delay use age. Among agents eligible for the same contact, the longest-idle eligible agent receives it.

Queue priority is local to each routing profile. It does not create a global priority rank for the agent. If Agent A and Agent B can both take a contact, a higher-priority queue in Agent A's profile does not by itself make Agent A preferred.

Example:

| Queue | Priority | Delay | Oldest contact age | Eligible now? | Order for this agent |
|---|---:|---:|---:|---|---|
| Platinum voice | 1 | 0 s | 10 s | yes | 1 |
| Standard voice | 2 | 0 s | 180 s | yes | 2 |
| Escalation | 1 | 120 s | 90 s | no | gated |

After Escalation reaches 120 seconds it joins priority 1. Among equal-priority eligible contacts, effective age resolves order.

Cross-channel concurrency is a routing-profile constraint. With equal priority/delay, age can choose among eligible voice, chat, task, and email contacts. Voice often uses one slot, while concurrent asynchronous contacts can use several; never assume this without inspecting the profile.

Manually assigned queues and manually assigned channels are not auto-routed. They require an explicit agent action.

Sources: [How routing works](../../../references/aws-docs/administrator-guide/pages/0203-how-routing-works.md), [priority and delay examples](../../../references/aws-docs/administrator-guide/pages/0205-queues-priority-and-delay-examples.md), [channels and concurrency](../../../references/aws-docs/administrator-guide/pages/0207-channels-and-concurrency.md), [routing profiles](../../../references/aws-docs/administrator-guide/pages/0217-how-connect-customer-uses-routing-profiles.md).

### Queue-based versus proficiency routing

Queue-based routing makes queue membership in a routing profile the principal eligibility rule. Proficiency routing adds predefined attributes and agent proficiency values. Define:

- attribute name, value domain, and source;
- comparison/range semantics;
- which flow block sets routing criteria;
- timeout and step-down behavior;
- fallback queue or criteria;
- how absent, stale, or misspelled attributes behave;
- the operational owner who keeps agent proficiencies current.

Never introduce proficiency routing without a bounded fallback; otherwise a contact can wait despite generally available agents.

Sources: [queue-based routing](../../../references/aws-docs/administrator-guide/pages/0206-queue-based-routing.md), [agent proficiencies](../../../references/aws-docs/administrator-guide/pages/0220-set-up-routing-based-on-agent-proficiencies.md), [predefined attributes](../../../references/aws-docs/administrator-guide/pages/0226-create-predefined-attributes-for-routing-contacts-to-agents.md), [Set routing criteria](../../../references/aws-docs/administrator-guide/pages/0354-set-routing-criteria.md).

## Queue capacity and transfers

### Queue capacity

Queue capacity applies to standard queues across all channels. Count calls, queued callbacks, chats, tasks, and emails together. The configured maximum must remain below the relevant combined instance concurrency quotas.

Behavior at capacity differs by entry:

- a new inbound call can receive fast busy;
- a callback request can take an error branch;
- scheduled callback arrival, flow-based queue transfer, and manual quick-connect transfer can use a system buffer of up to 20 percent;
- burst enforcement can have a short delay.

The buffer protects in-flight transitions; it is not planned headroom. A value of zero makes the queue unusable.

Capacity-aware flow pattern:

~~~text
Check queue status: capacity
  available -> Set working queue -> Transfer to queue
  full      -> offer callback / alternate queue / self-service / graceful message
  error     -> safe fallback + flow-error signal
~~~

Check both queue status and staffing when the customer experience requires an actual service path; capacity alone does not mean an agent is available.

Sources: [queue capacity](../../../references/aws-docs/administrator-guide/pages/0211-set-queue-capacity.md), [route by capacity](../../../references/aws-docs/administrator-guide/pages/0212-route-contacts-based-on-queue-capacity.md), [Check queue status](../../../references/aws-docs/administrator-guide/pages/0319-check-queue-status.md), [Check staffing](../../../references/aws-docs/administrator-guide/pages/0321-check-staffing.md).

### Transfers and quick connects

Quick connects can target an agent, queue, flow, or external phone number. Their visibility comes from queues in the agent's routing profile, including the default outbound queue.

Contact age semantics matter:

- agent quick-connect transfer preserves the original enqueue time;
- queue-to-queue transfer receives a new enqueue time.

A consult voice transfer places the customer on hold while the initiating agent speaks to the destination. The agent can join into a conference, return, or leave. Transfer and conference legs can create multiple contact records. Correlate them through the contact-chain fields.

For every transfer path, specify:

| Decision | Required detail |
|---|---|
| Destination | agent, queue, flow, or E.164 external number |
| Customer state | hold/queue/connected and prompt |
| Failure | destination busy, no answer, capacity, permission, invalid number |
| Recording | which legs are recorded and consent behavior |
| Attributes | preserved, copied, transformed, or lost |
| Reporting | initiation method and contact-chain relationship |
| Security | quick-connect visibility and outbound permission |

Sources: [transfer setup](../../../references/aws-docs/administrator-guide/pages/0395-set-up-contact-transfers.md), [quick connects](../../../references/aws-docs/administrator-guide/pages/0398-how-quick-connects-work.md), [agent transfer procedure](../../../references/aws-docs/administrator-guide/pages/1105-transfer-calls.md), [identify transfers/conferences](../../../references/aws-docs/administrator-guide/pages/0534-identify-conferences-and-transfers.md).

## Telephony and callbacks

### Inbound and outbound calling

Separate these controls:

- instance inbound/outbound telephony settings;
- claimed/ported phone number and entry-flow association;
- outbound queue in the routing profile;
- queue caller ID name/number;
- outbound country permissions and restrictions;
- agent security profile;
- emergency calling/validated physical address where required;
- STIR/SHAKEN attestation and reputation;
- flow-based Transfer to phone number behavior.

Use E.164 normalization at every external-number boundary. Do not infer that a number visible as caller ID can be dialed or used for SMS.

Outbound readiness checklist:

1. destination country permitted;
2. instance outbound enabled;
3. agent has CCP and outbound permission;
4. routing profile has a default outbound queue;
5. queue has valid caller ID;
6. network/media path passes;
7. regulatory, emergency, and reputation controls are satisfied;
8. live call tested with recording and contact-record verification.

Sources: [outbound setup](../../../references/aws-docs/administrator-guide/pages/0174-set-up-outbound-calling.md), [caller ID](../../../references/aws-docs/administrator-guide/pages/0175-set-up-outbound-caller-id.md), [restrictions](../../../references/aws-docs/administrator-guide/pages/0182-outbound-calling-restrictions.md), [reputation](../../../references/aws-docs/administrator-guide/pages/0183-optimize-your-reputation-for-outbound-calling.md).

### Queued callbacks

Default agent-first behavior reserves an agent before dialing the customer. Customer-first callback is available only to Connect Customer instances in this snapshot and reverses the order.

Customer-first lifecycle:

~~~text
C1 inbound contact
  -> C2 CALLBACK_CUSTOMER_FIRST_QUEUED
       waits for eligible agent capacity
  -> C3 CALLBACK_CUSTOMER_FIRST_DIALED
       outbound flow dials and classifies call progress
       success -> agent/customer connection
       retry   -> new retry contact returns to back of queue unless age/priority changed
~~~

Set the working queue before creating the queued callback leg. In customer-first mode, C2 does not use standard retry settings; handle retries in the C3 outbound flow with Check call progress. Define machine/busy/no-answer/fax/error handling and a maximum attempt policy.

Callback reporting must distinguish scheduled from in-queue time and must follow the contact chain rather than counting every leg as a new customer request.

Sources: [customer-first callbacks](../../../references/aws-docs/administrator-guide/pages/0404-use-customer-first-callback-mode.md), [queued callback states](../../../references/aws-docs/administrator-guide/pages/0538-about-queued-callbacks.md), [scheduled versus in queue](../../../references/aws-docs/administrator-guide/pages/0539-scheduled-vs-in-queue.md), [failed attempts](../../../references/aws-docs/administrator-guide/pages/0540-failed-callback-attempts.md).

### Hours, priority, and age changes

Use hours-of-operation overrides for holidays and temporary extensions/reductions rather than editing the base schedule. Resolve time zones explicitly.

Change routing priority/age deliberately:

- priority is relative and can starve lower-priority work;
- added age changes FIFO ordering;
- a callback retry placed at the back of a queue can be compensated only when business policy requires it;
- priority changes should be observable and bounded.

Sources: [hours](../../../references/aws-docs/administrator-guide/pages/0213-set-the-hours-of-operation.md), [overrides](../../../references/aws-docs/administrator-guide/pages/0214-set-overrides-for-extended-reduced-and-holiday-hours.md), [change priority/age](../../../references/aws-docs/administrator-guide/pages/0315-change-routing-priority-age.md).

## Validation and safe rollout

Create a matrix covering:

- every channel and initiation method;
- open, closed, holiday, and override hours;
- empty, normal, near-capacity, and full queues;
- no agents, one agent, concurrent agents, and proficiency mismatch;
- reject, timeout, agent error, and agent disconnect;
- queue, agent, flow, and external transfers;
- callback success, busy, voicemail, no answer, retry, and exhausted policy;
- recording/transcript and contact-chain correctness;
- dashboards/alarms and rollback.

Before change, export or record queues, routing profiles, priorities, delays, concurrency, flows, quick connects, hours, phone-number associations, and caller IDs. Stage changes on a test queue/routing profile and a small agent cohort. Validate with contact records and metrics, not only the agent UI.
