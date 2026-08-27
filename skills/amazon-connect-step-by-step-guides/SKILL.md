---
name: amazon-connect-step-by-step-guides
description: Build Amazon Connect step-by-step guides and views for agent workspace, including Show view flows, AWS-managed and custom views, UI builder, dynamic and conditional fields, actions, screen pops, chat deployment, disposition codes, and PII handling.
---

# Build step-by-step guides and views

Treat a guide as a second contact and flow-driven UI contract, not static page content. Define the invocation event, view input schema, agent action outputs, flow branches, security permissions, and transcript impact together.

## Route the task

- Read [guide architecture](references/operations.md#guide-architecture) for contact lifecycle, event flows, security profiles, and concurrency.
- Read [view contracts](references/operations.md#view-contracts) for managed/custom views, CLI creation, inputs, outputs, actions, and publication.
- Read [invocation patterns](references/operations.md#invocation-patterns) for contact-start, screen pop, chat, ACW disposition, conditional UI, and manager use.
- Read [privacy and validation](references/operations.md#privacy-and-validation) before collecting customer or agent-entered data.

## Preserve these invariants

- The Show view block creates or uses a guide flow and a separate chat contact/contact record. Default and disconnect flows can make one guide consume two active chat slots.
- Only published view versions are selectable in Show view.
- Complex runtime data is commonly produced by Lambda and passed as JSON; define the exact input schema and guard missing fields.
- AWS-managed Form view outputs are nested beneath <code>FormData</code>; custom view form outputs are returned directly.
- A DefaultFlowForAgentUI starts when the contact is offered, not when the agent accepts it.
- Agent guide input is written to the transcript by default. Configure conversational analytics redaction for sensitive values.
- UI-builder sample data is preview-only and is not supplied to agents at runtime.

## Deliverable

Provide the contact/event trigger, flow and view IDs/versions, input and output schema, action-to-branch map, concurrency impact, permissions, redaction, failure/timeout behavior, publish procedure, test cases, and rollback.

Publishing views or flows and changing event-flow associations require an explicit instance and authorization.

## Sources

- [Focused guide and view operations](references/operations.md)
- [Complete owned-page source map](references/source-map.md)
- [Raw guide overview](../../references/aws-docs/administrator-guide/pages/0566-step-by-step-guides.md)
- [Raw custom view guide](../../references/aws-docs/administrator-guide/pages/0570-custom-views.md)
