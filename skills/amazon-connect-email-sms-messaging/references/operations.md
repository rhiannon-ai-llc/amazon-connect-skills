# Email and SMS operations

These channels depend on other AWS messaging services and regulatory controls. Verify current country, registration, sandbox, quota, SES, and pricing behavior before production.

## SMS

### Provisioning sequence

~~~text
AWS End User Messaging SMS
  -> request originator/phone number
  -> choose immutable SMS/voice capability
  -> complete country/brand/campaign registration
  -> enable two-way messaging
  -> destination type Connect Customer
  -> select two-way IAM role
  -> import number into Connect instance
  -> associate inbound flow
  -> queue/routing profile/agent test
~~~

One number shared between voice and SMS is unsupported. Number capabilities cannot change after purchase. Registration can take 15 business days, and monthly lease billing continues while registration is pending.

Before production:

- leave SMS/MMS sandbox;
- complete registration;
- verify spend quota;
- review opt-out lists;
- validate supported destination countries/originator type;
- test inbound, outbound, Unicode/segments, rate limits, retries, and delivery failure;
- define legal/compliance ownership.

### Flow branch

In Check contact attributes:

~~~yaml
namespace: Segment attributes
key: Subtype
operator: Equals
value: connect:SMS
~~~

Branch SMS away from ordinary web chat when prompts, disclosures, opt-out language, message length, or routing differ.

### Opt-out

Default: AWS End User Messaging SMS processes reserved STOP/HELP keywords, replies itself, and does not forward those messages to Connect. A STOP can put the destination on the opt-out list, so later test messages fail.

Self-managed opt-out:

- causes keyword messages to reach your logic;
- makes you responsible for HELP/STOP replies;
- makes you responsible for recording and enforcing consent withdrawal;
- can carry severe legal consequences if agents or automation message opted-out recipients.

For two-way agent messaging, the AWS pattern uses Lambda for initial and subsequent message processing, Connect Customer Profiles, and a MESSAGE_PROCESSOR integration:

~~~bash
aws connect create-integration-association \
  --instance-id INSTANCE_ID \
  --integration-type MESSAGE_PROCESSOR \
  --integration-arn arn:aws:lambda:REGION:ACCOUNT:function:FUNCTION \
  --region REGION
~~~

The flow uses Set recording and analytics behavior, Set contact attributes, Invoke Lambda, and Check contact attributes. Lambda permissions can require KMS GenerateDataKey/Decrypt when Profiles is used.

For a no-agent path, a Lex bot can classify opt-out versus fallback, but legal records and enforcement still require durable logic.

Source: [SMS setup and opt-out](../../../references/aws-docs/administrator-guide/pages/0119-set-up-sms-messaging.md).

## Email

### Architecture

~~~text
customer email / forwarded mailbox / StartEmailContact
  -> SES validation and storage
  -> Connect email address and inbound flow
  -> queue + routing profile email concurrency
  -> agent workspace
  -> reply/StartOutboundEmailContact
  -> queue outbound flow
  -> SES delivery
~~~

Enable SES production access, create the account service role, enable/default domain or import up to five SES-verified custom domains, configure email-message and attachment S3 pointers, and add CORS.

The default domain is <code>INSTANCE_ALIAS.email.connect.aws</code>. It is useful for test or forwarding and cannot be customized.

Create inbound-capable addresses with a published flow. Omit the flow to create an outbound-only/no-reply address. The snapshot permits up to 100 addresses.

APIs named by the admin guide for setup:

~~~text
CreateIntegrationAssociation
AssociateInstanceStorageConfig
DescribeInstanceStorageConfig
CreateEmailAddress
DescribeEmailAddress
UpdateEmailAddressMetadata
~~~

Sources: [email setup](../../../references/aws-docs/administrator-guide/pages/0154-set-up-email.md), [email architecture](../../../references/aws-docs/administrator-guide/pages/0155-how-connect-customer-email-works.md), [enable email](../../../references/aws-docs/administrator-guide/pages/0156-enable-email-for-your-instance.md), [addresses](../../../references/aws-docs/administrator-guide/pages/0157-create-email-addresses.md).

### Queue and routing

Per queue:

- one verified default From address;
- up to 49 additional addresses, 50 total;
- one outbound email flow; if omitted, the default outbound flow is used;
- tag-based access control can filter addresses visible to an agent.

The routing profile's default outbound queue determines addresses available for agent-initiated email. Maximum contacts per agent determines inbound email concurrency; agent-initiated outbound capacity is double that number in this snapshot.

Agents who initiate outbound email need Contact Control Panel - Initiate email conversations permission.

Example policy worksheet:

~~~yaml
queue: Billing
default_from: billing@example.com
additional_from:
  - collections@example.com
outbound_flow: billing-outbound-v7
routing_profile:
  email_max_inbound: 5
  email_max_agent_initiated: 10
tbac:
  BusinessUnit: Billing
~~~

### Email contact and thread semantics

Every inbound and outbound email message is its own contact. Threads are linked by RelatedContactId and conventional email headers. A reply to an older message can create a tree, not a simple list.

StartEmailContact requires either:

- at least one Connect email address in To/CC; or
- an explicit inbound flow.

If both are supplied, the inbound flow wins. If multiple Connect addresses appear in To/CC, multiple inbound contacts can be created.

StartOutboundEmailContact requires a To/CC recipient and an outbound whisper flow.

Self-addressed email is automatically suppressed. Bounce/out-of-office loops are not fully suppressed. Filter early in inbound flow:

~~~text
Check $.CustomerEndpoint.Address contains:
  mailer-daemon
  MAILER-DAEMON
  postmaster
  noreply
  no-reply
  bounces+
or check $.SegmentAttributes['connect:EmailSubject'] for:
  Undeliverable:
  Mail Delivery Failed
-> disconnect or supervisor-review queue
~~~

Comparisons are case-sensitive. Do not use <code>$.SystemEndpoint.Address</code> as the sender; it is the configured Connect address. Optionally disable SES email feedback forwarding only after bounce and complaint SNS topics are configured.

Source: [How email works](../../../references/aws-docs/administrator-guide/pages/0155-how-connect-customer-email-works.md).

### Flow message

Send message can use:

- Customer endpoint address/display name;
- System email address/display name;
- CC and To address lists;
- Segment attribute Email Subject;
- a template or user-defined message attribute;
- Link to contact, when the outbound email should be threaded.

Check Amazon SES Spam Verdict and Virus Verdict segment attributes before creating cases, replying, or routing to ordinary agents. Define FAILED, GRAY, and error behavior from the current schema.

## Content and attachments

### S3 CORS

Email fails when attachments are enabled without the required bucket/CORS. Use explicit origins when possible:

~~~json
[
  {
    "AllowedHeaders": ["*"],
    "AllowedMethods": ["PUT", "GET"],
    "AllowedOrigins": ["https://example.my.connect.aws"],
    "ExposeHeaders": []
  }
]
~~~

Email attachment maximum is 20 MB in the snapshot because of SES. SES can block types even if Connect allows their file extension. Configure scanning, quarantine/error behavior, encryption, retention, and staging cleanup.

Sources: [enable attachments](../../../references/aws-docs/administrator-guide/pages/0040-enable-attachments-to-share-files.md), [attachment scanning](../../../references/aws-docs/administrator-guide/pages/0041-set-up-attachment-scanning.md), [enable email/CORS](../../../references/aws-docs/administrator-guide/pages/0156-enable-email-for-your-instance.md).

### Templates

Templates can provide a signature/disclaimer or complete response. Lifecycle:

~~~text
create draft -> test personalization/helpers -> activate version
  -> agent/flow use -> create new version for changes
~~~

Do not activate a template before validating absent attributes, HTML/plain-text rendering, escaped content, localization, links, legal footer, and injection handling.

Sources: [templates](../../../references/aws-docs/administrator-guide/pages/0158-create-message-templates.md), [activate](../../../references/aws-docs/administrator-guide/pages/0159-activate-a-message-template.md), [versioning](../../../references/aws-docs/administrator-guide/pages/0160-about-versioning-message-templates.md), [personalization](../../../references/aws-docs/administrator-guide/pages/0161-add-personalized-content-to-message-templates.md), [helpers](../../../references/aws-docs/administrator-guide/pages/0162-use-message-template-helpers.md).

### Quick responses

Quick responses serve chat and email and can be personalized by attributes. Set security-profile permissions, knowledge-base association, tags, and version/import ownership. Custom CCPs need explicit quick-response integration.

Sources: [create quick responses](../../../references/aws-docs/administrator-guide/pages/0164-create-quick-responses.md), [permissions](../../../references/aws-docs/administrator-guide/pages/0165-assign-security-profile-permissions.md), [chat/email use](../../../references/aws-docs/administrator-guide/pages/0167-add-quick-responses-for-use-with-chat-and-email-contacts.md), [personalization](../../../references/aws-docs/administrator-guide/pages/0168-add-attributes-for-personalizing-quick-responses.md), [custom CCP](../../../references/aws-docs/administrator-guide/pages/0173-enable-quick-responses-in-a-custom-ccp.md).

Email-thread viewing is not constrained by security profiles in the same way as action permissions. Treat thread content as sensitive and design workspace/data access accordingly.

Source: [email thread visibility](../../../references/aws-docs/administrator-guide/pages/0163-security-profiles-do-not-affect-viewing-an-email-thread.md).

## Operations and observability

### Production matrix

SMS:

- sandbox versus production;
- registered/unregistered;
- opted-in/opted-out;
- STOP/HELP default and self-managed;
- inbound/outbound;
- delivery failure/throttle/spend limit;
- Unicode/multipart;
- bot and agent transfer.

Email:

- default and custom domain;
- inbound address and no-reply;
- StartEmailContact/web form;
- agent reply and initiated outbound;
- multiple Connect addresses in To/CC;
- bounce/out-of-office loop;
- spam/virus verdict;
- attachment allowed/blocked/scanned/oversize;
- template missing attribute;
- TBAC hides From address;
- queue/routing capacity and transfer.

### Evidence

Capture contact IDs and RelatedContactId chain, channel/initiation method, queue, flow version, message/address metadata without content, SES/SMS delivery status, opt-out or bounce state, S3 object/prefix and scan state, agent/routing profile, UTC timestamps, and errors. Redact bodies, addresses, phone numbers, and attachments.

### Rollback

- SMS: revert number-to-flow association or two-way destination only with compliance owner approval; never lose opt-out enforcement.
- Email: restore prior published flow/template, queue outbound flow, address association, and CORS policy.
- Keep addresses/numbers stable during rollback to avoid customer-facing breakage.
- Validate no message loop, orphaned queue, or unintended live-agent route after change.
