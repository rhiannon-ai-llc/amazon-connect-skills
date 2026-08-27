---
name: amazon-connect-email-sms-messaging
description: Configure and operate Amazon Connect email and SMS channels, including SES addresses and domains, templates, quick responses, routing, attachments, AWS End User Messaging SMS numbers, two-way messaging, flows, opt-out compliance, and agent handling.
---

# Operate Connect email and SMS

Treat email and SMS as regulated asynchronous messaging channels with separate provisioning, routing, flow, storage, identity, and compliance boundaries. Do not model either as voice with text payloads.

## Route the task

- Read [SMS provisioning and compliance](references/operations.md#sms) for number procurement, two-way setup, branching, sandbox, registrations, spend, and opt-out handling.
- Read [email setup and routing](references/operations.md#email) for instance enablement, domains and addresses, SES, queues, routing profiles, flows, templates, and agent permissions.
- Read [attachments, templates, and quick responses](references/operations.md#content-and-attachments) for CORS, storage, personalization, lifecycle, and custom CCP behavior.
- Read [operations and observability](references/operations.md#operations-and-observability) for tests, quotas, failures, and agent experience.

## Preserve these invariants

- One phone number shared for both voice and SMS is not supported.
- SMS number capabilities cannot be changed after purchase. Required registrations can take up to 15 business days, and the lease fee continues while registration is pending.
- AWS End User Messaging SMS normally intercepts STOP and HELP. Those messages do not reach Connect. Self-managed opt-out transfers legal and operational responsibility to you.
- Branch SMS flow logic on Segment attribute <code>Subtype == connect:SMS</code>.
- Email attachments require correct S3 CORS and permissions. Attachment failures can make email appear broken even when routing succeeds.
- An email queue has one default From address and up to 49 additional From addresses in this snapshot.
- The default outbound queue controls which From addresses are available. Email thread visibility is not restricted by security profiles in the same way as action permissions.
- Limits, supported countries, registration types, SES behavior, and quotas are time-sensitive; verify live before production.

## Deliverable

Provide provisioning dependencies, compliance owner, address/number inventory, queue and routing settings, flow graph, storage/CORS, security profiles, templates and personalization, test matrix, opt-out or bounce/complaint handling, observability, and rollback.

Number procurement, production messaging, domain configuration, opt-out changes, and address creation require explicit account/instance targets and authorization.

## Sources

- [Focused email and SMS operations](references/operations.md)
- [Complete owned-page source map](references/source-map.md)
- [Raw SMS setup](../../references/aws-docs/administrator-guide/pages/0119-set-up-sms-messaging.md)
- [Raw email setup](../../references/aws-docs/administrator-guide/pages/0154-set-up-email.md)
