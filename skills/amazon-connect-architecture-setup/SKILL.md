---
name: amazon-connect-architecture-setup
description: Design Amazon Connect account, Region, instance, environment, integration, reliability, and migration architecture before implementation. Use for greenfield or migration planning, single-versus-multiple-instance decisions, workload decomposition, Well-Architected reviews, and production readiness; use narrower skills for detailed flow, routing, client SDK, or analytics implementation.
---

# Architect Amazon Connect

Start from workload requirements, not a console click path. Read [the architecture field guide](references/architecture-field-guide.md), then consult only the raw pages identified in [the source map](references/source-map.md).

## Required decisions

Establish these before producing resources or code:

- business units, countries, languages, channels, hours, concurrency, peak and failure loads;
- AWS accounts, Regions, environments, instance boundaries, identity source, and administrator model;
- PSTN/phone-number ownership, inbound/outbound policy, recording/retention, data residency, and encryption;
- routing ownership, flow/module strategy, Lambda/Lex dependencies, external CRM/profile/case systems;
- agent endpoint, browser/VDI/network/media path and custom CCP/Workspace needs;
- CTR, recording, transcript, metrics, event, data-lake, audit, and observability consumers;
- RTO/RPO, regional failover, quota headroom, rollback, and operational ownership.

## Workflow

1. Draw the five workload layers: telephony; Connect interface/API; flows/IVR; agent workstation; metrics/reporting.
2. Decide instance/account/Region topology. Multiple instances create independent configuration, identity, reporting, quota, number, and operational boundaries; do not use them as a reflexive substitute for tagging and hierarchy.
3. Define a resource graph and creation order. Separate immutable identifiers and environment configuration from flow content.
4. Make all external integrations explicit: trust principal, invocation path, timeout, retry, idempotency, encryption, failure branch, and observability.
5. Model normal, degraded, and regional-failure paths, including what happens to active contacts and agent sessions.
6. Create validation gates for quotas, test contacts, agent readiness, record delivery, alarms, security, rollback, and cost.

## Architectural invariants

- Treat the agent workstation and its last-mile network as customer-managed; Connect's managed-service resilience does not repair local audio, browser, headset, VDI, or ISP failures.
- Keep flows small and data-driven. Prefer reusable modules and configuration lookups over a one-phone-number/one-flow explosion.
- Do not place secrets in contact attributes, flow JSON, client JavaScript, logs, or CTRs.
- Do not claim that S3 archival leaves console playback intact; lifecycle transitions can break the contact-record link.
- Direct Connect is not automatically lower latency or more secure than the encrypted public path; validate the actual media route.
- Load and penetration testing has service-specific approval/policy constraints. Confirm them before generating traffic.
- Treat current quotas, supported Regions, channel availability, phone-number rules, and pricing as live-verification items.

## Output

Return a resource/dependency graph, data/control/media flows, environment strategy, failure model, IAM boundaries, deployment order, verification plan, cost drivers, and unresolved live facts. Do not imply that architecture approval authorizes deployment.

## References

- [Architecture field guide and templates](references/architecture-field-guide.md)
- [AWS page ownership for this skill](references/source-map.md)
- [Complete Administrator Guide snapshot](../../references/aws-docs/administrator-guide/amazon-connect-administrator-guide.md)
