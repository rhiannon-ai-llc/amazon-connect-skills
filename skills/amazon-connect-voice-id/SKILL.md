---
name: amazon-connect-voice-id
description: Decommission, audit, migrate, or interpret legacy Amazon Connect Voice ID integrations and data. Use for post-end-of-support inventory, speaker/fraudster export evidence, domain deletion, flow/client cleanup, event-history interpretation, replacement authentication design, and incident response. Do not use to propose a new Voice ID deployment.
---

# Retire Amazon Connect Voice ID

Amazon Connect Voice ID reached end of support on **May 20, 2026**; new customers had already been closed since May 20, 2025. The current workspace date is after the end-of-support date. Do not create, enable, extend, or recommend a new Voice ID implementation.

Use [the decommission field guide](references/voice-id-decommission-field-guide.md) for a controlled retirement. [The source map](references/source-map.md) and bundled Administrator Guide preserve the historical feature and API documentation for migration, evidence, and old-system interpretation only.

## Required outcome

1. Inventory every account, Region, Connect instance, legacy integration association, Voice ID domain, KMS key, flow block, Streams/UI dependency, speaker, fraudster, watchlist, batch job, EventBridge rule, export, log, alarm, and IAM grant.
2. Determine whether the APIs remain reachable. Access may be unavailable after end of support; record exact errors and use retained inventories, CloudTrail, configuration snapshots, and AWS Support where necessary.
3. Export only the identifiers and metadata the organization is legally permitted and operationally required to retain. Voiceprints/audio are sensitive biometric data; do not repurpose them into a replacement without explicit legal basis and a supported migration path.
4. Select a replacement such as an evaluated AWS Marketplace partner or a non-biometric method such as a one-time passcode delivered with AWS End User Messaging SMS. Re-model fraud and account-recovery risk; an OTP is not equivalent to continuous voice fraud detection.
5. Remove Voice ID flow blocks and client affordances behind a tested feature flag, replace agent procedures, and preserve a safe fallback.
6. Delete domains in every account and Region after retention/hold approval. Domain deletion removes all stored customer data and is irreversible.
7. Remove integration associations, events, IAM, KMS grants/keys, UI code, metrics, and documentation only after deletion and replacement verification.
8. Produce evidence of coverage, deletion attempts/results, inaccessible residuals, approvals, and residual risk.

## Safety rules

- Never run `DeleteDomain` from an unreviewed list or before export/legal-hold approval; enumerate and have a second party validate account, Region, domain ID, and KMS dependency.
- Keep the old KMS key accessible until every required export or re-encryption/deletion operation has conclusively finished.
- Do not treat a historical `authenticationResult.decision` or score as a durable identity assertion in a new system.
- Deduplicate best-effort historical EventBridge records with `detail.sourceId`; missing events are possible.
- Use data-minimizing evidence. Hash or securely escrow sensitive exports and restrict who can read them.
- Verify current service/API reachability and replacement-service terms live.

## Output

Return an account/Region/domain inventory, replacement decision, phased cutover, flow/client changes, data-retention and deletion plan, IAM/KMS cleanup, test matrix, rollback boundary, and signed evidence checklist. If access has already ended, distinguish confirmed deletion from inability to query.

## References

- [Voice ID decommission and migration field guide](references/voice-id-decommission-field-guide.md)
- [AWS page ownership for this legacy skill](references/source-map.md)
- [Complete Administrator Guide snapshot](../../references/aws-docs/administrator-guide/amazon-connect-administrator-guide.md)
