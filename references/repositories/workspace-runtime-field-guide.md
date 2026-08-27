# Workspace runtime field guide

This guide separates the legacy/public Streams surface from the modular Agent
Workspace SDK. Both operate inside an authenticated agent experience; neither is
a substitute for AWS SDK management APIs.

Source snapshots:

- `amazon-connect-streams@1ce043822168`, package `2.29.0`.
- `AmazonConnectSDK@f6f3f1516e17`, packages `1.0.14`.

## Choose the integration surface

Use Streams when embedding the CCP, reacting to agent/contact objects, or
maintaining an existing custom CCP. Use the modern SDK when building an Agent
Workspace app, managing app lifecycle/scope, or using its typed contact, voice,
email, file, template, quick-response, or AI-agent clients.

Streams can provide configuration to modern clients through
`connect.core.getSDKClientConfig()`, but new SDK clients should otherwise receive
the provider supplied by `AmazonConnectApp` or `AmazonConnectService`.

## Minimal embedded CCP

The hosting origin must be approved for the Connect instance. Keep the iframe
mounted for the whole agent session; removing it can terminate authentication
and media state.

```html
<div id="ccp" style="height: 720px"></div>
<script type="module">
  import "amazon-connect-streams";

  const ccp = document.getElementById("ccp");
  connect.core.initCCP(ccp, {
    ccpUrl: "https://example.my.connect.aws/ccp-v2/",
    loginPopup: true,
    loginPopupAutoClose: true,
    softphone: {
      allowFramedSoftphone: true,
      disableRingtone: false,
    },
    pageOptions: {
      enableAudioDeviceSettings: true,
      enablePhoneTypeSettings: true,
    },
  });

  connect.agent((agent) => {
    console.info("agent", agent.getName(), agent.getState().name);
    const stateSub = agent.onStateChange((change) => {
      console.info("agent-state", change.newState, change.oldState);
    });
    window.addEventListener("pagehide", () => stateSub.unsubscribe(), {
      once: true,
    });
  });

  connect.contact((contact) => {
    const id = contact.getContactId();
    const incoming = contact.onIncoming(() => console.info("incoming", id));
    const connected = contact.onConnected(() => console.info("connected", id));
    const ended = contact.onEnded(() => console.info("ended", id));

    // Invoke only in response to an authorized agent action.
    document.querySelector("#accept")?.addEventListener("click", () => {
      contact.accept({
        success: () => console.info("accepted", id),
        failure: (error) => console.error("accept failed", id, error),
      });
    }, { once: true });

    contact.onDestroy(() => {
      incoming.unsubscribe();
      connected.unsubscribe();
      ended.unsubscribe();
    });
  });
</script>
```

Source evidence: `amazon-connect-streams@1ce043822168/README.md`,
`Documentation.md`, and `src/api.js`.

`connect.contact()` fires for contacts already present at initialization as well
as newly arriving contacts. Make rendering idempotent by contact ID. Contact
subscriptions are cleaned when the contact disappears, but explicit cleanup is
still useful for application-owned handlers.

## Streams runtime inventory

`src/api.js` implements the following, not merely declarations:

- Agent identity, state, configuration, contacts, endpoints/quick connects,
  extension/softphone setting, routing profile, queues, outbound contact.
- Contact lifecycle, attributes, queue, initial contact, accept/reject,
  complete/clear/destroy, add/transfer participant, conference, monitor, barge,
  pause/resume, and preview-campaign engagement.
- `VoiceConnection`, `ChatConnection`, `TaskConnection`, and `EmailConnection`.
- Voice ID enrollment/authentication/fraud/opt-out/update/delete flows.
- Session-expiration warnings, quick responses, internal logs, and media metrics.

Do not infer control-plane support from the bundled AWS service metadata in
`src/aws-client.js`. For example, `connectcases` and `connectcampaigns` names do
not create Cases or Campaigns APIs.

## Agent state change with explicit selection

Streams uses callback-style mutations. Match the state object returned by the
current agent rather than constructing an ARN or assuming a globally unique
name.

```js
connect.agent((agent) => {
  const available = agent
    .getAgentStates()
    .find((state) => state.name === "Available");

  if (!available) throw new Error("Available state is not assigned");

  agent.setState(available, {
    success: () => console.info("agent is Available"),
    failure: (error) => console.error("state change failed", error),
  });
});
```

Names are instance configuration, so make the desired name configurable and
show available choices when it is absent.

## Global resiliency behavior

`src/global-resiliency.js` creates primary and secondary CCP iframes, proxies an
active conduit, updates the active region for ChatJS and RTC, and preserves the
top-level event bus. On switch it clears softphone sessions because an ending
snapshot is not guaranteed to arrive before failover.

Important consequences:

- Initialize global resiliency through its dedicated API and provide both CCP
  URLs; do not create two unrelated Streams instances.
- Treat failover detected, pending, and completed as distinct UI/telemetry states.
- Never assume a media session survives a region change. Reconcile contact and
  participant state after completion.
- Keep event handlers idempotent because snapshots can be replayed after the
  active conduit changes.
- This repository notes that the global-resiliency path currently forces the
  legacy authentication flow. Verify this constraint against the installed
  Streams version.

## Agent Workspace app lifecycle

The modern SDK's `AmazonConnectApp.init` owns provider creation and cross-frame
registration. `onCreate` is required and returns `Promise<void>`.

```ts
import { AmazonConnectApp } from "@amazon-connect/app";
import { AgentClient, ContactClient } from "@amazon-connect/contact";

const handlers = new Map<string, (event: unknown) => void>();

const { provider } = AmazonConnectApp.init({
  workspace: { connectionTimeout: 8_000 },
  onCreate: async ({ context }) => {
    const agent = new AgentClient(context.provider);
    const contacts = new ContactClient(context.provider);

    console.info("app-context", {
      instanceId: context.instanceId,
      region: context.region,
      scope: context.scope,
      launchedBy: context.launchedBy,
    });

    const onIncoming = ({ contactId }: { contactId: string }) => {
      console.info("incoming", contactId);
    };
    handlers.set(context.instanceId, onIncoming);
    contacts.onIncoming(onIncoming);

    console.info("agent", await agent.getName());
  },
  onDestroy: async ({ context }) => {
    const handler = handlers.get(context.instanceId);
    if (handler) {
      new ContactClient(context.provider).offIncoming(handler);
      handlers.delete(context.instanceId);
    }
  },
});

// Reuse this provider for clients created outside lifecycle handlers.
const agent = new AgentClient(provider);
```

Compile against the installed types: event payload shapes evolve. The invariant
is to pair every `on*` with its matching `off*` using the same handler function
and optional contact ID.

## Typed runtime clients

### Agent and contact

`contact/src/agent-client.ts` provides:

```text
getARN, getName, getRoutingProfile, getChannelConcurrency, getExtension
getNetworkConnectionStatus, setAvailabilityState, setAvailabilityStateByName
setOffline, listAvailabilityStates, listQuickConnects
getDefaultOutboundQueue, getRoutingProfileQueues
listSecurityProfilePermissions and state/routing/network/channel events
```

`contact/src/contact-client.ts` provides:

```text
getAttributes/getAttribute, getInitialContactId, getStateDuration, getQueue
getChannelType, addParticipant, transfer, accept, reject, disconnectSelf, clear
isAutoAcceptEnabled, preview-mode/configuration/engagement
getContactRegion, getInstanceDetails, list/get/disconnect participants
getContact, listContacts and lifecycle/participant events
```

Example contact-scoped workflow:

```ts
const contacts = new ContactClient(provider);

const onIncoming = async ({ contactId }: { contactId: string }) => {
  const [channel, queue, autoAccept] = await Promise.all([
    contacts.getChannelType(contactId),
    contacts.getQueue(contactId),
    contacts.isAutoAcceptEnabled(contactId),
  ]);
  renderOffer({ contactId, channel, queue, autoAccept });
};

contacts.onIncoming(onIncoming);
```

### Voice

`voice/src/voice-client.ts` implements dialable-number/country discovery,
outbound-call permission and creation, voice-enhancement path/mode, conference,
self/participant hold-resume, and hold/can-resume queries.

```ts
import { VoiceClient } from "@amazon-connect/voice";

const voice = new VoiceClient(provider);
if (!(await voice.getOutboundCallPermission())) {
  throw new Error("Agent is not permitted to place outbound calls");
}
const queue = await new AgentClient(provider).getDefaultOutboundQueue();
await voice.createOutboundCall("+12065550100", {
  queueARN: queue.queueARN,
});
```

### Email, files, templates, and quick responses

- `email/src/email-client.ts`: email data, draft, thread, send, From addresses,
  inbound/outbound events.
- `file/src/file-client.ts`: metadata, start/complete upload, URL, delete.
- `message-template/src/message-template-client.ts`: enabled check, search,
  content retrieval.
- `quick-responses/src/quick-responses-client.ts`: enabled check and search.

File upload is a state machine. Never treat `startUpload` as completion; upload
to the returned URL with all returned headers, then invoke completion.

### AI agents

`ai-agents/src/ai-agents-client.ts` checks availability/contact readiness, sends
and lists messages, obtains cited knowledge content, and subscribes to message
and status updates. It is a runtime Agent Workspace interface, not Q control-plane
CRUD.

## Interceptors

`contact-ui/src/contact-interceptor-service.ts` provides typed interceptors for
quick connect, outbound dialer, and clearing a contact. A disposition gate:

```ts
import { ContactInterceptorService } from "@amazon-connect/contact-ui";

const interceptors = new ContactInterceptorService(provider);
await interceptors.addClearContactInterceptor(async ({ contactId }) => ({
  continue: await dispositionStore.hasDisposition(contactId),
}));
```

Interceptors must be fast, deterministic, and fail to a deliberate policy. A
network timeout should not silently trap an agent forever. Report why an action
was blocked and provide a recovery path.

## Troubleshooting sequence

1. Decide whether the failure is CCP bootstrap, workspace provider registration,
   a runtime route, control-plane IAM, Participant, or media.
2. Record instance alias/ID, region, app instance ID, provider ID, contact ID,
   channel, lifecycle stage, and package versions without logging credentials.
3. For Streams, verify approved origin, exact CCP URL, login popup behavior,
   iframe survival, and ACK/authorization events.
4. For modern SDK, verify `onCreate` completed, the client received the matching
   provider, the app is in the required contact scope, and the permission exists.
5. Pair subscriptions with cleanup and reproduce with one contact; duplicated
   handlers often look like duplicated contacts or repeated mutations.
6. For media failures, move to the RTC/Chime guide rather than retrying contact
   mutations.
