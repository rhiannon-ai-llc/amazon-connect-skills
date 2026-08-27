---
name: amazon-connect-customer-profiles
description: Design, integrate, automate, secure, observe, or troubleshoot Amazon Connect Customer Profiles domains, profiles, identity resolution, object type mappings, profile keys, ingestion/export, calculated attributes, segments, Profile Explorer, and CustomerProfilesJS agent widgets. Use for the Customer Profiles service and unified customer identity; do not use for Connect user/security profiles, Cognito identities, Cases lifecycle, or a generic CRM integration with no Customer Profiles domain.
---

# Amazon Connect Customer Profiles

Treat profile identity, source-object identity, and agent authentication as three
different concerns. A profile is not a Connect user, a mapping key is not an IAM
credential, and the browser agent client is not a server-side AWS SDK client.

## Route the task

- Read [domain, profile API, and identity](references/domain-profile-api-and-identity.md)
  for domain/KMS setup, direct CRUD/search/key workflows, inferred profiles,
  identity-resolution safety, permissions, and idempotency.
- Read [object mapping, ingestion, export, and calculated attributes](references/object-mapping-ingestion-and-export.md)
  for field/key grammar, object upserts, S3/Kinesis/AppFlow ingestion, real-time
  export events, DLQs, data limits, deletion, and derived values.
- Read [agent application client](references/agent-application-client.md) for
  CustomerProfilesJS initialization, its six supported calls, hidden-widget
  transport, origin/auth boundaries, error handling, and testing.
- Use the generated [source map](references/source-map.md) to navigate all local
  Administrator Guide pages assigned to this skill. The AWS-native snapshot was
  captured 2026-08-27 UTC.

Use `$amazon-connect-cases` when the primary entity is a case. Use
`$amazon-connect-flow-language` for the Customer Profiles flow block. Use
`$amazon-connect-api-automation` for broad Connect deployment inventory. Do not
activate this skill merely because the phrase “security profile” refers to a
Connect agent permission set.

## Operating workflow

1. Resolve the account, Region, Connect instance, Customer Profiles domain, KMS
   key, data-store state, and every producer/consumer. One Connect instance can be
   associated with only one domain; domain integrations and data do not move when
   the association changes.
2. Define canonical identity before ingesting data: business identifiers, profile
   search keys, per-object unique keys, normalization, collision policy, source
   priority, profile-creation policy, and retention. Treat key names as a
   domain-global semantic namespace.
3. Choose the write path: direct profile CRUD for curated/manual data;
   `PutProfileObject` plus an object mapping for source events and idempotent
   object upserts; AppFlow/S3/Kinesis for managed ingestion; CustomerProfilesJS
   only for an authenticated agent browser.
4. Stage mappings with representative and adversarial data. Validate exactly one
   `UNIQUE` index, a usable `PROFILE` assignment path, ambiguous/missing keys,
   phone/email normalization, source priority, profile count growth, and DLQ.
5. Enable matching before merging. Inspect match groups with the API and business
   owners. Automatic profile consolidation cannot be undone.
6. Secure both planes: IAM/KMS for service API callers and Connect security
   profiles/allowlisted origins for agents. Do not expose AWS credentials to the
   browser client.
7. Verify search, association, agent display, export, calculated values, failure
   events/DLQ, and deletion/retention behavior with real data in a non-production
   domain before production ingestion.

## High-risk invariants

- Each Connect instance can be associated with only one Customer Profiles domain.
  Multiple domains do not share integrations or customer data. Switching domains
  does not migrate earlier profiles.
- Data store is required for Spark SQL segmentation and predictive insights. Once
  enabled it cannot be disabled. It retains ingested data independently of the
  agent-facing object budget and introduces object-name normalization conflicts.
- API identities using `profile:*` also need explicit `kms:Decrypt` and
  `kms:GenerateDataKey` access to the domain key. Service and key policies must
  prevent confused-deputy access.
- Object mappings require at least one assignment key and exactly one `UNIQUE`
  key definition per object type. All fields composing the unique key are required
  on ingest.
- A key name is global within a domain. Reusing the same name across object types
  intentionally links equal values; accidental reuse can merge unrelated data.
- `LOOKUP_ONLY` is not persisted; `NEW_ONLY` is persisted only when ingestion
  creates a profile; `SECONDARY` is considered only after primary PROFILE keys.
- Direct `CreateProfile` has no client token in the local CLI model. Enforce
  idempotency with an application command ledger/lock and a stable business key,
  or use object ingestion whose `UNIQUE` key gives update semantics.
- Ingestion does not overwrite profile fields populated manually through the API
  or Agent Workspace. Source priority and manual-data precedence must be included
  in reconciliation expectations.
- Identity consolidation is irreversible. Rule attributes within one level are
  ANDed; selected variants inside an attribute type can be ORed according to the
  attribute-matching model. Rule evaluation may be near real time and converge to
  a more optimal group later.
- Deleting one mapping removes that mapping's objects, not necessarily the profile
  or data from other mappings. Domain deletion is the all-data destructive action.
- Real-time export is a change stream with `CREATED`, `UPDATED`, and
  `HEALTH_CHECK`; dedupe by `EventId` and reconcile. `IsMessageRealTime=false`
  identifies re-driven data.
- Calculated attributes can initially be partial. `IsDataPartial=true` is a data
  quality state, not zero. Expression, timestamp source, and timestamp format have
  immutable/update constraints.

## Security, idempotency, and observability

- Keep raw source objects, profile PII, export events, DLQ bodies, and identity
  match evidence out of logs. Encrypt S3/SQS/Kinesis, scope KMS grants, and define
  retention/deletion for both operational store and optional data store.
- Reject untrusted mapping definitions and key names. Validate URLs and external
  references before showing them to agents. Authorize profile lookup and mutation
  separately; enumeration-capable search deserves tighter controls.
- Monitor ingestion accepted/rejected, DLQ age/count, profile/object growth,
  ambiguous key collisions, Kinesis export lag/throttling/health checks, identity
  match/merge metrics, calculated-attribute readiness/partial rates, and agent
  widget initialization/API failures.
- For every retryable write, name the idempotency key: direct creates use an
  application ledger; object ingestion uses object type + unique value; stream
  consumers use event ID; agent UI commands should carry a UI operation ID to the
  trusted backend or dedupe store.

## Delivery contract

Return the domain/object/key model, exact API/mapping/event examples, source and
manual-data precedence, IAM/KMS/agent permissions, idempotency and collision
policy, DLQ/replay behavior, destructive-impact statement, and live verification.
Clearly label Preview features from the snapshot and confirm current target-account
availability before depending on them.
