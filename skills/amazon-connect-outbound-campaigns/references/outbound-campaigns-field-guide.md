# Outbound campaigns field guide

## Resource graph

```text
consent + suppression + Customer Profiles objects
                    |
                    v
              segment ARN --------------------------+
                                                     |
KMS + service role + Connect instance                |
knowledge base -> message template ARN               |
phone/email/SMS endpoint ARN                         |
CAMPAIGN flow draft -> published flow ARN:VERSION ---+--> campaign
                                                          |
                                    schedule + local hours + limits
                                                          |
                                                   lifecycle state
                                                          |
                           contacts + delivery receipts + metrics/events
```

Pin every mutable dependency to a reviewable version where the service permits it. Store the segment query, template content/version, flow content hash, and campaign input with the change record.

## Readiness record

```yaml
campaign:
  type: MANAGED
  channels: [SMS, EMAIL]
  source_segment_arn: arn:aws:profile:REGION:ACCOUNT:domains/DOMAIN/segments/SEGMENT
  flow_arn: arn:aws:connect:REGION:ACCOUNT:instance/INSTANCE/contact-flow/FLOW:VERSION
  schedule:
    start: 2026-09-01T14:00:00Z
    end: 2026-09-01T22:00:00Z
    refresh: PT30M
  recipient_time:
    default_zone: America/Chicago
    unknown_zone_action: suppress
    open: 09:00
    close: 17:00
  limits:
    max_attempts: 2
    minimum_gap: PT24H
  stop_conditions:
    complaint_rate: 0.001
    error_rate: 0.05
    unexpected_audience_delta: 0.02
```

Thresholds are examples; make them explicit business and compliance decisions.

## Minimal CAMPAIGN flow

```json
{
  "Version": "2019-10-30",
  "StartAction": "SendSMS",
  "Actions": [
    {
      "Identifier": "SendSMS",
      "Type": "SendSMS",
      "Parameters": {
        "Message": {
          "MessageSourceType": "TEMPLATE",
          "TemplatedMessage": {
            "WisdomKnowledgeBaseArn": "arn:aws:wisdom:REGION:ACCOUNT:knowledge-base/KB",
            "WisdomMessageTemplateArn": "arn:aws:wisdom:REGION:ACCOUNT:message-template/KB/TEMPLATE"
          }
        },
        "SourceEndpoint": {
          "Address": "arn:aws:connect:REGION:ACCOUNT:phone-number/NUMBER",
          "Type": "CONNECT_PHONENUMBER_ARN"
        }
      },
      "Transitions": {
        "NextAction": "End",
        "Conditions": [],
        "Errors": [{"NextAction": "End", "ErrorType": "NoMatchingError"}]
      }
    },
    {"Identifier": "End", "Type": "EndFlowExecution", "Parameters": {}}
  ]
}
```

For a managed campaign that evaluates delivery state, preserve the required sequence:

```text
SendSMS / SendOutboundEmail / PutDialRequest
  -> Wait (bounded)
  -> GetOutboundCommunicationStatus
       OutboundCommunicationIds: [$.OutboundCommunication.Latest.Id]
  -> Compare $.DeliveryReceipts['`$.OutboundCommunication.Latest.Id`']...
  -> bounded retry or EndFlowExecution
```

When voice is used by a managed campaign, the snapshot requires `dialCriteriaRules`, including a `CheckSegmentMembershipForCustomerProfile` rule with the segment ARN. Verify the current schema before publishing.

## Create and version the flow

```bash
aws connect create-contact-flow \
  --instance-id "$INSTANCE_ID" \
  --name "$FLOW_NAME" \
  --type CAMPAIGN \
  --content file://campaign-flow.json \
  --region "$AWS_REGION"

aws connect create-contact-flow-version \
  --instance-id "$INSTANCE_ID" \
  --contact-flow-id "$FLOW_ID" \
  --description "Approved campaign release" \
  --region "$AWS_REGION"
```

Use the actual CLI response to construct/read the version-qualified ARN; do not guess a version during deployment.

## Create a v2 campaign

```bash
aws connectcampaignsv2 create-campaign \
  --name "$CAMPAIGN_NAME" \
  --connect-instance-id "$INSTANCE_ID" \
  --type MANAGED \
  --connect-campaign-flow-arn "$VERSIONED_FLOW_ARN" \
  --source '{"customerProfilesSegmentArn":"SEGMENT_ARN"}' \
  --channel-subtype-config '{
    "sms": {
      "outboundMode": {"agentless": {}},
      "defaultOutboundConfig": {
        "connectSourcePhoneNumberArn": "PHONE_NUMBER_ARN",
        "wisdomTemplateArn": "TEMPLATE_ARN"
      }
    }
  }' \
  --schedule '{
    "startTime":"2026-09-01T14:00:00Z",
    "endTime":"2026-09-01T22:00:00Z",
    "refreshFrequency":"PT30M"
  }' \
  --communication-time-config '{
    "localTimeZoneConfig":{"defaultTimeZone":"America/Chicago"},
    "sms":{"openHours":{"dailyHours":{"MONDAY":[{"startTime":"T09:00","endTime":"T17:00"}]}}}
  }' \
  --region "$AWS_REGION"
```

If a flow uses multiple channels, declare each in `channel-subtype-config`. Use the current CLI model for the full weekly schedule, communication-limit overrides, journey type, and lifecycle operations.

## Legacy dial-request admission

For workflows that actually use `PutDialRequestBatch`:

1. call `StartCampaign` first;
2. assign a stable client token for one logical admission;
3. set `expirationTime` a few minutes ahead, based on capacity and business freshness;
4. classify every item result rather than treating HTTP success as batch success;
5. on `RequestThrottled`, stop sending, apply jittered backoff, and wait for capacity;
6. fix `InvalidInput`; retrying unchanged input is useless;
7. retry a confirmed failed/expired destination with a new token only when policy permits a new contact attempt.

Pseudo-code:

```ts
for (const chunk of chunked(eligibleRecipients, 25)) {
  const result = await client.putDialRequestBatch({campaignId, dialRequests: chunk});
  persistItemResults(result);
  if (result.failedRequests?.some(x => x.failureCode === "RequestThrottled")) {
    admissionCircuit.open();
    await retryAfterJitter();
  }
}
```

Confirm the live batch size and error schema instead of copying the illustrative `25` blindly.

## Outcomes and retry decisions

Use contact records or contact events and `DisconnectReason` for voice disposition reconciliation:

| Class | Examples in bundled snapshot | Action |
|---|---|---|
| success | customer, agent, third-party, barged, flow, other disconnect | business outcome; do not retry merely because the call ended |
| capacity expiry | `EXPIRED` | reassess freshness, capacity, limits, then admit a new attempt only if allowed |
| destination | `OUTBOUND_DESTINATION_ENDPOINT_ERROR` | validate destination and allowed countries; suppress invalid endpoint |
| configuration | `OUTBOUND_RESOURCE_ERROR` | repair queue/flow/number/campaign/outbound configuration before retry |
| attempt failure | `OUTBOUND_ATTEMPT_FAILED` | investigate, then bounded retry with a new token if permitted |
| telecom | `TELECOM_PROBLEM` | monitor carrier/systemic pattern; bounded retry if permitted |

Delivery success is not business success. Reconcile recipient, segment snapshot, campaign/contact IDs, channel message ID, delivery status, disconnect reason, agent disposition, opt-out, and downstream conversion.

## Compliance and abuse controls

- prove consent/lawful basis for the channel and purpose;
- apply internal and regulatory suppression, do-not-call, opt-out, and complaint signals promptly;
- honor recipient-local contact windows and holidays;
- cap cross-campaign frequency, not only per-campaign frequency;
- present correct sender/caller identity and required disclosures;
- prevent abandoned-call or agent-capacity behavior outside approved policy;
- protect profiles, templates, recordings, events, and exports with least privilege and retention;
- rate-limit programmatic enrollment and require review for audience or volume jumps.

Requirements vary by country, channel, carrier, and use case; obtain legal/compliance approval and refresh live service rules.

## Operational gate

Before start: verify audience count/hash, exclusion count, sample recipients, local-time coverage, template rendering, all flow paths, version ARN, channel configuration, quota/capacity, alarms, dashboards, estimated cost, on-call owner, and stop authority. Send a controlled test cohort and reconcile every resulting record.

During run: monitor admissions, active/queued contacts, agent occupancy, throttle/expiry/failure, delivery/bounce, complaint/opt-out, spend, audience refresh, and downstream lag. Automatically pause on agreed safety thresholds.

After run: stop admission, drain/reconcile, persist disposition and suppression updates, compare expected versus actual audience/outcomes/cost, investigate orphaned contacts or deliveries, and record the exact versions used.
