---
name: amazon-connect-agent-operations
description: Train and support Amazon Connect agents using CCP and agent workspace for status, next status, voice, chat, email, tasks, transfers, multi-party contacts, customer profiles, cases, recommendations, Voice ID, logs, and workstation troubleshooting.
---

# Run and support agent operations

Start with the channel, contact state, agent state, routing capacity, UI surface, and exact timestamp. Distinguish expected CCP lifecycle behavior from routing, permission, browser, network, or device defects.

## Route the task

- Read [agent lifecycle](references/operations.md#agent-lifecycle) for login, availability, next status, ACW, and contact slots.
- Read [channel playbooks](references/operations.md#channel-playbooks) for voice, chat, email, and task handling.
- Read [transfers and multi-party work](references/operations.md#transfers-and-multi-party-work) before training on consultation, conference, quick connect, or context transfer.
- Read [support and evidence collection](references/operations.md#support-and-evidence-collection) for CCP logs, QualityMetrics, workstation isolation, and support escalation.
- Use <code>$amazon-connect-networking-and-vdi</code> for media-path analysis and <code>$amazon-connect-email-sms-messaging</code> for channel administration.

## Preserve these invariants

- Setting a next status stops new routing, clears completed ACW slots, and transitions only after remaining connected contacts finish.
- Rejecting, missing, or timing out an offered contact is not the same as ending a connected contact; capture the contact state before troubleshooting.
- Transfers can create multiple linked contact records. Preserve the initial/previous/next relationship in investigations.
- Agents see quick connects from queues in their routing profile, including the default outbound queue.
- A customer is placed on hold during a consult transfer until the agent joins, leaves, or returns.
- Mobile devices are not supported for CCP softphone operation in this snapshot.
- CCP logs do not survive a browser refresh. Download <code>agent-log.txt</code> before reproducing again or refreshing.

## Deliverable

For training, give a role- and channel-specific procedure with expected UI state and recovery. For incidents, provide a timestamped evidence bundle, narrow reproduction, contact IDs, agent/browser/device details, CCP and media metrics, likely layer, mitigation, and escalation package.

Do not expose transcripts, customer attributes, phone numbers, email addresses, or authentication data in shared logs. Redact before distribution.

## Sources

- [Focused agent operations and support guide](references/operations.md)
- [Complete owned-page source map](references/source-map.md)
- [Raw agent training guide](../../references/aws-docs/administrator-guide/pages/1094-agent-training-guide.md)
- [Raw troubleshooting guide](../../references/aws-docs/administrator-guide/pages/1133-troubleshooting.md)
