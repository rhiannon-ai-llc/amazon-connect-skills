# Voice ID decommission and migration field guide

## Status and scope

The bundled AWS snapshot states:

- no new Voice ID customers beginning May 20, 2025;
- support and access ended May 20, 2026;
- alternatives include AWS Marketplace partners or an OTP-based design using AWS End User Messaging SMS;
- customers were instructed to enumerate domains with `ListDomains`/`DescribeDomain`, speakers with `ListSpeakers`, fraudsters with `ListFraudsters`, and delete every domain in every account and Region with `DeleteDomain`.

Historical pages describe creation, enrollment, authentication, fraud watchlists, Streams APIs, batch jobs, and events. They remain bundled to explain legacy assets and evidence, not as an implementation recommendation.

## Inventory matrix

```csv
account,region,connect_instance_id,domain_id,domain_name,kms_key_id,integration_association_id,speaker_count,fraudster_count,watchlist_count,flow_refs,client_refs,event_rules,status,evidence_uri
111122223333,us-east-1,INSTANCE,DOMAIN,legacy-voice,KMS,ASSOCIATION,,,,,,,inventory-pending,
```

Enumerate the account/Region matrix from AWS Organizations/configuration records, not only the operator's default profile. Include Regions in which no Connect instance currently exists because orphaned Voice ID domains may still matter.

## Read-only inventory script

This script performs no deletion. Test it with a read-only role and capture errors because the service may no longer be reachable:

```python
#!/usr/bin/env python3
import json
import boto3
from botocore.exceptions import BotoCoreError, ClientError

REGIONS = ["us-east-1", "us-west-2"]  # replace with approved full account/Region inventory

def pages(client, operation, result_key, **kwargs):
    paginator = client.get_paginator(operation)
    for page in paginator.paginate(**kwargs):
        yield from page.get(result_key, [])

records = []
for region in REGIONS:
    client = boto3.client("voice-id", region_name=region)
    try:
        for summary in pages(client, "list_domains", "DomainSummaries"):
            domain_id = summary["DomainId"]
            domain = client.describe_domain(DomainId=domain_id)["Domain"]
            speakers = list(pages(client, "list_speakers", "SpeakerSummaries", DomainId=domain_id))
            fraudsters = list(pages(client, "list_fraudsters", "FraudsterSummaries", DomainId=domain_id))
            watchlists = list(pages(client, "list_watchlists", "WatchlistSummaries", DomainId=domain_id))
            records.append({
                "region": region,
                "domain": domain,
                "speakers": speakers,
                "fraudsters": fraudsters,
                "watchlists": watchlists,
            })
    except (BotoCoreError, ClientError) as error:
        records.append({"region": region, "inventoryError": str(error)})

print(json.dumps(records, default=str, indent=2))
```

Confirm paginator availability and response keys against the installed SDK model. Do not emit biometric audio or voiceprints into ordinary logs. Encrypt the inventory, hash it, and record role/session, account, Regions, timestamp, and script revision.

## Legacy object semantics

### Domain

A domain contained encryption configuration, speakers, fraudsters, watchlists, audio/voiceprints, and Connect associations. Historical `UpdateDomain` replaced supplied attributes; changing KMS initiated asynchronous re-encryption and required the old key to stay available until completion. Do not schedule old-key deletion while any required operation remains unresolved.

Historical `DeleteDomain` removed speakers, voiceprints, recordings, identifiers, and fraud lists. It also made associated flow/API operations fail. Treat it as an irreversible privacy/destruction operation with an approved manifest and evidence.

### Speaker

Historical statuses included `ENROLLED`, `OPTED_OUT`, and `EXPIRED`. `ListSpeakers` returned customer and generated IDs. `DeleteSpeaker` removed records/voiceprints immediately and associated recordings within the documented delayed window; `OptOutSpeaker` also prevented future enrollment. After service end, do not promise these timelines without current AWS confirmation.

### Fraudster and watchlist

A fraudster could belong to multiple watchlists but historically had to remain in at least one unless deleted. Custom watchlists had to be empty before deletion; the default watchlist could not be deleted independently. Delete the domain only after any required metadata export and approval rather than manually untangling objects without a need.

## Event-history interpretation

Legacy Voice ID emitted best-effort events to the default EventBridge bus with source `aws.voiceid`. Common fields included event ID, account, Region, resources, and detail fields such as `sourceId`, action, status, and error. Use `detail.sourceId` for deduplication.

Important historical event groups:

- start/update/evaluate session;
- speaker opt-out, delete, or enrollment;
- fraudster registration/deletion;
- session enrollment request;
- batch speaker enrollment or fraudster registration.

An evaluate-session record could contain authentication and fraud-detection decisions/scores, thresholds, audio windows, generated IDs, watchlist ID, known-fraudster risk, and spoofing risk. It is sensitive security/biometric evidence. EventBridge delivery was best effort, so absence is not proof that an operation never occurred.

## Replacement decision

Compare replacement options against the actual threat model:

| Requirement | Partner biometric/fraud service | OTP via SMS | Knowledge/account signals | Human verification |
|---|---|---|---|---|
| caller authentication | potentially | possession factor | variable | procedural |
| known-fraudster/watchlist detection | vendor-dependent | no | partial | limited |
| spoof/replay defenses | vendor-dependent | no | no | limited |
| accessibility/fallback | required | delivery/device issues | required | required |
| biometric legal/consent load | high | lower, not zero privacy risk | varies | procedural |
| integration latency/availability | validate | validate carrier path | validate systems | staffing-dependent |

For any replacement, document enrollment/verification, consent, opt-out, account recovery, false accept/reject, spoofing/SIM-swap/social engineering, rate limits, step-up policy, agent override, audit, retention/deletion, and degraded-mode behavior.

## OTP pattern

```text
contact flow -> authenticated backend -> issue single-use challenge
                              |
                              +-> AWS End User Messaging SMS -> customer
customer enters code -> backend verifies hash, expiry, attempts, binding
                    -> flow receives only a minimal result
```

Requirements:

- generate cryptographically random, short-lived, single-use codes;
- store only a keyed hash and bind to customer, contact, purpose, and attempt;
- throttle issue/verify by customer, device/session, destination, contact, and account;
- prevent account enumeration and redact phone/code from logs;
- require explicit resend behavior and invalidate prior codes as policy dictates;
- monitor SIM-swap/social-engineering risk and offer a non-SMS recovery path;
- return a minimal allowlisted result to the flow, never the code or storage record.

OTP proves temporary possession of a destination, not the identity or innocence of the speaker.

## Cutover sequence

1. Freeze new Voice ID dependencies and produce the complete inventory.
2. Confirm retention/legal holds and export permitted metadata with integrity evidence.
3. Implement replacement and a feature flag; exercise success, failure, timeout, opt-out, inaccessible customer, fraud escalation, and agent override.
4. Publish new flows/modules and client UI without Voice ID; retain a reviewed rollback only while the old service is actually available.
5. Observe a controlled cohort, then remove legacy execution paths.
6. Approve a manifest of account, Region, domain ID/name, KMS key, and expected impact.
7. Invoke deletion only if still available; record request ID, CloudTrail event, result, timestamp, and follow-up query/error.
8. Remove Connect associations, flow/UI remnants, EventBridge/Firehose consumers, IAM grants, alarms, exports, and keys after dependency and retention checks.
9. Run repository/configuration scans and sample real contacts to prove no remaining runtime dependency.

## Deletion control

Generate a reviewed manifest rather than embedding domain discovery into the destructive command:

```json
{
  "approvedAt": "2026-09-01T15:00:00Z",
  "approvedBy": ["security-owner", "data-owner"],
  "domains": [
    {
      "account": "111122223333",
      "region": "us-east-1",
      "domainId": "DOMAIN_ID",
      "inventorySha256": "SHA256",
      "retentionCleared": true
    }
  ]
}
```

Then have a separately reviewed operator/tool read exactly that manifest. Do not include an unattended bulk-delete script in an ordinary migration document.

## Evidence and residual risk

For every domain record one of:

- **verified deleted**: deletion accepted plus corroborating CloudTrail/current-state evidence;
- **deletion requested, verification unavailable**: include request ID and access failure;
- **not deleted—legal/retention hold**: owner, reason, review date, controls;
- **not queryable after service end**: historical evidence searched, Support case, residual-risk owner.

Finish with scans for `voice-id`, `voiceid`, domain IDs, Voice ID flow action types, association IDs, SDK clients, Streams integrations, event source `aws.voiceid`, and IAM action prefixes across infrastructure, application, flow exports, runbooks, alarms, and data pipelines.
