# Global Resiliency field guide

## Preflight

The bundled snapshot requires a production SAML 2.0 instance, eligible paired Regions, ported numbers for multi-Region telephony, and the applicable AWS support/onboarding arrangement. Verify the current list live. Before replication:

- match all replica quotas to source quotas, not only the resources automatically matched during replication;
- give regional Lambda functions identical names and equivalent configuration/data access;
- replicate or branch Lex bots;
- replace hardcoded supported ARNs with runtime Region-aware attributes;
- ensure KMS keys, S3 buckets, integrations, secrets, event consumers, alarms, and dashboards exist in both Regions;
- remove resource-name conflicts from the target Region.

`$.AwsRegion` is supported for Lambda and Lex ARNs in flows, but not directly in the Lambda block's `flowArn`. When a dynamic flow ARN is needed, build it in a contact attribute and reference that attribute later.

## Replication lifecycle

```bash
aws connect replicate-instance \
  --instance-id "$SOURCE_INSTANCE_ID" \
  --replica-region "$REPLICA_REGION" \
  --replica-alias "$REPLICA_ALIAS" \
  --region "$SOURCE_REGION"
```

Use actual CLI/API parameters from the live API model. The conceptual lifecycle is:

```text
source ACTIVE + alias + SAML + eligible pair
  -> ReplicateInstance
  -> replica with same instance ID
  -> default traffic distribution group
  -> initial configuration mirror
  -> bidirectional near-real-time synchronization
  -> user association
  -> number / agent / sign-in / chat configuration
  -> operational tests and shifts
```

`ReplicateInstance` can fail for same-Region targets, an already replicated instance, missing alias, non-`ACTIVE` state, missing SAML, or resource-name conflicts. Do not repeatedly retry a deterministic conflict.

Mirrored resources in this snapshot include flows/modules, users, routing profiles, queues, security profiles, hours, quick connects, predefined attributes, prompts excluding S3 content, hierarchies, agent statuses, saved reports, published views, data tables, workspaces, module versions/aliases, custom metrics, test cases, and notifications. Saved-report schedules and draft views are examples of content that is not mirrored. Recheck the live list.

## User association

Associate only after the user exists in both instances, and call from the source Region:

```bash
aws connect associate-traffic-distribution-group-user \
  --traffic-distribution-group-id "$TDG_ID" \
  --user-id "$USER_ID" \
  --instance-id "$INSTANCE_ID" \
  --region "$SOURCE_REGION"
```

Use the live CLI shape. Record association results and reconcile users before a shift.

## Coordinated shift

The three dimensions are different:

- `SignInConfig`: which regional sign-in backends serve login; both can be enabled during steady state.
- `AgentConfig`: where agents are distributed after active contact/ACW behavior permits a switch.
- `TelephonyConfig`: where new inbound voice contacts are delivered.

Example full shift:

```json
{
  "SignInConfig": {
    "Distributions": [
      {"Region": "us-west-2", "Enabled": false},
      {"Region": "us-east-1", "Enabled": true}
    ]
  },
  "AgentConfig": {
    "Distributions": [
      {"Region": "us-west-2", "Percentage": 0},
      {"Region": "us-east-1", "Percentage": 100}
    ]
  },
  "TelephonyConfig": {
    "Distributions": [
      {"Region": "us-west-2", "Percentage": 0},
      {"Region": "us-east-1", "Percentage": 100}
    ]
  }
}
```

```bash
aws connect update-traffic-distribution \
  --id "$TDG_ARN" \
  --cli-input-json file://shift.json \
  --region "$CONTROL_REGION"
```

For gradual exercises use 10% increments and observe routing, agent distribution, login, media quality, queue service levels, errors, and cross-Region metrics after each step.

## Change gate

Before a production shift, capture:

- exact source/target Regions and TDG ARN;
- current `GetTrafficDistribution` response and desired payload;
- source and target instance health;
- number/flow association health and agent counts by Region;
- mirrored-resource drift and dependency health;
- current contacts by channel/state, queue backlog, and ACW;
- alarm ownership and rollback payload;
- change window, approver, operator, and communication plan.

After each change, read the distribution back and test a real contact. API success alone does not prove that numbers, flows, agents, media, or external dependencies function.

## Agent behavior and rollback

Agents on active voice contacts normally complete the contact and ACW before moving. Workspace/CCP can show a regional-switch banner; an agent who cannot clear the contact may need refresh/backup continuation according to the current client behavior. Include this in training.

Rollback is another explicit `UpdateTrafficDistribution` with the captured prior state. Do not assume deleting a group or re-running replication is a rollback mechanism.

## Observability

Track CloudTrail configuration/mirroring calls, audit-history changes, Connect/CloudWatch metrics per Region, agent/telephony distribution, contact search across linked instances, dependency health, and user-reported Workspace/CCP switch failures. Some replication conflicts can appear as HTTP 409 in CloudTrail without breaking final synchronization; reconcile the resource rather than treating every 409 as an outage.
