---
name: amazon-connect-rtc-and-chime
description: Implement, customize, diagnose, or test Amazon Connect browser voice media using connect-rtc-js for the agent softphone or StartWebRTCContact with the Amazon Chime SDK for customer web calling. Use for signaling, ICE, audio devices, media lifecycle, VDI, quality telemetry, and teardown; not for telephony routing, phone-number administration, recordings, or generic Chime meetings.
---

# Amazon Connect RTC and Chime

Choose the correct media path first. Agent Connect RTC and customer Chime web
calling use different control surfaces and credentials.

## Read the relevant evidence

- Read [the RTC and Chime field guide](../../references/repositories/media-rtc-chime-field-guide.md)
  for framed versus parent softphone, ICE resolution, `StartWebRTCContact`, Chime
  session code, observer order, teardown, metrics, and test matrix.
- Read [execution planes and authentication](../../references/repositories/execution-planes-and-authentication.md)
  before handling contact context, attendee join tokens, ICE, or signaling.
- Read [version drift, gaps, and testing](../../references/repositories/version-drift-gaps-and-testing.md)
  before selecting Streams, Connect RTC, Connect SDK, and Chime versions.
- Use the generated [AWS source map](references/source-map.md) for current network,
  browser, VDI, web-calling, and media prerequisites.

Repository evidence is frozen at `connect-rtc-js@a2fba3277fde` (`1.3.3`),
`amazon-chime-sdk-js@78e8a23b68f4` (`3.33.0`), and the Connect-specific AI Lab
voice client at `003610e50859`.

Use `$amazon-connect-routing-and-telephony` for PSTN/queue/phone-number concerns
and `$amazon-connect-streams-ccp` for non-media contact control.

## Select the path

### Agent softphone

Streams/CCP owns the contact; Connect RTC owns Amazon Connect signaling and
browser media. Prefer `softphone.allowFramedSoftphone: true`. Use parent-page RTC
only when custom device/media control is required and the application will own
audio element, library load, softphone manager, page lifetime, and VDI testing.

### Customer web calling

A SigV4-authenticated backend or authorized application calls
`StartWebRTCContact`. The result contains Chime meeting and attendee data. The
customer creates `MeetingSessionConfiguration` and `DefaultMeetingSession` with
the attendee `JoinToken`. Chime does not create the Connect contact or route it.

Do not use a Chime meeting token with Connect RTC or a Streams contact token as
a Chime attendee credential.

## Define one media state machine

Model at least:

```text
idle -> requesting-permission -> connecting -> connected
connected -> reconnecting -> connected
connecting|connected|reconnecting -> ending -> idle
any active state -> error -> ending -> idle
```

Reject overlapping starts. Register observers before `audioVideo.start()` or RTC
session start. Apply a bounded start deadline. On every error/timeout/end, stop
media, stop tracks, unsubscribe observers/volume callbacks, unbind/remove audio,
close signaling/peer connections owned by the integration, and clear state.

In batch/serial calling, wait for stop completion or a teardown deadline before
starting the next contact.

## Agent softphone rules

- Keep the CCP/owner tab and required `remote-audio` element alive for the call.
- Initialize `connect.core.initSoftphoneManager` only after Streams and Connect
  RTC are loaded and CCP is configured for parent ownership.
- Prefer the Streams softphone adapter. Custom glue must preserve signaling,
  error publication, device changes, persistent/standby peer connections,
  contact cleanup, and metrics.
- On global-resiliency region change, discard stale sessions and reconcile the
  new contact/ICE/signaling state.
- Detect cross-region contact ICE and use the supported same-region credential
  fallback. Never log TURN credentials or SDP bodies.

`connect-rtc-js` includes Standard, Citrix, DCV, Omnissa, and Azure VDI
strategies. Do not claim VDI support without testing the exact environment and
vendor client version.

## Customer Chime rules

- Validate `ConnectionData.Meeting` and `.Attendee` before constructing the
  Chime configuration. Compile the normalization against installed Connect and
  Chime types.
- Obtain microphone permission only after an explicit customer action.
- Bind the audio element, choose/start input, then start media after observers
  are registered.
- Treat attendee presence as a media signal, not proof of agent identity.
- Throttle volume rendering and unsubscribe at teardown.
- Keep `JoinToken`, meeting credentials, and attendee data out of logs and
  analytics.

The generic Chime SDK and React component repositories implement meeting/media
features, not Connect routing or authorization. Use only the meeting/device/UI
pieces needed for the Connect contact.

## Devices and browser policy

Handle permission granted/denied/dismissed/revoked, no device, unplug/default
change, Bluetooth, output selection when `setSinkId` is supported, autoplay,
background tabs, sleep/wake, and browser-specific constraints. Display actionable
recovery without exposing raw device labels before permission.

Do not silently fall back to a dummy/silent stream in a customer production call
unless the product explicitly supports listen-only behavior. A test harness may
use synthetic audio, but must label that mode.

## Diagnostics

Record contact/connection IDs where allowed, package versions, browser/OS/VDI,
regions, state sequence, permission/getUserMedia error name, chosen device alias,
ICE credential source/mismatch, offer/answer and ICE timing, candidate-pair type,
packet loss/jitter/RTT/concealment, page visibility, and cleanup outcome.

Omit audio, SDP, signaling payloads, contact context tokens, Chime join tokens,
ICE username/password, phone number, and customer content.

Diagnose control before media: confirm the Connect contact exists/routes, then
meeting/signaling credentials, then permissions/devices, then WebRTC negotiation,
then RTP quality/output playback.

## Validation and deliverables

Test all supported browsers, first/denied/revoked permission, device changes,
autoplay/output, repeated calls, early/remote end, network loss/recovery,
TURN-only path, poor network, global failover for agent softphone, every claimed
VDI strategy, observer cleanup, and no retained tracks/elements after failure.

Return the selected media path and why, exact dependency versions, control/media
state machine, runnable setup/teardown, device and error UX, credential/logging
boundary, telemetry, browser/VDI matrix, and evidence that distinguishes unit/
browser checks from a real audible bidirectional Connect call.
