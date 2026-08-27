# Case events, security, and operations

Use this reference when a case change must leave the Cases service boundary or
when production correctness depends on permissions, tags, metrics, and failures.

## Enable only the data consumers require

Cases publishes near-real-time events to the account's default EventBridge bus in
the same Region as the Cases domain. The minimal event contains metadata. Included
case fields and related-item content are opt-in.

```bash
aws connectcases put-case-event-configuration \
  --domain-id "$CASES_DOMAIN_ID" \
  --event-bridge '{
    "enabled": true,
    "includedData": {
      "caseData": {
        "fields": [
          {"id":"status"},
          {"id":"title"},
          {"id":"customer_id"},
          {"id":"priority-custom-field-uuid"}
        ]
      },
      "relatedItemData": {"includeContent": true}
    }
  }'
```

Use `ListFields` to resolve custom UUIDs. Re-apply this configuration when a new
custom field becomes relevant. `includeContent=true` is required for case SLA
breach Rules to work correctly. Including comment bodies or other content raises
the data classification of the event pipeline.

An EventBridge pattern for all case changes is:

```json
{
  "source": ["aws.cases"],
  "detail-type": ["Amazon Connect Cases Change"]
}
```

Prefer a narrow downstream pattern or filter in the consumer when only one event
type matters. Common detail event types include `CASE.CREATED`, `CASE.UPDATED`,
and `RELATED_ITEM.CREATED`.

## Event contract

```json
{
  "version": "0",
  "id": "event-id",
  "detail-type": "Amazon Connect Cases Change",
  "source": "aws.cases",
  "account": "123456789012",
  "time": "2026-08-27T03:00:00Z",
  "region": "us-east-1",
  "resources": [
    "arn:aws:cases:us-east-1:123456789012:domain/domain-id",
    "arn:aws:cases:us-east-1:123456789012:domain/domain-id/case/case-id"
  ],
  "detail": {
    "version": "0",
    "eventType": "CASE.UPDATED",
    "approximateChangeTime": "2026-08-27T02:59:59.893Z",
    "changedFieldIds": ["status", "last_updated_datetime"],
    "performedBy": {
      "user": {"userArn": "arn:aws:connect:us-east-1:123456789012:instance/i/user/u"},
      "iamPrincipalArn": "arn:aws:iam::123456789012:role/case-writer"
    },
    "case": {
      "caseId": "case-id",
      "templateId": "template-id",
      "createdDateTime": "2026-08-26T20:00:00Z",
      "fields": {
        "status": {"value": {"stringValue": "closed"}},
        "priority-custom-field-uuid": {"value": {"stringValue": "high"}}
      }
    }
  }
}
```

The `fields` map is the post-change view of configured, non-null fields, not a
complete case snapshot. The event size is kept under the EventBridge 256 KB limit
under the included-data constraints. Related-item events use `relatedItem` and
`changedAttributes` instead of `case` and `changedFieldIds`.

## Duplicate-safe, order-aware consumer

Persist deduplication and per-case state in a transactional store. Do not rely on
in-memory sets across Lambda invocations.

```ts
type CaseChange = {
  id: string;
  detail: {
    eventType: string;
    approximateChangeTime: string;
    changedFieldIds?: string[];
    case?: { caseId: string; fields?: Record<string, unknown> };
    relatedItem?: { caseId: string; relatedItemId: string };
  };
};

export async function handler(event: CaseChange) {
  const caseId = event.detail.case?.caseId ?? event.detail.relatedItem?.caseId;
  if (!caseId) throw new Error("Case event has no caseId");

  // beginCaseEvent must atomically:
  // 1. reject an already-recorded event.id;
  // 2. compare approximateChangeTime with the per-case high-water mark;
  // 3. reserve the event before a side effect is attempted.
  const lease = await beginCaseEvent({
    eventId: event.id,
    caseId,
    at: event.detail.approximateChangeTime,
  });
  if (lease.kind === "duplicate") return;

  if (lease.kind === "ambiguous-or-stale") {
    // Reconcile from GetCase instead of applying a stale partial event blindly.
    await reconcileCase(caseId);
    await lease.complete();
    return;
  }

  // Use a deterministic downstream idempotency key. If the destination cannot
  // dedupe, store an outbox record in the same transaction as completion.
  await projectCaseChange(event, { idempotencyKey: event.id });
  await lease.complete();
}
```

`approximateChangeTime` can be used for ordering but is not a service revision.
Events are partial, and downstream delivery can retry. If two changes are equal,
out of order, or semantically dependent, fetch current state with `GetCase` and
replace the projection rather than guessing.

## Rules integration

Case-created, case-updated, and SLA-breached triggers depend on:

1. case event streams enabled with every field used by a rule;
2. related-item content included for SLA breach;
3. an AppIntegrations event integration filtered to `Source: aws.cases` on the
   default bus; and
4. a Connect integration association with `integration-type EVENT` and
   `source-type CASES`.

Creating the association proves configuration only. Create/update a disposable
test case and verify the intended Rules action. For the condition document itself,
use `$amazon-connect-rules-language`.

## Two authorization planes

### API and console IAM

API workers need the smallest Cases actions and resources possible. Console
onboarding also needs Connect discovery/integration actions and Customer Profiles
search. The local AWS guide explains that `profile:SearchProfiles` is required
because `CreateCase` validates and associates a customer profile. Some console
operations require `cases:GetDomain` on `*` and service-linked-role changes; keep
that power in an onboarding role, not a runtime worker.

### Agent security and tag access

Agent security profiles separately grant Cases create/view/edit permissions.
Tag-based access matches case tags inherited from the template. Because explicit
CreateCase tags override conflicting template tags, do not allow an untrusted
caller to choose arbitrary authorization tags. Validate allowed key/value pairs
server-side and test both permitted and denied principals.

## Observability and verification

Monitor:

- EventBridge matched, failed-invocation, and target delivery metrics;
- SQS age and visible/DLQ message counts;
- Lambda errors, throttles, duration, iterator/queue age, and partial-batch failures;
- per-event-type ingest counts and duplicate/stale/reconciliation counts;
- Rules action failure events and case SLA breach actions;
- Cases historical metrics via `GetMetricDataV2`.

Useful metric IDs in the snapshot include `AVG_CASE_RESOLUTION_TIME`,
`AVG_CASE_RELATED_CONTACTS`, `CASES_CREATED`, `REOPENED_CASE_ACTIONS`,
`RESOLVED_CASE_ACTIONS`, `PERCENT_CASES_FIRST_CONTACT_RESOLVED`, and
`CURRENT_CASES`. Reopen and resolution metrics count actions. `CURRENT_CASES` is
point-in-time and should use a window no longer than five minutes.

Runtime acceptance test:

1. create a profile and case using the intended caller and template;
2. confirm template tags and fields with `GetCase`;
3. update a tracked field, add a contact/comment or SLA related item;
4. observe each expected event at the real target, including duplicate-safe
   processing and the DLQ path;
5. exercise a denied tag/security profile;
6. trigger a Rules action and confirm the external side effect;
7. document Region, IDs, event IDs, timestamps, and anything not tested.

## Authoritative local pages

- [Custom IAM requirements](../../../references/aws-docs/administrator-guide/pages/0630-required-permissions-for-custom-iam-policies.md)
- [Automating case changes](../../../references/aws-docs/administrator-guide/pages/0643-automatically-monitor-and-update-cases.md)
- [Cases metrics](../../../references/aws-docs/administrator-guide/pages/0644-connect-customer-cases-metrics.md)
- [Tag-based access](../../../references/aws-docs/administrator-guide/pages/0645-tag-based-access-controls.md)
- [Event streams](../../../references/aws-docs/administrator-guide/pages/0646-case-event-streams.md)
- [Event-stream setup](../../../references/aws-docs/administrator-guide/pages/0647-set-up-case-event-streams.md)
- [Rules integration](../../../references/aws-docs/administrator-guide/pages/0648-allow-cases-to-send-updates-to-conversational-analytics-rules.md)
- [Event payload and schema](../../../references/aws-docs/administrator-guide/pages/0649-case-event-payload-and-schema.md)
