# Metrics, events, and observability operations

Choose a source by semantic fit, not convenience. Similar labels can represent counts of contacts, durations, current state, or service health.

## Source selection

| Question | Primary source | Latency/grain | Main caveat |
|---|---|---|---|
| What is happening in queues now? | real-time metrics | current/near-real-time | fields refresh on different schedules |
| How did queues/agents perform in intervals? | historical metrics | 15/30 minute, daily, total | report windows and cell caps |
| What happened to one interaction? | contact record | per contact leg | transfer/callback chains create records |
| React to lifecycle transitions | contact events/EventBridge | near real-time | duplicate/out-of-order/additive schema |
| Reconstruct agent state | agent event stream/Kinesis | snapshots over time | apply Current/Previous snapshots in event order |
| Service capacity and failures | CloudWatch | aggregate | namespace/dimension selection |
| Who called an API? | CloudTrail | API audit | not an ordered business event stream |
| Service domain event | EventBridge | typed service event | delivery semantics and target retries |
| Long-lived SQL analytics | data lake | shared tables | at-least-once and fixed retention |

Most service metrics are derived from contact records. Read [the exact metric definition](../../../references/aws-docs/administrator-guide/pages/0468-metric-definitions.md). For example, <code>AGENTS_AFTER_CONTACT_WORK</code> counts contacts in ACW, not a distinct-agent population.

Contact records are accessible in the instance for 24 months. Stream/share them for longer retention. The data lake has its own fixed 25-month rolling window.

### Refresh and report limits

The real-time report page refreshes about every 15 seconds only in the active browser tab, but underlying fields vary:

- agent activity/availability reflects activity plus a small processing delay;
- agent near-real-time metrics update with activity;
- contact near-real-time metrics can appear roughly one minute after the contact ends.

Historical snapshot limits:

- 15-minute intervals: query up to three days at once for the past 35 days;
- 30-minute intervals: up to three days per query within available retention;
- daily/total: up to 31 days at once;
- interactive historical report: 120,000 cells, then truncation;
- scheduled report: 200,000 cells, then failure rather than truncation.

Only active queues appear in relevant reports. A missing row can therefore be configuration/state, filter, access control, or data-latency—not necessarily zero.

Sources: [metrics overview](../../../references/aws-docs/administrator-guide/pages/0467-metrics-dashboards-and-insights.md), [real-time refresh](../../../references/aws-docs/administrator-guide/pages/0496-how-often-real-time-metrics-refresh-in-connect-customer.md), [historical limits](../../../references/aws-docs/administrator-guide/pages/0512-report-limits.md), [missing rows](../../../references/aws-docs/administrator-guide/pages/0504-troubleshoot-no-metrics-or-too-few-rows-in-a-report.md).

## Event and stream processing

### Contact events

Available event types in the snapshot include:

~~~text
AMD_DISABLED
INITIATED
CONNECTED_TO_SYSTEM
CONTACT_DATA_UPDATED
QUEUED
CONNECTED_TO_AGENT
DISCONNECTED
COMPLETED
PAUSED
RESUMED
WEBRTC_API
~~~

COMPLETED means the contact fully ended, including ACW. DISCONNECTED means the media/contact disconnected and can precede ACW. For a chat whose agent goes offline without clearing the contact, COMPLETED can be absent and ACW end data can be inconsistent.

Use a tolerant envelope:

~~~json
{
  "eventType": "CONNECTED_TO_AGENT",
  "eventTimestamp": "2026-08-26T15:04:05.123Z",
  "instanceArn": "arn:aws:connect:REGION:ACCOUNT:instance/INSTANCE",
  "contact": {
    "contactId": "CONTACT",
    "initialContactId": "INITIAL",
    "previousContactId": "PREVIOUS",
    "relatedContactId": "RELATED",
    "channel": "VOICE",
    "initiationMethod": "INBOUND"
  }
}
~~~

This is a compact consumer model, not the full AWS payload. Preserve the original event in immutable raw storage and parse only known fields. Ignore unknown fields and event types; alert on them for visibility without failing the consumer.

Suggested dedupe key when the envelope lacks an explicit unique ID:

~~~text
instanceArn + contactId + eventType + eventTimestamp
~~~

If the actual envelope includes an event ID, prefer it. Treat CONTACT_DATA_UPDATED as a correction/upsert signal. Retain event time and ingestion time and allow bounded late arrival.

Correlate contact chains using InitialContactId, PreviousContactId, NextContactId where available, and RelatedContactId. Do not group only on ContactId when computing customer journeys, transfers, callbacks, disconnect flows, or email replies.

Sources: [contact events](../../../references/aws-docs/administrator-guide/pages/0527-contact-events.md), [contact chain](../../../references/aws-docs/administrator-guide/pages/0526-contacts-contact-chains-and-contact-attributes.md), [record model](../../../references/aws-docs/administrator-guide/pages/0528-contact-records-data-model.md), [contact states](../../../references/aws-docs/administrator-guide/pages/0537-about-contact-states.md).

### Agent event stream

Agent events contain:

- AWSAccountId, AgentARN, InstanceARN;
- CurrentAgentSnapshot and PreviousAgentSnapshot;
- AgentStatus and NextAgentStatus;
- routing profile, default outbound queue, inbound queues;
- channel MaximumSlots and AvailableSlots;
- active Contacts;
- EventId, EventTimestamp, EventType, Version.

Processing pattern:

~~~text
Kinesis record
  -> validate envelope and retain raw
  -> dedupe EventId
  -> partition by AgentARN
  -> order by EventTimestamp with bounded lateness
  -> apply CurrentAgentSnapshot as authoritative state
  -> emit normalized status/contact-slot changes
  -> reconcile heartbeat/snapshot gaps
~~~

Do not compute state only by applying inferred deltas; the snapshots exist to recover. Never use display names as keys. Preserve ARN and version.

Sources: [agent streams](../../../references/aws-docs/administrator-guide/pages/0521-agent-event-streams.md), [enable streams](../../../references/aws-docs/administrator-guide/pages/0522-enable-agent-event-streams-to-report-agent-activity-in-connect-customer.md), [sample event](../../../references/aws-docs/administrator-guide/pages/0523-sample-agent-event-stream-in-connect-customer.md), [data model](../../../references/aws-docs/administrator-guide/pages/0525-agent-event-streams-data-model-in-connect-customer.md).

### EventBridge and CloudTrail

Connect emits EventBridge categories including contact, rule, evaluation, screen recording, and Voice ID events. Voice ID uses the default event bus in the snapshot. Event rules should:

- match source and detail-type narrowly;
- send failures to a DLQ;
- make targets idempotent;
- set retry and age policies;
- preserve the original event;
- avoid PII in log labels/metric dimensions.

CloudTrail records public Connect API activity. It is the audit source for actor, request, response metadata, and errors, not a perfectly ordered contact lifecycle. Correlate by request/event identifiers and time window. The updated admin site and CloudTrail integration depend on the Connect service-linked role.

Sources: [CloudTrail](../../../references/aws-docs/administrator-guide/pages/0549-logging-service-api-calls.md), [EventBridge](../../../references/aws-docs/administrator-guide/pages/0550-eventbridge-events-emitted-by-connect-customer.md).

## Dashboards, alarms, and queries

### Metric specification

Every KPI should declare:

~~~yaml
name: service-level-30s
population: inbound voice contacts offered to support queues
numerator: eligible contacts answered within 30 seconds
denominator: eligible offered contacts
exclusions: documented short-abandon rules
time_basis: UTC event time
interval: 15 minutes
source: historical metrics
dimensions: [queue]
late_data_policy: recompute through T+24h
validation: reconcile to five known contact chains
~~~

Do not omit population/exclusion/time rules. Those omissions create dashboards that disagree while all formulas appear reasonable.

### CloudWatch alarm candidates

Use business-aware thresholds and composite/context alarms where useful:

- concurrent active contacts as percentage of quota;
- breached service quota;
- throttled API calls;
- flow errors and fatal flow errors;
- queue capacity/longest wait;
- call-recording upload failures;
- audio packet loss and call quality indicators.

Alarm on sustained windows, not a single sparse data point. Include instance and queue dimensions correctly; never aggregate unlike dimensions. Link each alarm to a runbook and a dashboard showing traffic volume.

Sources: [CloudWatch metrics](../../../references/aws-docs/administrator-guide/pages/0548-monitor-cloudwatch-metrics.md), [real-time alerts](../../../references/aws-docs/administrator-guide/pages/0497-create-alerts-on-real-time-metrics.md).

### ACW and transfer calculations

ACW is bounded by agent after-contact-work start/end timestamps. COMPLETED is after ACW. Agent event streams can reconstruct state, but the contact record is the per-contact source.

Transfers and conferences require contact-chain joins. Validate:

- which leg was queued/connected;
- which agent handled each leg;
- whether queue wait restarted;
- initial versus transfer initiation method;
- callback child legs;
- after-contact work on each handled leg.

Sources: [ACW calculation](../../../references/aws-docs/administrator-guide/pages/0524-determine-the-contact-center-agent-s-acw-after-contact-work-time.md), [transfers/conferences](../../../references/aws-docs/administrator-guide/pages/0534-identify-conferences-and-transfers.md).

## Production checklist

- Define source, grain, latency, retention, time zone, and correction behavior.
- Preserve raw records/events before transformation.
- Dedupe and order with stable IDs and event time.
- Make parsers forward compatible.
- Encrypt destinations and use least-privilege stream/resource policies.
- Redact customer attributes/transcripts from logs and metric dimensions.
- Reconcile stream aggregates against a bounded set of contact records.
- Exercise target retry, DLQ replay, duplicate delivery, schema addition, and late update.
- Monitor consumer lag, failed records, throttles, missing partitions, and cost.
- Keep snapshot-sensitive quota/report limits in configuration, not hard-coded forever.
