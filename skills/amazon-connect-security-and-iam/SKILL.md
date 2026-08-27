---
name: amazon-connect-security-and-iam
description: Design, review, and troubleshoot Amazon Connect security across AWS IAM, Connect security profiles, federation, resource policies, KMS, application tokens, browser embedding, audit, data protection, and compliance boundaries. Use for least-privilege policies, access failures, custom CCP or Workspace trust, service-linked roles, incident review, and production security gates.
---

# Secure Amazon Connect

Separate the authorization planes before changing a policy. Read [the security field guide](references/security-field-guide.md), then use [the generated source map](references/source-map.md) for authoritative page-level details.

## Authorization planes

1. **AWS IAM** controls management APIs, CLI/SDK access, resource provisioning, service integrations, and who may assume administrative roles.
2. **Connect security profiles** control what signed-in contact-center users can see and do inside Connect applications.
3. **Application and participant credentials** authorize short-lived customer, agent, or media sessions; they are not substitutes for IAM roles.
4. **Browser trust** controls CCP/Workspace embedding, allowed origins, `postMessage` validation, frame policy, and token exposure.
5. **Data-plane policies** cover KMS keys, S3 buckets, Kinesis streams, Lambda resource policies, EventBridge targets, Secrets Manager, and external systems.

An access failure often crosses several planes. Trace principal, credential type, requested action, resource ARN, condition context, organization controls, resource policy, service-linked role, and in-product permission before proposing a broader grant.

## Workflow

1. Build a data and trust-boundary inventory: contacts, recordings, transcripts, profiles, cases, attachments, exports, logs, secrets, tokens, and third parties.
2. Identify every human and workload principal and the exact path by which it obtains credentials.
3. Generate action/resource pairs from the actual API calls. Use explicit instance and subordinate-resource ARNs where supported; document unavoidable `Resource: "*"` actions.
4. Add conditions deliberately: organization/account, Region, source ARN/account, principal tags, resource tags, requested resource tags, MFA, VPC endpoint, and service-mediated calls only where the target service supports them.
5. Reconcile IAM with Connect security profiles and hierarchy/resource restrictions.
6. Validate with IAM policy simulation or Access Analyzer, CloudTrail evidence, and a negative test using the real caller.
7. Review data retention, encryption, redaction, export, deletion, and incident-response paths.

## Non-negotiable safeguards

- Never place long-lived AWS credentials in browser or mobile code. Mint short-lived participant/application sessions through a controlled backend.
- Validate message origin and source on every cross-frame message; use an exact allowlist, never substring or suffix matching.
- Do not log participant tokens, access tokens, authorization headers, full contact attributes, raw transcripts, or profile PII.
- Scope `iam:PassRole` by both role ARN and `iam:PassedToService`; avoid attaching broad Connect managed policies to application workloads.
- Preserve service-linked roles. Diagnose why the service needs one before replacing or deleting it.
- Treat encryption as a system property: key policy, grants, rotation, deletion protection, replica strategy, and downstream decrypt permissions all matter.
- Verify live regional availability, managed-policy contents, supported condition keys, compliance scope, and service quotas.

## Review output

Return a caller-to-resource access matrix, proposed policies, Connect security-profile mapping, trust-boundary diagram, sensitive-data lifecycle, negative tests, audit evidence, and residual risks. For a security review, report only concrete source-to-sink findings; do not equate an SDK service name or generated metadata with an exercised capability.

## References

- [Security and IAM field guide](references/security-field-guide.md)
- [AWS page ownership for this skill](references/source-map.md)
- [Complete Administrator Guide snapshot](../../references/aws-docs/administrator-guide/amazon-connect-administrator-guide.md)
