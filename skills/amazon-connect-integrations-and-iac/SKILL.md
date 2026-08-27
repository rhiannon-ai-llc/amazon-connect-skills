---
name: amazon-connect-integrations-and-iac
description: Design, implement, modernize, or review Amazon Connect integrations and infrastructure as code that compose Connect with Lambda, SNS, SQS, DynamoDB, API Gateway, S3, KMS, Identity Center, Lex, Q, Polly, Bedrock, or third-party channels. Use for deployable integration architecture, CDK/CloudFormation/custom-resource lifecycle, IAM, and convergence; not for isolated browser runtime code or one-off API scripts.
---

# Amazon Connect integrations and IaC

Produce a convergent, least-privilege deployment whose runtime integration and
cleanup are as explicit as its resource graph.

## Read the relevant evidence

- Read [the production public-web chat blueprint](../amazon-connect-chatjs/references/production-public-web-chat-blueprint.md)
  for a cohesive CDK v2, backend-admission, ChatJS, custom-CCP, recovery,
  observability, and release example.
- Read [the message streaming and IaC field guide](../../references/repositories/message-streaming-iac-field-guide.md)
  for the SNS/Lambda/DynamoDB bridge, modern SDK v3 pattern, CDK migration,
  Identity Center OIDC custom resource, and production checklist.
- Read [the repository census](../../references/repositories/README.md) to avoid
  claiming repo-backed coverage for absent administration, Cases, campaigns,
  analytics, or event/data streams.
- Read [execution planes and authentication](../../references/repositories/execution-planes-and-authentication.md)
  when the architecture crosses IAM, CCP, Participant, and media planes.
- Read [version drift, gaps, and testing](../../references/repositories/version-drift-gaps-and-testing.md)
  before adopting source runtimes or dependencies.
- Use the generated [AWS source map](references/source-map.md) for current
  integration, CloudFormation, encryption, and event prerequisites.

Use `$amazon-connect-api-automation` for a focused SDK reconciliation script,
`$amazon-connect-flow-language` for flow JSON, and
`$amazon-connect-message-streaming` for the full external chat bridge.

## Establish the deployment contract

Resolve:

1. Accounts, partition, Regions, Connect instance IDs/ARNs, environments,
   credentials/deployment roles, and promotion path.
2. Required runtime behavior, event source/destination, delivery semantics,
   data classification/retention, scale, quotas, latency, availability, and cost.
3. Resource ownership: create, adopt/reference, update, replace, retain, or delete.
   “Manage” or “sync” is not automatic permission to delete existing resources.
4. Infrastructure engine and coverage. Identify native CloudFormation/CDK
   resources, SDK-backed custom resources, imperative post-deploy associations,
   and console/organizational prerequisites.
5. Plan/apply/rollback/cleanup authority and smallest live validation.

For production changes that publish flows, rotate identity configuration,
release numbers, replace state, disassociate integrations, or delete resources,
show the change plan before apply.

## Draw the planes and data flow

For every edge record:

```text
source -> transport -> processor -> destination
schema/version and correlation/idempotency key
identity/credential and least-privilege actions
encryption and customer-content fields
retry/ordering/deduplication/DLQ
timeout/concurrency/quota/cost
metrics/logs/alarms and cleanup
```

Distinguish Connect service-published SNS/EventBridge records from Participant
messages and from management APIs. Do not use the chat-message SNS example as a
CTR/Kinesis or EventBridge implementation.

## Prefer declarative resources, design custom convergence

Use native resources when they express the complete lifecycle. For each missing
resource or association, a custom resource must define:

- stable physical ID and external reconciliation key;
- create/read/update/delete and replacement semantics;
- idempotency after timeout/retry and ambiguous writes;
- eventual-consistency polling with maximum pages/attempts/elapsed time;
- exact service exceptions and bounded backoff/concurrency;
- retention/import/adoption behavior for pre-existing resources;
- least-privilege execution role and redacted logs;
- post-write readback and useful failure reason/request ID.

Do not hide a chain of imperative mutations inside an unbounded custom resource.
Split independently recoverable ownership where appropriate.

## Modern source patterns

The repository set supplies two narrow IaC patterns:

### External digital channel bridge

The 2023 stack provisions DynamoDB, SNS topic policy/filtering, inbound/outbound/
health Lambdas, API Gateway webhooks, Secrets Manager, Comprehend, and Pinpoint.
Rebuild it on CDK v2, current Node LTS, and AWS SDK v3; correct TTL, encryption,
idempotency, webhook validation, DLQ/alarms, cleanup, wildcard CORS, content logs,
and unsupported attachment/rich content before deployment.

### Identity Center OIDC registration

The AI Lab CDK v2 stack validates mutually exclusive existing/new client inputs
and uses a Node 20 custom resource for `RegisterClient`. A production variant
must address exact deployed redirects, secret/output exposure, least-privilege
actions, update/replacement, and delete/deregistration semantics.

Neither is a complete Connect-instance stack.

## Resource identity and ordering

- Use IDs/ARNs/tags/external keys rather than names for reconciliation.
- Pass outputs explicitly; do not rediscover by ambiguous name during deploy.
- Separate creation from associations when their permissions/failure modes differ.
- Poll narrow `Describe/Get/Search` state after eventual-consistency mutations.
- Version/publish immutable artifacts deliberately: Lex versions/aliases, contact
  flows/modules, AI agents/prompts, Lambda code, schemas.
- Store imported resource IDs per environment and refuse silent cross-account or
  cross-Region adoption.

## IAM, secrets, and network

Generate separate deployer, custom-resource, and runtime roles. Scope actions and
resources where the service supports it; document unavoidable wildcards and
conditions. Include service-linked/resource policies, KMS key policy, SCP/
boundary/session-policy effects, and cross-account trust in the design.

Put third-party/OIDC secrets in a managed secret store unless the protocol makes
them public-client material. Never place usable tokens in CloudFormation outputs,
Lambda environment plaintext, asset metadata, logs, or state exports. Rotate and
test secret failure.

Define VPC placement only when needed. A VPC Lambda needs egress/endpoints to all
AWS and third-party services it calls; private placement alone is not a security
control.

## Reliability and observability

Specify bounded retries, DLQ/on-failure destination, replay tool, idempotency,
reserved/max concurrency, timeout, circuit/rate behavior, and stale-resource
reconciler. Alarm on error/throttle/age/DLQ, custom-resource failure/duration,
missing event flow, token/session expiry, and business delivery failure.

Log deployment/resource/correlation IDs, operation, request ID, attempt, elapsed
time, and outcome. Omit customer content, secrets, Participant/Chime/ICE tokens,
presigned URLs, message bodies, prompts, transcripts, and evaluations.

## Validation ladder

1. Format/lint/type/unit and template/schema validation.
2. CDK synth and assertions for resource, policy, encryption, retention, alarm,
   and dependency invariants.
3. Change set/diff with replacements/deletions highlighted.
4. Deploy to an isolated account/instance and wait for stack plus custom-resource
   convergence.
5. Read back resources/associations with AWS APIs.
6. Run the smallest end-to-end event/contact/message/identity behavior.
7. Inject duplicate, throttle, timeout, partial failure, secret denial, DLQ, and
   rollback/cleanup cases.

Do not call synth, template creation, or stack `CREATE_COMPLETE` a functional
Connect deployment without readback and runtime proof.

## Deliverables

Return an architecture/resource graph, plane/identity map, ownership and
replacement matrix, CDK/CloudFormation/custom-resource implementation, inputs/
outputs without secrets, IAM/KMS/network design, schemas and idempotency keys,
retry/DLQ/cleanup, alarms/runbook, cost/quotas, migration/rollback, and validation
evidence. State which resources remain external, manual, or documentation-derived.
