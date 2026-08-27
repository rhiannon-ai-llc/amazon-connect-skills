---
name: amazon-connect-instance-and-channels
description: Design, create, and change Amazon Connect instances and their voice, chat, task, video, and core storage settings. Use for instance topology, immutable setup choices, channel enablement, phone-number association, recording storage, or pre-production readiness; use the dedicated messaging skill for email and SMS implementation.
---

# Build Amazon Connect instances and channels

Treat an instance as a durable security, identity, storage, quota, and routing boundary. Start from the business isolation requirement; do not begin by copying console clicks.

## Choose the operating mode

- For single-versus-multiple-instance design, read [instance and channel operations](references/operations.md#topology).
- For creation or settings changes, read [the creation contract](references/operations.md#creation-and-immutable-choices).
- For voice, chat, task, video, screen sharing, recording, or phone-number readiness, read [the channel runbooks](references/operations.md#channel-readiness).
- For SMS or email, use <code>$amazon-connect-email-sms-messaging</code>. For detailed network allowlisting, use <code>$amazon-connect-networking-and-vdi</code>.

## Preserve these invariants

- Identity management is selected at creation and cannot later be changed. The instance access-URL label is globally unique and cannot be renamed.
- Prefer one instance, or one Global Resiliency replica pair, unless regulatory residency, organization isolation, independent administration, geographic agent placement, or blast-radius requirements justify more.
- Enabling a storage bucket is only the instance-side prerequisite for call or screen recording. A flow must also enable the recording behavior.
- S3 Object Lock compliance mode is not supported for the default Connect storage configuration.
- Attachment storage needs the documented CORS configuration. A broken CORS policy can surface as missing chat attachments or an unusable email channel.
- Early media is normally useful, but it is not supported by the Transfer to phone number flow block.
- Quotas, Regions, available number types, supported countries, and newly released channel behavior are snapshot-sensitive. Verify them live before committing capacity or procurement.

## Produce an actionable design

Return the topology decision, immutable choices, resource graph, IAM and security-profile implications, storage/KMS choices, flow dependencies, quotas, tests, rollback limits, and exact bundled source pages used. For changes, distinguish reversible settings from decisions that require a new instance or migration.

Never create an instance, claim a phone number, publish a flow, enable recording, or alter production storage without an explicit account, Region, instance, and mutation authorization.

## Sources

- [Focused operations and implementation examples](references/operations.md)
- [Complete owned-page source map](references/source-map.md)
- [Complete Administrator Guide navigation](../../references/aws-docs/administrator-guide/nav-tree.md)
- [Administrator Guide manifest and provenance](../../references/aws-docs/administrator-guide/manifest.md)
