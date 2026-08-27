---
name: amazon-connect-outbound-campaigns
description: Design, implement, operate, and troubleshoot Amazon Connect outbound campaigns and journeys across voice, SMS, and email. Use for Customer Profiles segments, CAMPAIGN flows, templates, schedules, communication limits, dialing requests, delivery receipts, lifecycle APIs, compliance, metrics, retries, and campaign production readiness.
---

# Build Amazon Connect outbound campaigns

Start with [the campaign field guide](references/outbound-campaigns-field-guide.md). Use [the source map](references/source-map.md) to reach every campaign page in the local AWS snapshot.

## Establish the campaign contract

Before creating resources, define channel, campaign type, audience/segment, lawful basis and consent, suppression lists, local-time window, contact frequency, caller/sender identity, template/version, routing capacity, agent or agentless mode, retry policy, outcome taxonomy, and deletion/retention requirements.

The bundled guide distinguishes managed campaigns from multi-step/multi-channel journeys and documents both current `connectcampaignsv2` lifecycle operations and the older dial-request workflow. Do not mix API generations or assume a similarly named operation has the same resource model.

## Creation order

1. Enable the required outbound channels and verify country, number, email, SMS, reputation, and quota prerequisites.
2. Configure KMS, service-linked role, IAM, Customer Profiles domain and segment, knowledge base, message templates, and channel endpoints.
3. Create a contact flow with type `CAMPAIGN`; validate every terminal and error path.
4. Publish a flow version. Campaigns require the version-qualified flow ARN.
5. Create the campaign with source segment, all used channel subtype configurations, schedule, recipient local-time policy, communication limits, and tags.
6. Start it only after dry-run counts, suppression/consent reconciliation, capacity, metrics, alarms, pause/stop, and rollback are verified.
7. Reconcile campaign events, delivery receipts, contact records, disconnect reasons, costs, complaints, opt-outs, and downstream customer state.

## Reliability and compliance rules

- Every flow path must terminate; bounded retries must check delivery state and must not create a cross-channel retry loop.
- Use stable idempotency/client tokens. A retried request with a new token is a new attempt and may contact the recipient again.
- Interpret throttling as backpressure. Stop admission, jitter retries, and monitor agent/telecom capacity rather than hammering the API.
- Enforce quiet hours and limits against the recipient's local time, including unknown/invalid time zones.
- Recheck consent and suppression immediately before admission and again before a consequential retry where the source may have changed.
- Separate `EXPIRED` capacity outcomes from destination/configuration/telecom failures and from successful contacts.
- Give operators tested pause, resume, stop, and emergency suppression procedures.

## Output

Return the resource graph and creation order, versioned campaign-flow JSON, CLI/SDK plan, IAM/KMS boundaries, consent/quiet-hour/retry model, capacity assumptions, metric and event reconciliation, alarms, runbook, and a list of volatile facts to verify live. Do not start or expand a campaign without explicit authorization.

## References

- [Outbound campaign field guide and code](references/outbound-campaigns-field-guide.md)
- [AWS page ownership for this skill](references/source-map.md)
- [Developer Guide outbound API snapshot](../../references/aws-docs/developer-guide/pages/0005-api-outbound-campaign-calls.md)
- [Complete Administrator Guide snapshot](../../references/aws-docs/administrator-guide/amazon-connect-administrator-guide.md)
