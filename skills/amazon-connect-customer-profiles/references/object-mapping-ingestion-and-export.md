# Object mapping, ingestion, export, and derived data

An object mapping is executable identity logic. Review it like code: a wrong key
can create, attach, or merge customer data at scale. Use the generated
[source map](source-map.md) for all supporting AWS pages.

## Mapping grammar and invariants

`Fields` describes how to read a source value and optionally populate the standard
profile. `Keys` defines object uniqueness, profile assignment, and search indexes.

```json
{
  "AllowProfileCreation": true,
  "Description": "Billing customer events v1",
  "ExpirationDays": 730,
  "SourcePriority": 20,
  "MaxProfileObjectCount": 50,
  "Fields": {
    "EventId": {
      "Source": "_source.eventId",
      "ContentType": "STRING"
    },
    "CustomerId": {
      "Source": "_source.customerId",
      "Target": "_profile.Attributes.CustomerId",
      "ContentType": "STRING"
    },
    "Email": {
      "Source": "_source.email",
      "Target": "_profile.EmailAddress",
      "ContentType": "EMAIL_ADDRESS"
    },
    "Amount": {
      "Source": "_source.amount",
      "ContentType": "NUMBER"
    }
  },
  "Keys": {
    "BillingEventId": [
      {"FieldNames":["EventId"],"StandardIdentifiers":["UNIQUE"]}
    ],
    "CustomerId": [
      {"FieldNames":["CustomerId"],"StandardIdentifiers":["PROFILE"]}
    ],
    "_email": [
      {"FieldNames":["Email"],"StandardIdentifiers":["PROFILE","SECONDARY"]}
    ]
  }
}
```

Rules:

- Source accessors begin with `_source`; `_source` is the only supported source
  object. Targets, when present, address `_profile`.
- Content types are `STRING`, `NUMBER`, `PHONE_NUMBER`, `EMAIL_ADDRESS`, or `NAME`;
  omitted means string. Phone/email/name types affect search normalization.
- At least one key must assign the object to a profile. Exactly one index per
  object type carries `UNIQUE`; every field composing it is required on ingest.
- Key names are domain-global. Reuse a key name across mappings only when the same
  value means the same identity across both sources.
- `PROFILE` attempts profile assignment and rejects an ambiguous match.
- `LOOKUP_ONLY` participates in assignment but is not indexed afterward. It cannot
  also be `UNIQUE`; its PROFILE combinations have additional constraints.
- `NEW_ONLY` is persisted only when the object creates a new profile; it cannot
  also be `UNIQUE`.
- `SECONDARY` is evaluated only if primary PROFILE keys find no match.
- If `AllowProfileCreation=false` and no profile matches, the object is rejected
  and written to the configured domain DLQ.
- Retention changes affect newly ingested objects, not already-ingested objects.
- Automated ingestion does not overwrite a standard field manually populated by
  an API or agent.

## Idempotent object ingestion

Create the object type first, then put JSON objects. In the CLI, `Object` is a JSON
string, not a nested request object:

```bash
aws customer-profiles put-profile-object-type \
  --domain-name "$DOMAIN" \
  --object-type-name BillingEvent \
  --cli-input-json file://billing-event-object-type.json

aws customer-profiles put-profile-object \
  --domain-name "$DOMAIN" \
  --object-type-name BillingEvent \
  --object '{"eventId":"evt-018","customerId":"cust-42","email":"ada@example.com","amount":19.95}'
```

The tuple `(domain, object type, UNIQUE key value)` is the object idempotency key.
Re-ingesting the same unique value updates that object; a new value creates another
object. Persist the source event ID, validate required keys before calling AWS, and
send poison data to a bounded quarantine rather than retrying forever.

Representative test matrix:

| Case | Expected outcome |
| --- | --- |
| Same unique key, changed non-key field | Update the existing profile object. |
| Missing unique field | Reject/DLQ. |
| No PROFILE match, creation allowed | New (possibly inferred) profile. |
| No PROFILE match, creation denied | Reject/DLQ. |
| PROFILE key matches multiple profiles | Reject as ambiguous. |
| Primary misses, secondary matches one | Assign to secondary match. |
| Manual standard field already set | Preserve manual value over ingestion. |
| Same key name reused with unrelated semantics | Design defect; can cross-link data. |

## Managed ingestion paths

- S3/AppFlow: configure an object mapping and integration; failures transporting
  data are surfaced by AppFlow, while Customer Profiles processing failures go to
  the domain DLQ. CSV headers containing dot notation are unsupported in the local
  guide.
- Kinesis ingestion: use an EventBridge Pipe from the source stream to an event bus
  with target transformer `{"data": <$.data>}`, then configure the Customer
  Profiles integration against the pipe and mapping.
- Direct API: use `PutProfileObject` for individual source records. Apply caller
  throttling, retry with jitter, and reuse the same unique key.

Common DLQ causes are missing UNIQUE/PROFILE keys, too many objects assigned to one
profile per second, invalid/unauthorized KMS keys, oversized objects, and all
assignment keys binding to multiple profiles. A correct SQS policy grants only
`profile.amazonaws.com` `SQS:SendMessage` to the exact queue and adds confused-
deputy conditions where supported.

## Real-time export consumer

Real-time export emits unified profile/object changes to Kinesis:

```json
{
  "SchemaVersion": 0,
  "EventId": "6049bf39-0000-0000-0000-b75656dd51a8",
  "EventTimestamp": "2026-08-27T03:00:00Z",
  "EventType": "UPDATED",
  "DomainName": "CustomerProfiles-Acme",
  "ObjectTypeName": "BillingEvent",
  "AssociatedProfileId": "profile-id",
  "ProfileObjectUniqueKey": "service-generated-object-key",
  "Object": {"eventId":"evt-018","amount":19.95},
  "IsMessageRealTime": true
}
```

`EventType` is `CREATED`, `UPDATED`, or `HEALTH_CHECK`. Associated profile ID is
present for non-`_profile` objects. `IsMessageRealTime=false` means re-driven data.
Persist `EventId` dedupe, checkpoint only after durable projection, accept replay,
and reconcile by profile/object API after gaps or ambiguous order. HEALTH_CHECK is
an operational signal and must not mutate customer state.

Monitor Kinesis active state, shard throttling, KMS throttling/access, service-
linked-role propagation, consumer lag, duplicate/re-driven rate, schema rejection,
and missing health checks. Re-enabling after a configuration error is part of the
documented recovery flow; prove resumed data with a controlled update.

## Object limits and eviction

The default total object budget is 1,000 objects per profile in the snapshot. A
per-object-type `MaxProfileObjectCount` controls eviction priority, not an extra
storage allocation:

1. when the total is full, evict the oldest object from the type furthest over its
   configured limit;
2. if no type is over, self-evict the oldest object of the incoming type;
3. a type without a limit is never “over” and can crowd the budget until its own
   future ingest self-evicts it.

Eviction from the operational profile does not delete underlying data retained by
enabled data store. Set explicit limits for high-volume clickstream types, alert on
evictions, and validate agent/calculated-attribute behavior after eviction.

## Calculated attributes

A definition references one object type and at most two fields. Supported
statistics include count, sum, average, min/max, first/last occurrence, and maximum
occurrence. Expressions support `+ - * /` with references such as
`{Order.total} - {Order.discount}`. Time ranges are in days (initial scope up to
366 in the snapshot), and object-count windows are 1–100.

```json
{
  "CalculatedAttributeName": "spend_30d",
  "DisplayName": "Spend in 30 days",
  "UseHistoricalData": true,
  "AttributeDetails": {
    "Attributes": [{"Name":"total"}],
    "Expression": "{Order.total}"
  },
  "Statistic": "SUM",
  "Conditions": {
    "Range": {
      "Value": 30,
      "Unit": "DAYS",
      "TimestampSource": "{Order.createdAt}",
      "TimestampFormat": "ISO_8601"
    }
  }
}
```

After create, expression cannot be modified; timestamp source/format also have
update restrictions. Expanding a range does not automatically include earlier
history beyond the old range. `Readiness`/`Status` report historical backfill. At
the profile level:

```json
{
  "CalculatedAttributeName": "spend_30d",
  "DisplayName": "Spend in 30 days",
  "IsDataPartial": true,
  "Value": "24144"
}
```

`IsDataPartial=true` means the time or object-count window is not complete. Preserve
that flag into business decisions; do not convert partial absence to zero. Compare
calculated output with a small independently computed fixture before production.

## Deletion boundaries

- Deleting an integration/mapping stops that path and removes that mapping's
  associated objects; profiles can remain because other mappings/manual data exist.
- `DeleteProfileObjectType` targets one integration/object type's data.
- `DeleteProfile` removes a profile and its data, including relevant data-store data
  according to the service contract.
- `DeleteDomain` removes integrations, profiles, and all domain data and is the
  broad destructive operation. Inventory dependencies and require explicit approval.
- Bulk exports cannot be cancelled or deleted after start in the local snapshot.

## Authoritative local pages

- [Mapping overview](../../../references/aws-docs/administrator-guide/pages/0808-object-type-mapping.md)
- [Mapping requirements](../../../references/aws-docs/administrator-guide/pages/0812-object-type-mapping-requirements-in-customer-profiles.md)
- [Field and key grammar](../../../references/aws-docs/administrator-guide/pages/0813-object-type-mapping-definition-details-in-connect-customer-customer-profiles.md)
- [Standard key identifiers](../../../references/aws-docs/administrator-guide/pages/0814-standard-identifiers-for-setting-attributes-on-the-key-in-customer-profiles.md)
- [Key persistence behavior](../../../references/aws-docs/administrator-guide/pages/0816-how-customer-profiles-adds-keys-to-the-index-for-lookups.md)
- [Additional object properties](../../../references/aws-docs/administrator-guide/pages/0867-additional-properties-of-object-types-in-customer-profiles.md)
- [Data limits and eviction](../../../references/aws-docs/administrator-guide/pages/0874-customer-profiles-data-limits.md)
- [S3/object ingestion](../../../references/aws-docs/administrator-guide/pages/0875-create-and-ingest-customer-data-using-amazon-s3.md)
- [Kinesis ingestion](../../../references/aws-docs/administrator-guide/pages/0876-create-a-kinesis-integration-with-amazon-connect-customer-profiles.md)
- [Real-time export](../../../references/aws-docs/administrator-guide/pages/0877-set-up-real-time-export.md)
- [Export troubleshooting](../../../references/aws-docs/administrator-guide/pages/0878-troubleshoot-real-time-event-exporting-to-your-kinesis-data-stream.md)
- [Calculated attribute APIs](../../../references/aws-docs/administrator-guide/pages/0888-calculated-attributes-apis.md)
- [Calculated value validation](../../../references/aws-docs/administrator-guide/pages/0890-validate-calculated-attribute-values.md)
