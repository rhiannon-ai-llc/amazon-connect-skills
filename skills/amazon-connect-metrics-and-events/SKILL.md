---
name: amazon-connect-metrics-and-events
description: Build Amazon Connect observability with real-time and historical metrics, contact records and events, agent event streams, CloudWatch, CloudTrail, EventBridge, Kinesis, alarms, dashboards, and operational investigations. Use when measuring routing, agent, queue, contact, API, flow, or media behavior.
---

# Observe Amazon Connect

Choose the data source from the question's latency, grain, retention, and correction semantics. Do not substitute a similarly named metric for a contact-level fact.

## Route the task

- Read [source selection](references/operations.md#source-selection) to choose real-time metrics, historical metrics, contact records, contact events, agent events, CloudWatch, CloudTrail, or EventBridge.
- Read [stream processing](references/operations.md#event-and-stream-processing) for schemas, deduplication, ordering, forward compatibility, and contact-leg correlation.
- Read [dashboards and alarms](references/operations.md#dashboards-alarms-and-queries) for useful calculations and alert boundaries.
- Use <code>$amazon-connect-data-lake</code> for durable SQL analytics over shared tables.

## Preserve these invariants

- Most metrics are derived from contact records, but their names and grains are not interchangeable. Read the exact definition before calculating a KPI.
- Real-time dashboard cells refresh on different schedules; a 15-second page refresh does not make every underlying metric 15-second data.
- Contact records are retained in the instance for 24 months. Stream or share data when longer retention is required.
- Contact and agent events can be duplicated, delayed, updated, or observed out of order. Dedupe with event/contact identifiers and retain event time plus ingestion time.
- Consumers must ignore unknown fields and event types so additive schema changes do not break processing.
- COMPLETED occurs after after-contact work. Some chat edge cases can lack the completion event; reconciliation needs another authoritative source.
- Historical report intervals, lookback windows, cell limits, and scheduled-report limits differ. A truncated report is not a complete dataset.

## Deliverable

State the metric definition, source, grain, time zone, interval, event-time rule, joins, correction/deduplication rule, retention, alert window, and validation against a known contact. Include exact queries or event patterns when requested.

Do not enable streams, trails, rules, or alarms without an explicit account, Region, instance, destination, and authorization.

## Sources

- [Focused metrics and event operations](references/operations.md)
- [Complete owned-page source map](references/source-map.md)
- [Raw contact event model](../../references/aws-docs/administrator-guide/pages/0527-contact-events.md)
- [Raw CloudWatch metrics guide](../../references/aws-docs/administrator-guide/pages/0548-monitor-cloudwatch-metrics.md)
