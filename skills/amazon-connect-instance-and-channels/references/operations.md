# Instance and channel operations

This playbook is synthesized from the bundled AWS-native Administrator Guide snapshot. Use the linked raw pages for exact console labels, current-in-snapshot limits, and edge cases. Verify live before relying on Regions, quotas, countries, number inventory, or pricing.

## Topology

### Default decision

Start with one instance. A Global Resiliency replica pair is still one logical topology for this decision. Split only when a hard boundary outweighs duplicated configuration and analytics.

| Driver | One instance favors | Multiple instances favor |
|---|---|---|
| Reporting | One contact/agent/configuration plane | Independent reporting and data ownership |
| Routing and agent mobility | Shared queues, profiles, and operations | Hard organizational isolation |
| Change management | Less drift and duplication | Independent release cadence and admin teams |
| Reliability | Fewer replicated artifacts | Smaller fault and change blast radius |
| Geography | Central operating model | Residency, agent-location, or latency constraint |
| Quotas | Shared quota pool to manage | Independent quota pools |
| Security | Common security model | Hard tenant or regulated-data boundary |

The snapshot calls out geographic isolation requirements for agents in India, South Korea, and South Africa. Validate the current requirement and the account's commercial partition before final design.

Record the decision as an ADR:

~~~yaml
decision: single-instance
region: us-west-2
global_resiliency_pair: null
identity: saml-2.0
hard_boundaries:
  data_residency: US
  administrator_separation: false
  legal_entities: [ExampleCo]
operational_tradeoffs:
  quota_pool: shared
  reporting: centralized
  blast_radius: instance-wide
review_if:
  - regulated geography is added
  - independent legal control becomes mandatory
  - service quotas cannot support the forecast
~~~

Sources: [Single or multiple instances](../../../references/aws-docs/administrator-guide/pages/0021-single-instance-or-multiple-instances.md), [architecture](../../../references/aws-docs/administrator-guide/pages/0017-architectural-guidance.md), [quota planning](../../../references/aws-docs/administrator-guide/pages/0009-plan-ahead-with-quotas.md).

## Creation and immutable choices

### Pre-create contract

Freeze these values before creating the instance:

| Choice | Constraint or effect |
|---|---|
| AWS account and Region | Security, billing, residency, service/number availability, quotas |
| Identity management | Connect-managed, one linked Directory Service directory, or SAML 2.0; cannot be changed later |
| Access URL label | Globally unique across Regions; cannot be changed |
| Initial administrator | Connect Admin security profile; emergency-access ownership must be explicit |
| Inbound/outbound voice | Instance telephony capability, not the complete routing design |
| Early media | Normally enabled; unsupported by Transfer to phone number |
| Multi-party voice/chat | Up to six participants in the snapshot; existing instances can require explicit enablement |
| Default storage | S3 and KMS for recordings, transcripts, reports, flow logs, email |
| Customer Profiles | A default domain is created unless deliberately changed |
| Tags | Ownership, environment, cost, and access-control inputs |

Directory Service directories can be linked to one Connect instance at a time. SAML creates the Connect user representation but authentication remains with the IdP. Preserve a tested emergency-admin path appropriate to the identity mode.

### Creation resource graph

~~~text
AWS account + Region
  -> identity model + immutable alias
  -> Connect instance + initial administrator
  -> S3/KMS data locations + CloudWatch flow-log group
  -> channel features
  -> users/security profiles/hierarchies
  -> hours/queues/routing profiles
  -> flows/prompts/Lex/Lambda
  -> phone numbers and entry-flow associations
  -> agent/customer end-to-end test
~~~

Do not claim the instance is ready when creation completes. At minimum, validate admin sign-in, agent sign-in, inbound and/or outbound contact, queue routing, ACW, recording/transcript storage, flow logs, and a failure branch.

Sources: [Create an instance](../../../references/aws-docs/administrator-guide/pages/0035-create-a-connect-customer-instance.md), [plan identity](../../../references/aws-docs/administrator-guide/pages/0028-plan-identity-management.md), [SAML setup](../../../references/aws-docs/administrator-guide/pages/0030-configure-saml-with-iam-for-connect-customer.md), [emergency login](../../../references/aws-docs/administrator-guide/pages/0043-emergency-login-to-the-connect-customer-admin-website.md).

## Storage and encryption

The default bucket and key can serve multiple artifact types, or recordings and reports can be separated. Capture the bucket, prefix, KMS key, retention, access-log, and ownership for every artifact:

- voice recordings and conversational-analytics audio;
- chat transcripts and analysis;
- email messages and attachments;
- screen recordings;
- exported reports;
- flow logs;
- live media streams when enabled.

Creating a call-recording bucket enables only the instance-side prerequisite. A flow still needs Set recording and analytics behavior. Screen recording similarly requires instance setup and flow behavior. Live media and screen recording are not enabled by default.

Connect does not support S3 Object Lock compliance mode for its default storage integration. Attachment buckets with Object Lock are also unsupported in the snapshot. If WORM retention is mandatory, design an authorized downstream copy and prove encryption, chain of custody, retention, deletion, and replay implications; do not simply enable Object Lock on the Connect bucket.

For attachment staging, use a narrowly scoped lifecycle such as one day. Never apply that lifecycle to the entire Connect bucket. Without versioning, an accidental expiration is permanent.

### Attachment CORS example

Allow only actual customer and agent origins when possible:

~~~json
[
  {
    "AllowedMethods": ["PUT", "GET"],
    "AllowedOrigins": [
      "https://contact.example.com",
      "https://example.my.connect.aws"
    ],
    "AllowedHeaders": ["*"]
  }
]
~~~

The AWS page also shows wildcard origin as an option, but explicit origins reduce exposure. Email will not work if attachments are enabled without the required S3 bucket and CORS policy. The legacy <code>awsapps.com/connect</code> domain cannot administer the newer attachment configuration; migrate to <code>my.connect.aws</code>.

Sources: [Update instance settings](../../../references/aws-docs/administrator-guide/pages/0039-update-settings-for-your-connect-customer-instance.md), [attachments](../../../references/aws-docs/administrator-guide/pages/0040-enable-attachments-to-share-files.md), [attachment scanning](../../../references/aws-docs/administrator-guide/pages/0041-set-up-attachment-scanning.md).

## Channel readiness

### Common gate

Every channel needs:

1. instance feature enabled;
2. service-side resource such as number, address, widget, or task integration;
3. entry/default/event flows;
4. queues and routing profiles with channel concurrency;
5. agent security-profile and workspace/CCP access;
6. storage, CORS, KMS, logging, retention, and redaction;
7. quota/capacity and failure-path design;
8. end-to-end test from the real customer surface.

### Voice and phone numbers

- Select the Region closest to agents/media endpoints while meeting business constraints.
- Determine DID/toll-free, country, inbound/outbound, caller ID, emergency calling, and regulatory documentation.
- Porting is a coordinated carrier change. Do not cancel the existing carrier before AWS confirms completion.
- Verify flows before port day, maintain rollback contacts, and test inbound, outbound, IVR, queue, transfer, callback, recording, and emergency behavior as applicable.
- Releasing a number is destructive and can affect reachability; resolve every association first.
- Third-party numbers and international number requests have separate constraints.

Useful raw pages: [voice channel](../../../references/aws-docs/administrator-guide/pages/0050-voice-channel.md), [porting precautions](../../../references/aws-docs/administrator-guide/pages/0054-things-to-know-before-porting.md), [verify before port](../../../references/aws-docs/administrator-guide/pages/0066-how-to-verify-flows-before-numbers-are-ported.md), [claim/manage numbers](../../../references/aws-docs/administrator-guide/pages/0072-claim-and-manage-your-phone-numbers.md), [move across instances](../../../references/aws-docs/administrator-guide/pages/0079-move-a-phone-number-across-instances.md).

### Chat and web/mobile messaging

- Choose hosted communications widget versus Participant APIs/custom UI.
- Configure allowed domains and pass only required contact/customer attributes.
- Decide persistence, timeouts, receipts, formatting, notifications, authentication, attachments, transcripts, message streaming, and in-flight redaction.
- Treat StartChatContact as a resource-creating operation and ensure the customer client obtains and uses the participant token correctly.
- Test browser restrictions, third-party cookies, mobile lifecycle, reconnect, stale sessions, attachment CORS, bot-to-agent transfer, and transcript download.

Useful raw pages: [chat setup](../../../references/aws-docs/administrator-guide/pages/0085-set-up-your-customer-s-chat-experience.md), [API-started chat](../../../references/aws-docs/administrator-guide/pages/0095-start-chats-in-your-applications-by-using-connect-customer-apis.md), [persistent chat](../../../references/aws-docs/administrator-guide/pages/0109-enable-persistent-chat.md), [customer authentication](../../../references/aws-docs/administrator-guide/pages/0114-set-up-customer-authentication.md), [message processing/redaction](../../../references/aws-docs/administrator-guide/pages/0118-enable-in-flight-sensitive-data-redaction-and-message-processing.md).

### Tasks

Define who or what creates tasks, templates, references, scheduled time, queue, routing profile concurrency, pause/resume behavior, and third-party integration ownership. Do not enable self-assigned tasks without understanding how they consume agent slots and affect routing.

Useful raw pages: [tasks](../../../references/aws-docs/administrator-guide/pages/0141-set-up-tasks.md), [task channel](../../../references/aws-docs/administrator-guide/pages/0142-task-channel.md), [pause/resume](../../../references/aws-docs/administrator-guide/pages/0143-pause-and-resume-tasks.md), [templates](../../../references/aws-docs/administrator-guide/pages/0144-create-task-templates.md).

### In-app, web, video, and screen sharing

Validate endpoint/browser requirements, camera/microphone permissions, URL restrictions, multi-user behavior, agent desktop integration, media network paths, and privacy indicators. Screen recording and customer screen sharing are different features with different storage and control paths.

Useful raw pages: [in-app/web/video setup](../../../references/aws-docs/administrator-guide/pages/0133-set-up-in-app-web-video-calling-and-screen-sharing-capabilities.md), [native integration](../../../references/aws-docs/administrator-guide/pages/0135-integrate-in-app-web-video-calling-and-screen-sharing-natively-into-your-applica.md), [multi-user calls](../../../references/aws-docs/administrator-guide/pages/0136-enable-multi-user-in-app-web-and-video-calling.md), [URL restriction](../../../references/aws-docs/administrator-guide/pages/0140-enable-url-restriction-for-screen-sharing.md).

## Change and verification checklist

- Snapshot current settings, flow versions, associations, bucket policies, KMS grants, queues, routing profiles, numbers, and alarms.
- Classify every change as immutable, replace-only, disruptive, reversible, or additive.
- Use a test instance when identity/topology or broad channel behavior is uncertain.
- Test through the customer entry point and the production-like agent desktop.
- Confirm artifacts land in the expected bucket/prefix and can be decrypted by intended readers only.
- Check flow error/fatal metrics and logs; confirm no contact reaches an unintended queue.
- Document rollback limits. Identity and access URL choices require migration, not rollback.

Sources: [test instance](../../../references/aws-docs/administrator-guide/pages/0036-create-a-test-instance.md), [sample voice/chat/task test](../../../references/aws-docs/administrator-guide/pages/0047-test-voice-chat-and-task-experiences-in-connect-customer.md), [channel setup](../../../references/aws-docs/administrator-guide/pages/0048-set-up-your-channels.md).
