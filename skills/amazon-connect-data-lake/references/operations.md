# Analytics data-lake operations

Amazon Connect shares AWS-managed analytics tables to a consumer account. The consumer accepts the AWS RAM share, creates Lake Formation resource links and grants, and queries through Athena.

## Associate and authorize

### Resource graph

~~~text
provider account
  Connect instance
    -> analytics data-set association
    -> AWS RAM share

consumer account
  RAM acceptance
    -> Lake Formation database
    -> one resource link per shared table
    -> DESCRIBE on resource link
    -> SELECT on target shared table
    -> Athena workgroup/query results bucket
~~~

The target account can be the provider account or a different consumer account.

### CLI association

Generate a skeleton:

~~~bash
aws connect batch-associate-analytics-data-set \
  --generate-cli-skeleton input > input_batch_association.json
~~~

Populate it:

~~~json
{
  "InstanceId": "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee",
  "DataSetIds": [
    "contact_record",
    "contact_flow_events",
    "contact_statistic_record",
    "contact_lens_conversational_analytics",
    "agent_queue_statistic_record",
    "agent_statistic_record",
    "contact_evaluation_record"
  ],
  "TargetAccountId": "123456789012"
}
~~~

Associate:

~~~bash
aws connect batch-associate-analytics-data-set \
  --cli-input-json file:///absolute/path/input_batch_association.json
~~~

Resolve exact data-set IDs from the current table pages. Do not assume a friendly display label is the API ID.

### RAM and resource links

Sharing creates an initial RAM invitation only for the first share; subsequent shares can reuse the accepted relationship. The invitation expires after 12 hours.

In the consumer account:

1. accept the RAM share;
2. ensure the operator is a Lake Formation data-lake administrator;
3. create or select the consumer database;
4. create one resource link for each shared table;
5. verify the auto-populated shared database/owner target;
6. query each link.

Smoke test:

~~~sql
SELECT *
FROM "connect_datalake"."contact_record"
LIMIT 10;
~~~

For cross-account access, each table needs both:

- DESCRIBE on the resource-link table;
- SELECT on the target shared table.

Repeat per table. A database-level grant does not replace this pattern in the documented workflow. Do not edit the target database/owner values surfaced for the shared table.

Sources: [access/CLI](../../../references/aws-docs/administrator-guide/pages/1044-access-the-data-lake.md), [associate/RAM/resource links](../../../references/aws-docs/administrator-guide/pages/1045-associate-tables.md), [resource-link permissions](../../../references/aws-docs/administrator-guide/pages/1046-manage-access-to-resource-link-tables.md).

## Schema and query design

### Table families

Read the family page before querying:

| Family | Typical subjects | Source |
|---|---|---|
| agent | agent activity/statistics/queue state | [agent data](../../../references/aws-docs/administrator-guide/pages/1048-agent-data.md) |
| contact | contact records, flow events, statistics | [contact data](../../../references/aws-docs/administrator-guide/pages/1049-contact-data.md) |
| contact analytics | transcripts/segments/categories/sentiment | [analytics](../../../references/aws-docs/administrator-guide/pages/1050-contact-analytics-data.md) |
| AI agent | AI-agent interactions and outcomes | [AI agent data](../../../references/aws-docs/administrator-guide/pages/1051-ai-agent-data.md) |
| flow | flow execution/event data | [flow data](../../../references/aws-docs/administrator-guide/pages/1052-flow-data.md) |
| bot analytics | bot turns/intents/outcomes | [bot data](../../../references/aws-docs/administrator-guide/pages/1053-bot-analytics-data.md) |
| cases | cases and related activity | [cases data](../../../references/aws-docs/administrator-guide/pages/1054-cases-data.md) |
| configuration | users, queues, routing/config resources | [configuration](../../../references/aws-docs/administrator-guide/pages/1055-configuration-data.md) |
| forecasting | forecasts and capacity | [forecasting](../../../references/aws-docs/administrator-guide/pages/1056-forecasting-data.md) |
| outbound campaigns | campaign contact/outcome data | [campaigns](../../../references/aws-docs/administrator-guide/pages/1057-outbound-campaigns-data.md) |
| resource tags | resource/tag relationships | [tags](../../../references/aws-docs/administrator-guide/pages/1058-resource-tags-data.md) |
| scheduling | schedules and activities | [scheduling](../../../references/aws-docs/administrator-guide/pages/1059-scheduling-data.md) |

The pages document each table's primary key, partition keys, timestamps, and fields. Those definitions are authoritative. There is no universal <code>contact_id + date</code> key.

### At-least-once upsert pattern

Delivery is at least once. Contact rows can be duplicated and later updates can arrive. Adapt the documented key and freshness field:

~~~sql
WITH ranked AS (
  SELECT
    r.*,
    row_number() OVER (
      PARTITION BY instance_id, contact_id
      ORDER BY last_update_timestamp DESC, ingestion_timestamp DESC
    ) AS rn
  FROM "connect_datalake"."contact_record" r
  WHERE initiation_timestamp >= TIMESTAMP '2026-08-01 00:00:00 UTC'
    AND initiation_timestamp <  TIMESTAMP '2026-09-01 00:00:00 UTC'
)
SELECT *
FROM ranked
WHERE rn = 1;
~~~

Field names above illustrate the algorithm; replace them with the exact names in the table definition. Use half-open UTC ranges to avoid double-counting period boundaries.

### Contact-chain joins

One interaction can produce multiple contact records through transfer, callback, disconnect, or email-reply behavior. Retain:

- ContactId as leg key;
- InitialContactId as journey root where populated;
- Previous/Next/Related IDs;
- InitiationMethod and Channel;
- queue and agent timestamps for each leg.

Do not join analytics segments to configuration tables by display name. Use documented IDs/ARNs and apply effective-time logic when configuration changes over time.

### Forward-compatible consumers

- Select named columns in production views rather than assuming column order.
- Preserve unknown enum values.
- Allow nullable new fields.
- Detect schema additions without failing scheduled jobs.
- Version curated views separately from AWS-managed tables.
- Keep a raw layer and a business-semantic layer.

Sources: [data type definitions](../../../references/aws-docs/administrator-guide/pages/1047-data-type-definitions.md), [AWS reference queries](../../../references/aws-docs/administrator-guide/pages/1060-reference-queries.md).

## Useful SQL patterns

### Safe boundary and queue slice

~~~sql
SELECT
  queue_id,
  count(*) AS contact_legs,
  avg(queue_duration) AS avg_queue_seconds
FROM "connect_datalake"."contact_record"
WHERE initiation_timestamp >= TIMESTAMP '2026-08-01 00:00:00 UTC'
  AND initiation_timestamp <  TIMESTAMP '2026-08-02 00:00:00 UTC'
  AND channel = 'VOICE'
GROUP BY queue_id;
~~~

Use exact field definitions; a duration might be stored in milliseconds, seconds, or derived timestamps depending on the table.

### Reconciliation

For a bounded UTC day:

1. dedupe the source table;
2. count contact legs by channel/initiation method;
3. count distinct initial journeys;
4. compare representative IDs to contact search/contact records;
5. compare interval aggregates to documented historical metrics;
6. explain differences from late updates, exclusions, time zone, or semantic grain.

Never declare a metric correct only because it produces a plausible chart.

### Athena controls

- use a dedicated workgroup;
- enforce an encrypted results location;
- set scanned-byte limits;
- partition-filter on the table's documented partition columns;
- use CTAS/UNLOAD for repeatable extracts;
- monitor failed queries and scanned bytes;
- tag workgroups and archival buckets;
- use least-privilege IAM and Lake Formation grants.

## Retention and productionization

The shared data has a fixed rolling 25-month retention window. The cutoff occurs at 00:00 UTC and cannot be changed. Each table determines age using its documented timestamp.

Archive before the boundary:

~~~text
scheduled EventBridge/Step Functions job
  -> Athena CTAS or UNLOAD for expiring UTC partition
  -> owned S3 bucket with encryption/versioning
  -> row-count/hash/manifest validation
  -> Glue catalog or Iceberg table
  -> lifecycle to lower-cost tier
  -> alert if missing/partial
~~~

Example UNLOAD shape:

~~~sql
UNLOAD (
  SELECT *
  FROM "connect_datalake"."contact_record"
  WHERE initiation_timestamp >= TIMESTAMP '2024-07-01 00:00:00 UTC'
    AND initiation_timestamp <  TIMESTAMP '2024-08-01 00:00:00 UTC'
)
TO 's3://owned-connect-archive/contact_record/year=2024/month=07/'
WITH (
  format = 'PARQUET',
  compression = 'SNAPPY'
);
~~~

Adjust dates so extraction leads expiration by a safety interval. An owned copy changes your compliance obligations: define retention, legal hold, deletion, access logging, KMS rotation, discovery, and subject-deletion handling.

Sources: [retention](../../../references/aws-docs/administrator-guide/pages/1061-data-retention.md), [reference queries](../../../references/aws-docs/administrator-guide/pages/1060-reference-queries.md).

## Verification and revocation

Verify:

- all intended data-set associations exist;
- RAM share accepted in the right account;
- every table has the correct resource link target;
- least-privilege principal can DESCRIBE the link and SELECT target;
- unauthorized principal cannot query;
- Athena results encrypt to the intended bucket/key;
- one known contact reconciles across raw contact, analytics, and configuration;
- duplicate and late-update tests produce one curated record;
- archive job is complete and queryable before retention cutoff.

Revocation order:

1. stop downstream jobs and document dependent consumers;
2. remove Lake Formation grants;
3. remove resource links when no longer needed;
4. disassociate data sets/share as authorized;
5. retain or delete owned exports under the data policy;
6. prove access is gone.
