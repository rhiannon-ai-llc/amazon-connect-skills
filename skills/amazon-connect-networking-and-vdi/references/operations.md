# Networking and VDI operations

This guide separates browser/API connectivity from WebRTC media and endpoint health. Use exact Region-specific domains and ranges from the raw network page and verify the live AWS IP-ranges feed before changing production controls.

## Network contract

### Required paths

The agent environment establishes outbound connections. Core transport:

| Path | Protocol | Purpose |
|---|---|---|
| Connect/CCP/API/auth/content domains | TCP 443 | sign-in, UI, API, WebSocket signaling, telemetry |
| Regional TURN load balancers | UDP 3478 | WebRTC media traversal |
| S3/CloudFront | TCP 443 | static content, attachments, some sign-in/content paths |

Representative domain families from the snapshot:

- <code>rtc*.connect-telecom.REGION.amazonaws.com</code> for legacy CCP voice signaling;
- <code>ALIAS.my.connect.aws/ccp-v2</code>, <code>/api</code>, <code>/auth/authorize</code>, and <code>/awas/api</code>;
- <code>*.cloudfront.net</code>;
- <code>*.telemetry.connect.REGION.amazonaws.com</code>;
- <code>participant.connect.REGION.amazonaws.com</code>;
- <code>*.transport.connect.REGION.amazonaws.com</code>;
- attachment S3 endpoints and S3 dual-stack sign-in paths;
- <code>TurnNlb-*.elb.REGION.amazonaws.com</code> on UDP 3478;
- Global Resiliency sign-in and Region-discovery domains when used.

Do not paste this representative list into a firewall unchanged. Resolve exact patterns, Region, CCP generation, customer widget, attachments, integrations, and ACGR from [the complete network table](../../../references/aws-docs/administrator-guide/pages/0267-set-up-your-network.md).

### Domain allowlist versus IP ranges

Prefer domains. If policy requires IPs, maintain:

- AMAZON_CONNECT, GLOBAL and instance Region, UDP 3478;
- EC2, GLOBAL and instance Region, TCP 443;
- CLOUDFRONT, all global ranges;
- S3 for us-east-1, us-west-2, and the instance Region as documented.

AWS publishes new media IP ranges at least 30 days before use in the snapshot. Build an update and audit process that applies them within that window. Never copy a one-time list into a static change ticket and call the dependency closed.

Stateless firewalls need inbound response traffic to endpoint ephemeral ports. Typical ranges noted by AWS are Windows UDP 49152-65535 and Linux UDP 32768-61000; verify the actual endpoint OS policy.

### Proxy and TLS controls

- Bypass media from HTTP proxies; UDP TURN is not HTTP.
- Preserve WebSocket upgrades and long-lived TCP sessions.
- Configure TLS inspection only if the full Connect path supports it and the enterprise certificate chain is present.
- Certificate/session cache timeout should exceed a complete shift plus breaks; mid-shift expiry can look intermittent.
- Avoid VPN hairpinning media through a distant concentrator.
- Prefer wired endpoints for call-center operations.

Test more than 200 calls when validating a network design. If softphone errors, drops, conference failures, or transfer failures exceed roughly 2 percent, investigate proxy/DNS behavior and evaluate the documented IP-range option.

### Layered validation

~~~text
1 DNS: resolve CCP, API, telemetry, participant, transport, TURN
2 TLS: certificate chain, SNI, inspection, 443 reachability
3 HTTP/API: sign-in, CCP assets, API calls, attachments
4 WebSocket: stable signaling session through proxy/firewall
5 UDP: 3478 to regional TURN and return ephemeral ports
6 WebRTC: device permission, ICE, audio in both directions
7 load: concurrency, long shifts, transfer/conference, VPN failover
~~~

An <code>nslookup</code> of the regional TURN name and an expected softphone test error can confirm DNS routing, but neither proves UDP media.

Sources: [network setup](../../../references/aws-docs/administrator-guide/pages/0267-set-up-your-network.md), [detailed paths](../../../references/aws-docs/administrator-guide/pages/0269-detailed-network-paths.md), [CCP connection](../../../references/aws-docs/administrator-guide/pages/0276-how-call-center-agents-connect-to-the-contact-control-panel-ccp.md), [WebRTC](../../../references/aws-docs/administrator-guide/pages/0277-how-ccp-uses-webrtc.md).

## Domain migration

Legacy:

~~~text
https://ALIAS.awsapps.com/connect/
~~~

Current:

~~~text
https://ALIAS.my.connect.aws/
~~~

Inventory and update:

- bookmarks, launchers, internal portals, training, and runbooks;
- Streams <code>ccpUrl</code> and embedded-frame approved origins;
- reverse proxies and CSP;
- SAML RelayState/destination;
- IdP allowlists and application definitions;
- firewall/proxy domain rules;
- APIs or scripts that build links;
- monitoring synthetics.

For SAML migration, use the documented <code>new_domain=true</code> behavior and correctly double-encode a nested RelayState. Remove the legacy <code>/connect</code> prefix from the destination. Copy the exact current examples from the raw page rather than hand-encoding a production URL.

Allow the instance's <code>my.connect.aws</code> domain and <code>*.static.connect.aws</code>, plus the documented sign-in domains. TLS 1.2 is required and TLS 1.3 is recommended in the snapshot.

Every origin that embeds Connect must be explicitly approved. An allowlisted domain is not equivalent to a permissive wildcard origin, and scheme/port differences matter.

Migration validation:

1. test direct admin and agent sign-in;
2. test IdP-initiated and SP/deep-link SAML paths;
3. test embedded CCP initialization and third-party cookie behavior;
4. test voice, chat, transfer, attachments, logout, and session renewal;
5. inspect CSP, frame-ancestor, origin, and mixed-content errors;
6. retain a time-bounded rollback link until cutover is accepted.

Sources: [domain update](../../../references/aws-docs/administrator-guide/pages/0279-update-your-domain.md), [integrated-app allowlist](../../../references/aws-docs/administrator-guide/pages/0278-use-an-allowlist-for-integrated-applications-in-connect-customer.md), [third-party cookies](../../../references/aws-docs/administrator-guide/pages/0236-using-connect-customer-with-third-party-cookies.md).

## VDI and endpoint diagnosis

### Architecture choices

Without media optimization, audio can traverse:

~~~text
headset -> endpoint -> virtual desktop session -> VDI egress -> Connect media
~~~

Media optimization moves real-time media closer to the physical endpoint while the workspace UI remains virtual. Validate the exact supported client, workspace, browser, deployment, and version combination for:

- Citrix cloud desktops;
- Amazon WorkSpaces;
- Omnissa cloud desktops;
- Azure Virtual Desktop and Windows 365.

Do not assume a generic browser-based VDI setup is optimized because the UI loads. Confirm the Connect optimization indicator and compare WebRTC metrics.

Sources: [VDI overview](../../../references/aws-docs/administrator-guide/pages/0270-use-connect-customer-in-a-vdi-environment.md), [Citrix](../../../references/aws-docs/administrator-guide/pages/0271-citrix-cloud-desktops.md), [WorkSpaces](../../../references/aws-docs/administrator-guide/pages/0272-amazon-workspaces-cloud-desktops.md), [Omnissa](../../../references/aws-docs/administrator-guide/pages/0273-omnissa-cloud-desktops.md), [AVD/Windows 365](../../../references/aws-docs/administrator-guide/pages/0274-azure-virtual-desktop-and-windows-365.md), [audio optimization](../../../references/aws-docs/administrator-guide/pages/0275-use-the-agent-workspace-to-optimize-audio-for-amazon-workspaces-citrix-omnissa-a.md).

### Isolation matrix

Change one dimension at a time:

| Dimension | A | B | Interpretation |
|---|---|---|---|
| Network | corporate VPN | public internet | isolates VPN/proxy/firewall path |
| Desktop | VDI | local physical | isolates remoting/media optimization |
| Browser/UI | custom/embedded CCP | default CCP | isolates custom integration |
| Transport | wired | Wi-Fi | isolates local radio/interference |
| Audio | primary headset | known-good headset | isolates device/driver |
| Agent | affected user | known-good user | isolates profile/permissions |
| Site | affected office | known-good office | isolates site path |

Average latency should not exceed 300 ms. Also examine packet loss, jitter, round-trip time, selected audio devices, CPU/memory, browser extensions, driver/firmware, USB hubs, and sleep/power policy.

Use <code>DeviceInfo</code> in the contact record to identify endpoint details. Compare the default CCP to custom integrations before blaming the service.

### Endpoint test utility

The AWS utility validates WebRTC/media, latency, and ports and can export JSON. Supported URL inputs in the snapshot include:

- <code>lng</code>;
- <code>autoRun</code>;
- <code>connectInstanceUrl</code>;
- <code>regions</code>.

Keep exported test JSON with UTC timestamp, agent/site/VDI state, and the reproducing contact IDs.

Sources: [connectivity utility](../../../references/aws-docs/administrator-guide/pages/1134-validate-connectivity-to-connect-customer.md), [network troubleshooting](../../../references/aws-docs/administrator-guide/pages/1137-troubleshoot-your-network.md), [workstation troubleshooting](../../../references/aws-docs/administrator-guide/pages/1138-troubleshoot-an-agent-s-workstation.md), [QualityMetrics](../../../references/aws-docs/administrator-guide/pages/1136-use-qualitymetrics-to-diagnose-audio-issues.md).

## Incident evidence and escalation

Collect before refresh or restart:

- exact UTC and local timestamps;
- instance/Region, agent username, routing profile, CCP URL/type;
- contact ID and every transfer/conference leg;
- browser/OS/VDI/client/headset versions;
- wired/Wi-Fi/VPN/proxy state;
- CCP <code>agent-log.txt</code>;
- endpoint test JSON;
- contact-record QualityMetrics and DeviceInfo;
- packet-loss/jitter/RTT trend around the failure;
- whether one-way audio direction is agent-to-customer or customer-to-agent;
- a known-good comparison.

CCP logs do not persist through refresh. Redact customer identifiers, attributes, transcripts, numbers, and tokens before sharing.

Escalate with a minimal time window and representative contact IDs. Do not send a giant log archive without explaining the exact expected and observed state transition.
