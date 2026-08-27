# Amazon Connect architecture field guide

## Workload decomposition

| Layer | AWS-managed core | Customer-owned design and failure surface |
|---|---|---|
| Telephony | Connect media/control fleet and regional service | numbers, carriers/forwarding, country rules, caller ID, outbound policy, flow association |
| Interface/API | admin site, CCP/Workspace, public APIs | identity federation, embedded apps, API clients, browser origin allowlisting |
| Flows/IVR | flow runtime, native blocks | modularity, attributes, prompts, Lambda/Lex/Kinesis dependencies, error paths |
| Agent workstation | browser delivery endpoint | LAN/WAN, ISP, proxy/firewall, VDI, OS/browser, microphone/headset, endpoint security, power/noise |
| Metrics/reporting | native metrics, CTR production, service events | S3/Kinesis delivery, retention, warehouse/lake, dashboards, alarms, reconciliation |

Treat every cross-layer edge as a contract with an owner, timeout, retry policy, security boundary, and observable success signal.

## Topology decision record

Record these fields for each proposed instance:

```yaml
instance:
  purpose: production-customer-service
  account: "111122223333"
  region: us-east-1
  identity: saml
  environments: [prod]
  business_units: [retail, loyalty]
  channels: [VOICE, CHAT, TASK, EMAIL]
  data_residency: us
  primary_language: en-US
  global_resiliency: required
  rto_minutes: 15
  rpo_minutes: 0
  configuration_owner: contact-center-platform
  data_owner: customer-analytics
```

Use separate instances only when isolation requirements outweigh duplication. Common reasons include hard data-residency boundaries, independent identity/control planes, legal isolation, or genuinely independent operations. Costs include duplicated flows, queues, users, security profiles, integrations, phone-number operations, testing, quota management, reporting joins, and failover procedures.

## Resource graph

A typical creation/deployment order is:

```text
AWS account / Region / KMS / S3 / streams / logs
  -> Connect instance and identity mode
  -> instance storage and streaming associations
  -> security profiles, hierarchy, hours, queues, routing profiles
  -> users and agent status resources
  -> prompts, Lambda/Lex associations, quick connects
  -> flow modules and flows
  -> phone numbers and flow associations
  -> workspace integrations / customer widgets / profiles / cases / AI
  -> metrics, events, lake, alarms, retention, backup/export
```

Do not assume every resource is supported uniformly by CloudFormation. For gaps, use an idempotent custom resource or deployment step that stores physical IDs, respects eventual consistency, and can distinguish create/update/delete safely.

## Flow architecture

Avoid one flow per dialed number. A scalable shape is:

```text
entry flow
  -> normalize system/customer attributes
  -> lookup tenant/number configuration (Lambda + DynamoDB or data table)
  -> invoke reusable authentication / consent / language modules
  -> route by attributes to shared queue-treatment modules
  -> success, customer-safe fallback, and operator-visible failure branches
```

Configuration data may include queue ARN, prompt ARN, hours ARN, callback policy, language, and business-unit tags. Validate returned identifiers before using them; a malformed dynamic ARN should fail to a controlled branch, not strand the contact.

## Integration contract template

For every Lambda, Lex bot, CRM, profile store, campaign, or event consumer, capture:

```yaml
integration:
  caller: connect-flow
  callee: customer-lookup-lambda
  authentication: connect-service-principal-resource-policy
  input_contract: versioned-json-schema
  timeout_ms: 3000
  retry_owner: flow
  idempotency_key: initialContactId + operation
  pii_fields: [phoneNumber, customerId]
  encryption: tls-and-kms
  failure_branch: generic-service-unavailable-prompt
  correlation: [contactId, initialContactId, requestId]
  alarms: [errors, throttles, p95-latency]
```

Never log credentials or unrestricted contact attributes. Redact or hash customer identifiers according to the workload's data classification.

## Reliability and failover

- Define behavior for Lambda timeout, Lex failure, Kinesis delivery delay, missing prompts, closed queues, no agents, browser auth expiry, media degradation, and Region impairment.
- Reconcile API writes after eventual consistency instead of issuing unbounded duplicate creates.
- Keep sufficient quota headroom for recovery bursts and failover-region concurrency.
- Test the complete customer-to-agent path, not only resource creation.
- Regional resiliency requires paired configuration, traffic distribution, agent sign-in strategy, number association, monitoring, and a practiced runbook. It is not a DNS-only failover.
- Active contacts have channel-specific continuity behavior; document what shifts immediately and what drains.

## Production gate

Before launch, require evidence for:

- identity login and break-glass administration;
- representative inbound/outbound voice, chat, task, email/SMS paths;
- agent status, accept/transfer/hold/ACW/clear lifecycle;
- flow error branches and dependency-failure injection;
- recording/transcript/CTR delivery and retention;
- dashboards, CloudWatch/CloudTrail/EventBridge/Kinesis signals and alarms;
- least-privilege IAM plus Connect security-profile permissions;
- quota forecast, concurrency/load policy, and cost model;
- backup/export, rollback, regional switch, and incident runbooks.

## Live checks

The bundled snapshot provides architecture semantics, but check AWS live for supported Regions and languages, phone-number availability/porting, feature quotas, pricing, current browser/VDI support, and any newly deprecated service.
