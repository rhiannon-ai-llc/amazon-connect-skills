---
name: amazon-connect-data-lake
description: Configure, query, govern, and retain Amazon Connect analytics data-lake shares with AWS RAM, Lake Formation, Glue resource links, Athena, cross-account grants, table schemas, joins, deduplication, and archival. Use for durable SQL analytics rather than console reports.
---

# Operate the Amazon Connect data lake

Model the provider account, consumer account, share, resource links, Lake Formation grants, Athena workgroup, and owned archival storage as separate resources. Treat AWS-managed shared tables as append-and-correct datasets, not mutable application tables.

## Route the task

- Read [association and permissions](references/operations.md#associate-and-authorize) for CLI setup, RAM invitations, resource links, and cross-account grants.
- Read [schema and query design](references/operations.md#schema-and-query-design) before joining contacts, agents, queues, evaluations, or conversational analytics.
- Read [retention and productionization](references/operations.md#retention-and-productionization) for CTAS/UNLOAD, scheduled queries, reconciliation, and cost controls.

## Preserve these invariants

- The initial RAM invitation expires after 12 hours. Accept it before configuring the consumer-side resource links.
- Each shared table needs a resource link. Cross-account consumers need both DESCRIBE on the resource link and SELECT on the target table.
- Grant table access individually; a broad database grant does not replace the two-table-grant pattern in this workflow.
- Delivery is at least once. Records can repeat and late corrections can arrive; deduplicate by the documented primary key and freshness/version fields for that table.
- Consumers must tolerate additive columns and unknown enum values.
- Data is retained on a fixed rolling 25-month window with a 00:00 UTC cutoff. Export required history to storage you own before expiration.
- Every table has its own timestamp, partition, and primary-key semantics. Do not apply one universal contact ID or date column.

## Deliverable

Return the account/resource graph, exact grants, resource-link names, table-level source map, deduplication query, UTC boundary rules, retention job, validation query, cost guardrails, and rollback/revocation plan.

Association, sharing, Lake Formation grants, and archival writes require explicit account targets and authorization.

## Sources

- [Focused data-lake operations and SQL](references/operations.md)
- [Complete owned-page source map](references/source-map.md)
- [Raw access procedure](../../references/aws-docs/administrator-guide/pages/1044-access-the-data-lake.md)
- [Raw data-lake SQL examples](../../references/aws-docs/administrator-guide/pages/1060-reference-queries.md)
