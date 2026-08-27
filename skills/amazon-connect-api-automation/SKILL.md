---
name: amazon-connect-api-automation
description: Design, implement, review, or troubleshoot server-side Amazon Connect Customer control-plane automation with AWS SDKs, the CLI, or service APIs. Use for resource inventory, reconciliation, CRUD, migration, pagination, throttling, eventual consistency, attachments, and outbound dial batches; do not use for Streams/CCP browser integrations or for authoring flow, rule-function, or testing-language JSON.
---

# Amazon Connect API automation

Build automation that is bounded, retry-safe, observable, and explicit about the
Amazon Connect instance, account, Region, and identity it will affect.

## Route the request

- Read [references/automation-patterns.md](references/automation-patterns.md)
  for list/search/reconcile loops, bounded retries, consistency polling,
  attachments, outbound campaign batches, and concrete SDK examples.
- Read [references/resource-action-routing.md](references/resource-action-routing.md)
  when selecting operations for a resource or determining whether CloudFormation
  coverage exists. It routes to the exact local AWS source page for every resource
  family in this guide.
- For exact request/response members, error classes, or operation-specific quotas,
  inspect the installed SDK/service model or the operation's API Reference. The
  Developer Guide catalog does not define every wire shape; never infer fields
  from an operation name.
- The complete authoritative snapshot is
  [../../references/aws-docs/developer-guide/README.md](../../references/aws-docs/developer-guide/README.md).
  Search its `pages/` directory before relying on recollection.

Use `$amazon-connect-flow-language` for contact-flow JSON,
`$amazon-connect-rules-language` for `RuleFunction`, and
`$amazon-connect-testing-language` for flow simulation tests. This skill may
orchestrate their deployment APIs but does not replace their schemas.

## Establish the execution contract

Before code or mutations, resolve:

1. AWS account, partition, Region, instance ID/ARN, credentials source, and role.
2. Desired mode: inventory, plan/diff, apply, migrate, or delete.
3. Authoritative identity for matching resources. Prefer IDs, ARNs, tags, or a
   controlled external key; names are not globally unique and IDs change across
   instances.
4. Required convergence semantics: create-only, update-in-place, exact mirror,
   or additive association. Do not interpret “sync” as permission to delete.
5. Expected scale and permitted concurrency. API throttle buckets are per API at
   the AWS account level, per Region—not per Connect instance.

If the request is read-only, do not broaden it into writes. For an apply, expose
the planned changes first when deletion, replacement, disassociation, phone-number
release, or production flow publication is possible.

## Choose the right retrieval shape

- Use a `Search*` operation when it can return the details and filters needed.
  AWS recommends this over `List*` IDs followed by many `Describe*` calls.
- Otherwise exhaust `NextToken`; keep all non-token request fields unchanged
  between pages. Tokens expire after 24 hours and an expired token produces HTTP
  400 `InvalidToken`.
- Developer Guide `List*` APIs support up to 1,000 results per call unless the
  operation documents another limit. Search APIs discussed by AWS return up to
  100 records. Treat the SDK model as authoritative for each operation.
- Never assume one page, stable ordering, read-after-write visibility, or that a
  name lookup has exactly one result.

## Execute safely

- Use the latest supported AWS SDK for the user's language. Reuse clients and
  connections; set Region explicitly.
- Let the SDK perform exponential backoff with jitter, and cap both attempts and
  total elapsed time. HTTP 429 is retryable throttling; most validation,
  authorization, and quota 4xx responses require a configuration change instead.
- Bound parallelism independently from retry count. A large worker pool can keep
  a throttled account permanently saturated even with backoff.
- After create/update/associate operations, poll the narrowest `Describe*`,
  `Get*`, or `Search*` read until the intended state is visible or a deadline
  expires. Amazon Connect APIs are eventually consistent.
- Do not blindly retry a create after an ambiguous transport failure. Reconcile
  by a stable identity first, then create only when absence is established.
- Preserve the original exception, request ID, operation name, target identity,
  attempt count, and elapsed time. Do not log tokens, presigned URLs, message
  contents, or customer data.
- Use exact service exceptions from the SDK. Do not catch every exception and
  relabel it “throttling.”

## Non-obvious service workflows

- Chat attachment upload is three-phase: `StartAttachmentUpload`, HTTP `PUT` to
  the returned presigned S3 URL with every returned header, then
  `CompleteAttachmentUpload` with the attachment ID.
- Connect attached-file upload follows the same shape with
  `StartAttachedFileUpload` and `CompleteAttachedFileUpload`. Attaching to a Case
  also requires `cases:CreateRelatedItem` on the target Case.
- Before `PutDialRequestBatch`, call `StartCampaign`. Give every `DialRequest` a
  future `expirationTime`, preferably minutes ahead. `RequestThrottled` indicates
  insufficient agent/telecom or record-acceptance capacity; stop feeding records,
  wait, and retry later rather than spinning.
- An API accepting a change is not deployment proof. Re-read the resource and,
  when behavior matters, perform the smallest safe runtime verification.

## Deliverables

For implementation requests, return runnable code plus:

- configuration inputs and credential assumptions;
- least-privilege operations required;
- pagination, retry, timeout, and concurrency behavior;
- plan/apply/delete boundaries and an idempotency or reconciliation key;
- structured success/failure output suitable for resuming a partial run;
- validation evidence that distinguishes local syntax/type checks from a live
  AWS mutation.

Do not claim that resources were created, updated, published, or deleted unless
the corresponding AWS call and post-write verification actually succeeded.
