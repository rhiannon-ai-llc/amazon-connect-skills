# Security and IAM field guide

## Access matrix

Model access before writing JSON:

| Caller | Credential | Plane | Actions | Resources | Conditions | Evidence |
|---|---|---|---|---|---|---|
| deployment role | STS role | IAM control | create/update resources | instance and child ARNs | account, Region, tags | CloudTrail |
| flow | service invocation | integration | invoke Lambda/Lex | exact function/bot alias | source account/ARN | Lambda logs |
| agent | SAML/session | Connect application | contact and customer operations | profile/hierarchy scope | security profile | audit history |
| custom web app | short session | browser/client | CCP or Workspace APIs | current agent/contact | exact allowed origin | client telemetry |
| customer chat | participant token | participant data | send/receive message | one connection/contact | expiry | sanitized backend log |
| analytics worker | STS role | export/read | CTR/transcript/recording | exact bucket/stream/key | encryption context | CloudTrail/S3 data event |

Keep IAM, Connect security profiles, and application sessions in separate columns. A single broad policy will not repair a missing security-profile permission or an invalid participant token.

## ARN and policy pattern

Use the live service authorization reference to confirm which actions accept resource-level permissions. A representative deployment policy is:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ManageNamedFlows",
      "Effect": "Allow",
      "Action": [
        "connect:CreateContactFlow",
        "connect:DescribeContactFlow",
        "connect:UpdateContactFlowContent",
        "connect:UpdateContactFlowMetadata"
      ],
      "Resource": [
        "arn:aws:connect:us-east-1:111122223333:instance/INSTANCE_ID/contact-flow/*"
      ]
    },
    {
      "Sid": "ReadInstanceForReconciliation",
      "Effect": "Allow",
      "Action": ["connect:DescribeInstance", "connect:ListContactFlows"],
      "Resource": "*"
    },
    {
      "Sid": "PassOnlyIntegrationRoleToConnect",
      "Effect": "Allow",
      "Action": "iam:PassRole",
      "Resource": "arn:aws:iam::111122223333:role/connect-integration",
      "Condition": {"StringEquals": {"iam:PassedToService": "connect.amazonaws.com"}}
    }
  ]
}
```

This is a template, not a claim that every listed action supports every ARN or condition. Validate against the current authorization model and simulate the final caller. List/read APIs commonly require `*`; isolate and justify them instead of silently widening every statement.

## Connect security profiles

For each persona, capture:

- application access and feature permissions;
- view/edit/create/delete/import/export distinctions;
- routing profile and queue visibility;
- agent hierarchy/resource restrictions;
- customer profiles, cases, analytics, quality, WFM, campaign, and AI permissions;
- whether the user can access recordings, transcripts, attachments, or unredacted data;
- whether APIs run as the human, an application role, or the Connect service.

Test a least-privileged positive path and at least one forbidden path. Administrative console success under a superuser is not evidence that the agent persona works.

## Service integration trust

### Lambda

Grant Connect permission to invoke only the intended function and constrain the permission by source account and instance ARN when supported. Inside the function, authorize any supplied identifiers; contact attributes are caller-controlled data, not proof of identity. Bound execution time below the flow timeout and return a small allowlisted payload.

### KMS and S3

Separate who may configure encryption, who may write ciphertext, who may decrypt, and who may schedule deletion. Include service principals, calling roles, key grants, bucket policies, ownership controls, lifecycle, object-lock/retention requirements, cross-Region replicas, and downstream analytics readers. A bucket permission without KMS decrypt permission produces an apparently mysterious access failure.

### EventBridge, Kinesis, and CloudWatch

Authorize the producing service and the consuming role independently. Add dead-letter handling, replay/idempotency, schema validation, log retention, and PII filtering. CloudTrail management events do not automatically capture every data-plane read; enable only the required data events and protect the audit destination.

## Browser and application security

For an embedded CCP or Workspace application:

- allowlist exact HTTPS origins and normalize ports;
- check both `event.origin` and the expected `event.source` window;
- validate message type and payload with a closed schema;
- never use `*` as `postMessage` target origin for credentials or sensitive data;
- set frame and content security policy consistently with Connect allowlists;
- keep backend exchange endpoints authenticated, CSRF-protected where cookies are used, rate limited, and origin-aware;
- expire/revoke tokens and clear them on contact/session termination;
- keep PII out of URL query strings, browser storage, analytics beacons, and error reports.

Participant tokens and connection tokens are scoped, time-limited capabilities. Do not persist them as durable customer identities.

## Federation and administrators

Prefer federated, role-based administration with MFA and short sessions. Keep emergency access separate, monitored, and tested. For SAML/identity integration, document identifier source, attribute mapping, user lifecycle, deprovisioning latency, session duration, regional sign-in behavior, and the break-glass procedure. Do not hand-edit service-linked roles as an ordinary least-privilege tactic.

## Sensitive-data lifecycle

For each artifact, record collection, purpose, storage, encryption, readers, exports, logs, retention, legal hold, deletion API/process, and proof of deletion. Contact attributes can propagate into flows, CTRs, Lambda events, search, or logs; use opaque identifiers when a downstream lookup suffices. Apply Contact Lens redaction where appropriate, but do not assume it rewrites all copies or historical exports.

## Incident and audit checklist

1. Freeze the time window, instance, contact IDs, caller roles, and affected data classes.
2. Preserve CloudTrail, Connect audit history, flow/CloudWatch logs, S3 access/data events, identity-provider logs, client telemetry, and external-system evidence.
3. Redact evidence copies and do not paste live credentials into tickets.
4. Reconstruct principal, credential, API action, resource, result, and downstream fan-out.
5. Revoke sessions/roles or isolate an integration with the smallest reversible change.
6. Validate containment using a forbidden negative test and inspect for replay or delayed queues.
7. Correct policies, rotate exposed secrets/keys where required, and add a regression control.

## Live verification register

Always refresh managed-policy JSON, service-linked-role behavior, security-profile permission names, supported IAM resource types and condition keys, service quotas, regional feature availability, compliance eligibility, retention constraints, and cryptographic defaults before a production change.
