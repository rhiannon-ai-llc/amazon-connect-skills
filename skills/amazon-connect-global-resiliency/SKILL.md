---
name: amazon-connect-global-resiliency
description: Design, configure, test, and operate Amazon Connect Global Resiliency, including instance replication, traffic distribution groups, regional agent sign-in, telephony and agent shifts, phone numbers, chat, metrics, and failover runbooks. Use for paired-Region continuity work; not for ordinary single-Region high availability.
---

# Operate Amazon Connect Global Resiliency

Read [the Global Resiliency field guide](references/global-resiliency-field-guide.md) before proposing API calls. Availability, eligible Region pairs, onboarding/support requirements, and mirrored resource sets can change; verify them live.

## Workflow

1. Confirm that Global Resiliency is the intended service, the source instance is active and SAML-enabled, the Region pair is eligible, and support/onboarding prerequisites are satisfied.
2. Inventory hardcoded Regions, Lambda and Lex dependencies, prompts in S3, integrations, quotas, users, phone numbers, flows, and resources that are not mirrored.
3. Make dependencies symmetric, then call `ReplicateInstance`; do not pre-create same-named resources in the replica.
4. Wait for mirrored users/resources before associating traffic distribution group users.
5. Configure numbers, custom traffic distribution groups, agent Workspace/CCP, SAML endpoint, chat, metrics, and search.
6. Test `SignInConfig`, `AgentConfig`, and `TelephonyConfig` independently before a coordinated shift.
7. Practice a gradual and a 100% shift, validate active-contact drain/ACW behavior, and test reversal.

## Hard invariants

- Telephony and agent distribution percentages cover both linked Regions, total 100, and use 10% increments.
- `SignInConfig` is independent of agent distribution and can change only on the default traffic distribution group.
- Calls shifted without agents create an unstaffed Region; coordinate telephony, agent, and sign-in changes.
- From the replica Region, pass the traffic distribution group ARN, not only its ID.
- Associate users from the source Region and only after the same username exists in both instances.
- Replication is bidirectional for supported resources after initialization, but Lambda, Lex, third-party integrations, S3 prompt bodies, and several schedules/drafts require separate handling.
- A regional shift is an externally visible production mutation. Require exact group/Region targets, change authorization, prechecks, monitoring, and rollback before executing it.

## References

- [Global Resiliency field guide and runbook](references/global-resiliency-field-guide.md)
- [AWS page ownership for this skill](references/source-map.md)
