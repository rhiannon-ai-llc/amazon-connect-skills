# Agent operations and support

Use this guide for training and support. Procedures assume the agent uses the supported CCP or agent workspace on a desktop browser.

## Agent lifecycle

### Sign-in and cookies

Launch through the configured <code>my.connect.aws</code> URL, IdP, or approved embedded CCP. Verify browser cookies/storage and popup/audio permissions. Do not train agents to use stale <code>awsapps.com/connect</code> bookmarks.

For shared workstations:

- never save credentials;
- sign out of Connect and the IdP;
- close the browser session;
- keep browser/device policy consistent;
- preserve logs before refresh only when troubleshooting.

Sources: [launch CCP](../../../references/aws-docs/administrator-guide/pages/1096-launch-the-ccp.md), [login/logout](../../../references/aws-docs/administrator-guide/pages/1097-log-in-and-log-out-of-ccp.md), [cookies](../../../references/aws-docs/administrator-guide/pages/1098-allow-access-to-cookies.md).

### Status and next status

<code>Available</code> allows routing subject to profile/channel capacity. Custom statuses represent non-routable operational states.

When an agent selects a next status while contacts remain:

1. Connect stops routing new contacts.
2. Completed ACW-only slots are cleared.
3. Connected contacts remain.
4. After the final connected contact and its work are cleared, Connect transitions to the selected status.

If only ACW contacts remain, choosing the status can clear those slots and transition almost immediately. If one chat is connected and another is in ACW, the ACW contact clears, the live chat remains, and the status shows as next status until completion.

Agents can cancel next status by selecting Available again before transition.

Sources: [Available](../../../references/aws-docs/administrator-guide/pages/1102-set-your-status-to-available.md), [next status](../../../references/aws-docs/administrator-guide/pages/1103-set-your-next-status.md), [status in CCP](../../../references/aws-docs/administrator-guide/pages/0536-agent-status-in-the-contact-control-panel-ccp.md).

## Channel playbooks

### Voice

Receive:

1. set Available;
2. verify the offered contact and accept if auto-accept is off;
3. confirm two-way audio before sharing sensitive information;
4. use mute/hold/quick connects as trained;
5. end media;
6. complete ACW;
7. Clear contact.

Outbound:

1. confirm permitted destination and customer context;
2. select number pad/quick connect;
3. verify outbound caller identity and consent policy;
4. call;
5. complete ACW and clear.

If forwarding to a mobile/external device is configured, distinguish the external ringing leg from CCP control and verify recording/transfer behavior. Mobile devices themselves are not supported as CCP softphone endpoints.

Sources: [incoming calls](../../../references/aws-docs/administrator-guide/pages/1104-accept-incoming-calls.md), [outbound calls](../../../references/aws-docs/administrator-guide/pages/1107-make-outbound-calls.md), [audio settings](../../../references/aws-docs/administrator-guide/pages/1099-change-your-audio-device-settings.md), [mobile forwarding](../../../references/aws-docs/administrator-guide/pages/1100-forward-calls-to-a-mobile-device.md), [mobile unsupported](../../../references/aws-docs/administrator-guide/pages/1143-mobile-devices-are-not-supported.md).

### Chat

Accept the offer, use customer context and quick responses, manage concurrent tabs, and clear the contact after ACW. For multi-party chat, identify every participant and avoid disclosing history to the wrong party.

Chat-to-voice while remaining on chat consumes both channel capacities. A transfer to an agent queue can include context; verify the receiving agent sees the intended context and no unnecessary sensitive data.

Sources: [incoming chats](../../../references/aws-docs/administrator-guide/pages/1109-accept-incoming-chats.md), [multi-party chat](../../../references/aws-docs/administrator-guide/pages/1110-host-multi-party-chats.md), [quick responses](../../../references/aws-docs/administrator-guide/pages/1111-search-for-quick-responses-to-customers.md), [chat transfer](../../../references/aws-docs/administrator-guide/pages/1112-transfer-a-chat-to-an-agent-s-queue-with-context.md), [call while chatting](../../../references/aws-docs/administrator-guide/pages/1113-use-the-ccp-to-make-a-call-while-on-a-chat.md).

### Email

Each inbound or outbound email message is a unique contact, linked into a thread. On offer:

1. accept before timeout or it returns to queue;
2. review From, To, CC, subject, thread, and attachments;
3. choose an authorized From address;
4. compose/template the reply;
5. send;
6. keep active for further messages if needed;
7. end and complete ACW.

The reply To field is populated from the inbound contact; CC can be changed. Email has no voice-style hold state and multiple email contacts can be active up to routing-profile limits.

Sources: [incoming email](../../../references/aws-docs/administrator-guide/pages/1114-accept-incoming-emails.md), [From address](../../../references/aws-docs/administrator-guide/pages/1115-select-from-address.md), [forward email](../../../references/aws-docs/administrator-guide/pages/1116-forward-emails.md).

### Tasks

Tasks can be offered, created, paused/resumed, and transferred. Train agents to preserve:

- task name/description;
- reference URL and external system context;
- due/scheduled time;
- queue/agent destination;
- contact/task identifiers;
- final status and ACW.

Sources: [accept task](../../../references/aws-docs/administrator-guide/pages/1117-accept-a-task-assigned-in-the-contact-control-panel-ccp.md), [create task](../../../references/aws-docs/administrator-guide/pages/1118-create-a-new-task-in-the-contact-control-panel-ccp.md), [transfer task](../../../references/aws-docs/administrator-guide/pages/1119-transfer-a-task-to-another-agent-or-queue.md).

### Profiles, cases, knowledge, recommendations, Voice ID

Use Customer Profiles to resolve/associate the correct customer before editing. Cases can be searched, created, commented, associated to the contact, edited, summarized, and used to create tasks only with the relevant permissions. Agent assist/recommendations and Voice ID are signals, not substitutes for the organization's authentication and decision policy.

Sources: [Customer Profiles](../../../references/aws-docs/administrator-guide/pages/1120-accept-incoming-contacts-with-customer-profiles.md), [Cases](../../../references/aws-docs/administrator-guide/pages/1123-search-and-view-cases.md), [content search](../../../references/aws-docs/administrator-guide/pages/1130-search-for-content.md), [recommendations](../../../references/aws-docs/administrator-guide/pages/1131-use-real-time-recommendations.md), [Voice ID](../../../references/aws-docs/administrator-guide/pages/1132-use-voice-id.md).

## Transfers and multi-party work

### Voice consultation

1. While connected, open Quick connects.
2. Select an agent/queue, or dial an allowed external number.
3. Customer is placed on hold while the agent consults the destination.
4. Choose Join for conference.
5. Choose Leave to complete transfer, or return to customer if transfer fails.
6. Complete ACW and Clear contact.

Agents see quick connects from queues in their routing profile, including the default outbound queue.

Each agent connection can create a new contact record. Preserve Initial/Previous/Next contact IDs when investigating.

### Multi-party calls

Identify roles before adding participants. Confirm recording/consent and sensitive-data handling. The snapshot supports up to six participants when the instance option is enabled. Watch for participant-specific mute/hold and do not confuse supervisor monitor/barge with ordinary conference.

Sources: [transfer calls](../../../references/aws-docs/administrator-guide/pages/1105-transfer-calls.md), [multi-party calls](../../../references/aws-docs/administrator-guide/pages/1106-host-multi-party-calls.md).

## Support and evidence collection

### First five minutes

Capture before refresh:

~~~yaml
timestamp_utc: 2026-08-26T15:04:05Z
agent: redacted-username
instance_region: us-west-2
ccp: default-v2
channel: VOICE
contact_ids: [contact-leg-1]
state:
  agent: Available
  contact: Connected
network: {wired: true, vpn: false, vdi: false}
browser_os: "Chrome / Windows"
headset: "vendor model / firmware"
expected: "two-way audio"
observed: "customer cannot hear agent"
scope: "one agent, reproducible"
~~~

Then:

1. download CCP logs from Settings before refresh;
2. preserve contact IDs and transfer legs;
3. run the endpoint connectivity utility;
4. obtain contact-record QualityMetrics and DeviceInfo;
5. compare default CCP versus embedded/custom;
6. compare known-good headset, workstation, network, and user one at a time.

CCP log file is <code>agent-log.txt</code>. The log parser shows snapshots/logs, clock skew, API latency, and WebRTC metrics. CCP logs do not persist through refresh.

Sources: [CCP logs/parser](../../../references/aws-docs/administrator-guide/pages/1142-download-and-review-ccp-logs.md), [connectivity](../../../references/aws-docs/administrator-guide/pages/1134-validate-connectivity-to-connect-customer.md), [audio](../../../references/aws-docs/administrator-guide/pages/1135-troubleshoot-audio-quality-issues.md), [QualityMetrics](../../../references/aws-docs/administrator-guide/pages/1136-use-qualitymetrics-to-diagnose-audio-issues.md).

### Symptom routing

| Symptom | First layer | Checks |
|---|---|---|
| CCP will not load | identity/browser/network | URL, SAML, cookies, TLS, CSP |
| no incoming offer | routing | status, profile, queue, concurrency, channel |
| one-way/no audio | device/WebRTC/network | selected device, mic permission, UDP 3478, packet loss |
| call disconnect | network/telephony | QualityMetrics, exact leg/time, VPN, transfer |
| outbound unavailable | permissions/queue/telephony | outbound setting, default queue, country, caller ID |
| attachment absent | storage/CORS/firewall/scanning | bucket, CORS, GET/PUT, scan status |
| humming/noise | device/electrical | known-good headset, USB/power, driver |
| screen recording absent | instance/flow/agent app | enabled storage, flow block, desktop permission |

Sources: [CCP issues](../../../references/aws-docs/administrator-guide/pages/1141-contact-control-panel-ccp-issues.md), [outbound](../../../references/aws-docs/administrator-guide/pages/1144-can-t-make-outbound-calls.md), [attachments](../../../references/aws-docs/administrator-guide/pages/1145-attachments-are-not-appearing.md), [humming](../../../references/aws-docs/administrator-guide/pages/1146-humming-sound-in-headset.md), [screen recording](../../../references/aws-docs/administrator-guide/pages/1147-troubleshoot-screen-recording.md).

### Escalation package

Include a narrow UTC window, two or three representative contact IDs, exact expected/observed behavior, scope, reproduction rate, agent/site/device/VDI/network details, redacted CCP logs, endpoint JSON, QualityMetrics, and changes attempted. Never share full transcripts, tokens, customer email/phone, or unrestricted raw logs.
