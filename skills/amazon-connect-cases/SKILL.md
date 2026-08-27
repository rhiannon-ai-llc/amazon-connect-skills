---
name: amazon-connect-cases
description: Design, configure, automate, secure, observe, or troubleshoot Amazon Connect Cases domains, fields, templates, layouts, assignments, SLAs, related items, public Cases APIs, and case event streams. Use when the work is centered on a case lifecycle or aws.cases events; do not use for Customer Profiles identity/object ingestion, contact-flow JSON syntax, or the Customer Rules condition grammar.
---

# Amazon Connect Cases

Treat Cases as its own regional service domain associated with an Amazon Connect
instance and backed by Customer Profiles. A successful API call is not proof that
the agent experience, a Rules action, or an event consumer works end to end.

## Route the task

- Read [case domain, API, and model](references/case-domain-api-and-model.md) for
  onboarding, fields, templates versus layouts, API payloads, ownership, related
  items, SLAs, and safe create/update workflows.
- Read [events, security, and operations](references/case-events-security-and-operations.md)
  for EventBridge configuration and payloads, idempotent consumers, tag access,
  IAM, metrics, failure handling, and runtime verification.
- Use the generated [source map](references/source-map.md) to open every local
  Administrator Guide page assigned to this skill. The local AWS-native snapshot
  was captured 2026-08-27 UTC.

Use `$amazon-connect-customer-profiles` when the primary work is profile identity,
keys, mappings, or ingestion. Use `$amazon-connect-rules-language` for the exact
Customer Rules `RuleFunction` condition document. Use
`$amazon-connect-flow-language` for the Cases action inside a contact flow. Use
`$amazon-connect-api-automation` for broad Connect inventory or deployment
orchestration that is not Cases-specific.

## Operating workflow

1. Resolve account, Region, Connect instance ID/ARN, Cases domain ID, and the
   associated Customer Profiles domain. Never infer one identifier from a display
   name. Confirm Cases and Customer Profiles are enabled in the same intended
   environment.
2. Inventory `ListFields`, `ListTemplates`, `ListCaseRules`, event configuration,
   and relevant tags. Resolve custom field IDs; names are presentation text and
   are not API keys.
3. Model the change in dependency order: fields and single-select options, field
   conditions, template schema, layout, automation/SLAs, then event consumers.
   Every case is created from a template. A layout controls presentation; the
   template controls required fields.
4. Create with a stable `clientToken` derived from the upstream business command.
   Persist the returned `caseId`. Search is reconciliation, not a substitute for
   idempotency; `reference_number` is explicitly not guaranteed unique.
5. Update only intended fields and use the correct value union (`stringValue`,
   `doubleValue`, `booleanValue`, `emptyValue`, or `userArnValue`). Re-read the
   case when concurrent actors may write it; event timestamps do not provide an
   optimistic-lock token.
6. Configure security in both planes: IAM for API callers and Connect security
   profiles/tag access for agents. Exercise the exact role and tagged resource,
   not an administrator session.
7. Verify through the service API, agent workspace, and downstream side effect.
   For asynchronous work, observe EventBridge/SQS/Lambda or Rules action output;
   do not report success merely because configuration was accepted.

## Non-obvious invariants

- `customer_id` is a full Customer Profiles profile ARN, not a profile ID. It is
  required only when the selected template puts it in `requiredFields`; Cases
  still depends on Customer Profiles even when that field is optional.
- `case_id` is the immutable UUID. `reference_number` can be overridden, is a
  string, and can collide. A future-looking field in the snapshot must not be
  treated as deployed until the target account proves it exists.
- `status` option values, not labels, are stored. Making a select option inactive
  blocks future selection but does not rewrite existing cases.
- Assigned queue/user expresses ownership only. It does **not** route a contact or
  task. Agent dropdown visibility also depends on quick connects, queues, routing
  profiles, and view permissions.
- Template tags propagate to new cases, but tags supplied to `CreateCase` override
  conflicting template tags. This is an authorization-sensitive input.
- SLAs are related items. `last_closed_datetime` records the last close transition
  and does not prove the current case is closed. SLA `Overdue` continues until the
  target field reaches the target value.
- Case events contain the post-change values only for configured, non-null fields.
  Custom field UUIDs become JSON property names. A missing field in an event is
  not evidence that the field was cleared.
- `approximateChangeTime` is useful for per-case ordering but is not a transaction
  version. Consumers must be duplicate-tolerant and reconcile ambiguous ordering
  with `GetCase`.
- SLA-breach rules require `relatedItemData.includeContent=true` in the case event
  configuration. Adding a new custom field requires updating included event data.

## Security, idempotency, and observability

- Keep API identities least-privileged to `cases:*` actions and resource types
  actually used. Console onboarding additionally crosses `connect`, `profile`,
  directory, and sometimes service-linked-role IAM boundaries.
- Treat case fields, comments, contact ARNs, and event payloads as customer data.
  Encrypt queues and logs, redact application logs, limit SQS/DLQ access, and set
  retention intentionally.
- Use the same `clientToken` only for retries of the same logical create. A new
  token means a new case. For event consumers, persist the EventBridge event ID
  and a per-case high-water mark; make downstream actions idempotent too.
- Alarm on DLQ depth, consumer age, Lambda errors/throttles, missing event
  heartbeat/tests, Rules action failure events, and material divergence between
  case metrics and consumer projections.
- `CURRENT_CASES` is a point-in-time metric; the snapshot recommends a query
  window no longer than five minutes. Reopen/resolution metrics count actions,
  not distinct cases.

## Delivery contract

Return concrete IDs/ARNs separately from friendly names, the intended state,
the exact API/CLI payload or code, least-privilege requirements, rollback or
compensation behavior, and verification evidence. State explicitly what was not
live-tested. Destructive actions such as deleting a domain, template, field, or
bulk case data require an explicit target and impact check.
