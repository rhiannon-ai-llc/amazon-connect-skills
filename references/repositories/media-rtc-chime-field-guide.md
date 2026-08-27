# Voice media: Connect RTC and Chime

Amazon Connect has two distinct browser voice paths in this repository set:

| Path | Control/session owner | Media implementation | Typical user |
|---|---|---|---|
| Agent softphone | Streams/CCP contact and connection | `connect-rtc-js` | Signed-in contact-center agent |
| Customer web calling | `StartWebRTCContact` | Amazon Chime SDK meeting session | Website/app customer calling a flow |

Do not combine their tokens, signaling objects, or lifecycle APIs.

Source snapshots:

- `connect-rtc-js@a2fba3277fde`, package `1.3.3`.
- `amazon-chime-sdk-js@78e8a23b68f4`, package `3.33.0`.
- `amazon-chime-sdk-component-library-react@cd1b3572974e`, package `3.13.0`.
- Connect-specific Chime orchestration:
  `ai-agents-lab-amazon-connect@003610e50859/src/test-harness/voice-client.ts`.

## Agent softphone: prefer framed media

In a normal Streams integration the embedded CCP owns the softphone. This keeps
Connect RTC and its signaling context inside the managed iframe:

```js
connect.core.initCCP(document.getElementById("ccp"), {
  ccpUrl: "https://example.my.connect.aws/ccp-v2/",
  loginPopup: true,
  softphone: { allowFramedSoftphone: true },
});
```

Use parent-page RTC only when the application needs direct audio-device/media
control and has been tested across browsers and VDI environments:

```html
<audio id="remote-audio" autoplay></audio>
<script type="module">
  import "amazon-connect-streams";
  import "connect-rtc-js";

  connect.core.initCCP(document.getElementById("ccp"), {
    ccpUrl: "https://example.my.connect.aws/ccp-v2/",
    softphone: { allowFramedSoftphone: false },
  });
  connect.core.initSoftphoneManager({ allowFramedSoftphone: true });
</script>
```

The `remote-audio` element is part of this integration contract. Keep autoplay
policy, output-device selection, tab lifecycle, and page framing in the test
matrix. Closing the owner tab or removing the media element can end or mute the
call.

## What Connect RTC implements

`connect-rtc-js@a2fba3277fde/src/connect-rtc.js` exports:

```text
RTCSession, MediaDevices, RtcPeerConnectionFactory
RtcPeerConnectionManager, RtcPeerConnectionManagerV2
StandardStrategy, CitrixVDIStrategy, DCVWebRTCStrategy
OmnissaVDIStrategy, AzureVDIStrategy, FailedVDIStrategy
```

The source implements more than a simple `RTCPeerConnection` wrapper:

- `src/rtc_session.js`: media acquisition, offer/answer, SDP/ICE, signaling,
  accept/talking state, teardown.
- `src/signaling.js` and `src/signaling_channel_manager.js`: JSON-RPC WebSocket
  signaling, channel/retry lifecycle.
- `src/call_session.js` and `src/shared_media_session.js`: call-specific state
  over reusable media.
- `src/rtc_peer_connection_manager_v2.ts`: multiple call sessions, standby and
  persistent peer connections, page-load warmup, shared media, device switching.
- `src/credential_resolver.ts`: contact-provided versus API-fetched ICE
  credentials and cross-region fallback.
- `src/session_report.js`: setup timing, ICE, device/browser/network/VDI and RTP
  quality metrics.

These are internal integration details. Prefer the Streams softphone manager
unless deliberately maintaining a custom glue layer based on Streams
`src/softphone.js`.

## ICE resolution invariant

The V2 manager compares the first contact ICE URL with a cached agent-region URL.
If they differ, it requests same-region credentials through the supplied
transport callback. It records `contact-provided` or `api-fetched` and whether a
region mismatch occurred.

Operationally:

- Do not cache TURN usernames/passwords beyond their lifetime.
- Record credential source and region mismatch, never the credential values.
- If no ICE credentials are available, fail the media setup explicitly rather
  than creating an unusable peer connection.
- A global-resiliency switch must clear/recreate sessions; stale ICE/signaling
  state is not portable across regions.

## Media diagnostics

For a failed or degraded agent call, preserve this evidence:

```text
contact ID and connection ID
Streams and Connect RTC versions
CCP region, contact region, ICE credential source, mismatch flag
selected input/output device IDs after hashing or local aliasing
permission state and getUserMedia error name
offer/answer and ICE timing without SDP bodies or credentials
candidate-pair type/protocol and state without TURN secrets
packet loss, jitter, RTT, audio level, bytes/packets, concealment where available
browser/OS/VDI strategy and page visibility changes
call state sequence and cleanup result
```

Avoid dumping SDP, WebSocket payloads, contact tokens, ICE passwords, or customer
audio to logs.

## Customer web calling control sequence

The Connect API creates a voice contact and returns Chime meeting/attendee data:

```ts
import { ConnectClient, StartWebRTCContactCommand } from "@aws-sdk/client-connect";
import {
  ConsoleLogger,
  DefaultDeviceController,
  DefaultMeetingSession,
  LogLevel,
  MeetingSessionConfiguration,
} from "amazon-chime-sdk-js";

const response = await connectClient.send(new StartWebRTCContactCommand({
  InstanceId: instanceId,
  ContactFlowId: contactFlowId,
  ParticipantDetails: { DisplayName: "Customer" },
  Attributes: { source: "web-call" },
}));

const data = response.ConnectionData;
if (!response.ContactId || !data?.Meeting || !data.Attendee) {
  throw new Error("StartWebRTCContact response lacks meeting data");
}

const configuration = new MeetingSessionConfiguration(
  {
    Meeting: {
      MeetingId: data.Meeting.MeetingId,
      MediaRegion: data.Meeting.MediaRegion,
      MediaPlacement: data.Meeting.MediaPlacement,
      ExternalMeetingId: data.Meeting.ExternalMeetingId,
    },
  },
  {
    Attendee: {
      AttendeeId: data.Attendee.AttendeeId,
      JoinToken: data.Attendee.JoinToken,
      ExternalUserId: data.Attendee.ExternalUserId,
    },
  },
);

const logger = new ConsoleLogger("ConnectWebCall", LogLevel.WARN);
const devices = new DefaultDeviceController(logger);
const meeting = new DefaultMeetingSession(configuration, logger, devices);
const audioVideo = meeting.audioVideo;
```

The exact `ConnectionData` shape should be compiled against the installed
Connect and Chime SDK versions. The AI Lab constructs an equivalent normalized
meeting/attendee object because Connect's generated types and Chime's meeting
types are not identical.

## Start media only after observers are ready

Register observers before `start()` so early failure/start events are not lost.
Use a deadline and clean up on every failure path.

```ts
const audio = document.createElement("audio");
audio.autoplay = true;
audio.id = `connect-call-${response.ContactId}`;
document.body.appendChild(audio);

await audioVideo.bindAudioElement(audio);

const started = new Promise<void>((resolve, reject) => {
  const timer = window.setTimeout(() => {
    reject(new Error("media start timed out"));
  }, 15_000);

  audioVideo.addObserver({
    audioVideoDidStart: () => {
      window.clearTimeout(timer);
      resolve();
    },
    audioVideoDidStop: (status) => {
      window.clearTimeout(timer);
      reject(new Error(`media stopped: ${status.statusCode()}`));
    },
  });
});

try {
  const input = await navigator.mediaDevices.getUserMedia({ audio: true });
  await audioVideo.startAudioInput(input);
  audioVideo.start();
  await started;
} catch (error) {
  audioVideo.stop();
  audioVideo.unbindAudioElement();
  audio.remove();
  throw error;
}
```

For browser compatibility, use the exact Chime device APIs supported by the
installed version. Do not prompt for microphone permission until the customer
has taken an explicit action that starts a call.

## Presence and volume

The AI Lab observes the remote attendee and then subscribes to that attendee's
volume:

```ts
audioVideo.realtimeSubscribeToAttendeeIdPresence((attendeeId, present) => {
  if (!present || attendeeId === configuration.credentials?.attendeeId) return;

  audioVideo.realtimeSubscribeToVolumeIndicator(
    attendeeId,
    (_id, volume) => renderRemoteVolume(volume ?? 0),
  );
});
```

Volume callbacks are high-frequency UI data. Throttle rendering and unsubscribe
at teardown. Presence is not proof that the remote party is an agent; it is a
meeting attendee signal.

## Deterministic teardown

```ts
async function stopWebCall(meeting, audioElement, inputStream) {
  try {
    meeting.audioVideo.stop();
  } finally {
    for (const track of inputStream?.getTracks() ?? []) track.stop();
    try { meeting.audioVideo.unbindAudioElement(); } catch {}
    audioElement.remove();
  }
}
```

In serial test runs, wait for `audioVideoDidStop` or an explicit teardown timeout
before starting another call. Otherwise the next iteration can inherit devices,
observers, or meeting state from the previous run.

## Chime repositories: relevant but not Connect APIs

The Chime SDK repository implements generic meetings, media devices, audio/video,
screen share, presence, active speaker, data messages, transcription, Voice
Focus, background filters, uplink/downlink policies, reconnect, readiness checks,
and event ingestion. The React component library supplies generic controls,
providers, hooks, video grids, roster, and device UI.

Neither repository invokes `StartWebRTCContact` or implements Amazon Connect
routing. A Connect application must supply control-plane creation, authorization,
contact flow, and teardown semantics. Use the React component library only if a
full meeting UI is desired; the AI Lab uses the core SDK directly.

## Test matrix

At minimum verify:

- Chromium, Firefox, and Safari versions supported by the application.
- First-time, denied, dismissed, and revoked microphone permissions.
- Input device unplug/switch, default-device change, no devices, and Bluetooth.
- Output routing where `setSinkId` exists and fallback where it does not.
- Hidden/background tab, sleep/wake, network loss/recovery, VPN/proxy, and
  mid-call region failover for agent softphone.
- Standard desktop plus every claimed Citrix, DCV, Omnissa, or Azure VDI mode.
- Normal end, remote end, timeout, start failure, repeated calls, and teardown
  after an exception.
- Packet loss, latency, jitter, and restrictive firewall/TURN-only paths.

Passing a Chime unit test or constructing a peer connection is not proof of live
Connect audio. A production validation needs a real contact, audible bidirectional
media, correct contact termination, and post-call cleanup evidence.

