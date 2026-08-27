---
name: amazon-connect-networking-and-vdi
description: Configure and diagnose Amazon Connect network paths, firewalls, proxies, DNS, WebRTC media, browser domains, VDI media optimization, endpoint latency, and CCP connectivity. Use for one-way audio, softphone failures, blocked sign-in, VPN or proxy issues, allowlists, or virtual desktops.
---

# Validate Amazon Connect networking and VDI

Separate signaling, API, content, authentication, and real-time media paths. A browser loading successfully does not prove that UDP media, WebSockets, attachments, or federated sign-in work.

## Route the investigation

- Read [network allowlisting and test strategy](references/operations.md#network-contract) before editing a firewall or proxy.
- Read [domain migration](references/operations.md#domain-migration) for <code>my.connect.aws</code>, embedded CCP origins, SAML relay state, or hard-coded URLs.
- Read [VDI and endpoint diagnosis](references/operations.md#vdi-and-endpoint-diagnosis) for Citrix, WorkSpaces, Omnissa, AVD/Windows 365, VPN, headset, or agent workstation issues.
- Use <code>$amazon-connect-agent-operations</code> for CCP-log collection and agent-facing remediation.

## Preserve these invariants

- Connect is outbound-only from the agent network, but it needs TCP 443 and normally UDP 3478. HTTP reachability alone is not a media test.
- Prefer the documented domain allowlist. IP ranges are a fallback that require continuous synchronization across AMAZON_CONNECT, EC2, CLOUDFRONT, and S3 ranges.
- Stateless firewalls need return traffic on the endpoint's ephemeral UDP ports.
- TLS interception, certificate caching, session expiry, WebSocket timeouts, and VPN hairpinning can break a shift long after login.
- The legacy <code>https://alias.awsapps.com/connect/</code> domain is being retired. New links use <code>https://alias.my.connect.aws/</code>; embedded CCP URLs and SAML relay state require deliberate migration.
- Average endpoint latency should remain at or below 300 ms, but latency alone is not sufficient: packet loss, jitter, proxy resolution, CPU pressure, and audio-device drivers also matter.

## Deliverable

Return an evidence table per layer, exact allowlist deltas, test results for TCP/UDP/DNS/WebSocket/media, a comparison path such as VPN versus public or VDI versus local, and rollback steps. Sanitize logs before sharing because CCP diagnostics can contain identifiers and contact context.

Never recommend disabling enterprise security controls as a permanent fix. Use a time-bounded isolation test, then propose the narrowest compatible policy.

## Sources

- [Focused networking and VDI operations](references/operations.md)
- [Complete owned-page source map](references/source-map.md)
- [Raw network setup page](../../references/aws-docs/administrator-guide/pages/0267-set-up-your-network.md)
- [Raw domain migration page](../../references/aws-docs/administrator-guide/pages/0279-update-your-domain.md)
