# CustomerProfilesJS agent application client

CustomerProfilesJS is a browser client for an authenticated Amazon Connect agent
application. It is not a general Customer Profiles SDK and must not be used in a
Lambda, batch job, or unauthenticated customer-facing page. This reference is
derived from repository snapshot `amazon-connect-customer-profiles@afc641f2d68a`
(package 1.0.1, 2023-05-15); verify the installed package and current Connect
behavior before production use. The bundled
[repository census](../../../references/repositories/README.md) records that age
and its six-operation boundary.

## Execution plane and initialization order

The client reuses the signed-in agent's Connect session. It depends on Connect
Streams and the CCP:

1. allowlist the exact application origin in the Connect instance;
2. grant the agent's Connect security profile only the Customer Profiles actions
   required by the UI;
3. load Connect Streams before CustomerProfilesJS;
4. call `connect.core.initCCP` and complete agent sign-in; then
5. construct `new connect.CustomerProfilesClient(instanceUrl)`.

```html
<script src="/vendor/connect-streams-min.js"></script>
<script src="/vendor/amazon-connect-customer-profiles-min.js"></script>
<div id="ccp" style="width: 400px; height: 640px"></div>
<script>
  const instanceUrl = "https://example.my.connect.aws";
  connect.core.initCCP(document.getElementById("ccp"), {
    ccpUrl: `${instanceUrl}/ccp-v2/`,
    loginPopup: true,
    softphone: { allowFramedSoftphone: true }
  });

  // Construct only after Streams/CCP initialization and authenticated readiness.
  const profiles = new connect.CustomerProfilesClient(instanceUrl);
</script>
```

Do not embed AWS access keys or call the signed service API directly from this
client. Server workloads use `@aws-sdk/client-customer-profiles` under an IAM role.
The agent client's authority is the agent session and Connect security profile.

## Supported operation boundary

The frozen implementation exposes exactly:

- `searchProfiles`
- `createProfile`
- `updateProfile`
- `addProfileKey`
- `listProfileObjects`
- `listAccountIntegrations`

It does not administer domains, mappings, imports/exports, identity resolution,
calculated attributes, segments, or arbitrary new service operations. A permission
or current API existing elsewhere is not proof the legacy client implements it.

```js
async function findOrCreateForAgent(profiles, domain, customerId) {
  const found = await profiles.searchProfiles({
    DomainName: domain,
    KeyName: "CustomerId",
    Values: [customerId]
  });

  const items = found.data?.Items ?? [];
  if (items.length > 1) throw new Error("Ambiguous CustomerId; agent must resolve identity");
  if (items.length === 1) return items[0];

  // UI double-clicks/reloads can duplicate CreateProfile because this operation
  // has no service client token. Send a stable UI operation ID to a trusted
  // application ledger/backend, or disable and serialize the command locally
  // while reconciling failures by a stable business key.
  const created = await profiles.createProfile({
    DomainName: domain,
    FirstName: "Ada",
    LastName: "Lovelace"
  });
  const profileId = created.data.ProfileId;

  await profiles.addProfileKey({
    DomainName: domain,
    ProfileId: profileId,
    KeyName: "CustomerId",
    Values: [customerId]
  });
  return { ProfileId: profileId };
}
```

`searchProfiles` returns a set, not a unique identity guarantee. Treat zero, one,
and many results separately. A search-then-create sequence still races across tabs
or agents; robust create idempotency belongs in a trusted ledger/backend or an
object-ingestion design with a `UNIQUE` key.

Other calls use the service-shaped payload:

```js
await profiles.updateProfile({
  DomainName: domain,
  ProfileId: profileId,
  MobilePhoneNumber: "+12065550123"
});

const contacts = await profiles.listProfileObjects({
  DomainName: domain,
  ProfileId: profileId,
  ObjectTypeName: "CTR",
  MaxResults: 10
});
```

Paginate when the response carries a continuation token. Never render raw object
HTML; treat all profile/object values and external URLs as untrusted customer data.

## Transport model

The source has two transports:

```text
inside Connect origin
  -> DirectApiCommunication
  -> Connect-provided fetch with CCP-managed credentials

external allowlisted agent-app origin
  -> hidden customer-profiles iframe on Connect origin
  -> MessageChannel/postMessage
  -> DirectApiCommunication inside iframe
```

Requests target `AgentAppService.CustomerProfiles.{method}` with JSON. The hidden
widget is initialized through `connect.agentApp.initApp`. A call before the frame
is ready rejects with a client-not-ready response. A target-origin postMessage
error commonly means the agent is not signed in or the hidden widget did not load.

Because the dependency is old and crosses origins, perform an explicit security
review against the pinned source before adoption: exact allowed origins, CSP,
frame/connect sources, message source/origin checks, dependency integrity, logout
and session expiry, and behavior with more than one CCP. Do not broaden Connect's
application allowlist to wildcards to make the widget work.

## Promise and error contract

All methods return a promise shaped like:

```json
{
  "status": 200,
  "statusText": "OK",
  "data": {"ProfileId":"profile-id"}
}
```

The frozen client resolves only status 200 and rejects other statuses. Therefore:

- wrap every call in `try/catch` and classify 401/403, throttling, validation,
  conflict/ambiguity, and transient failures;
- do not assume every successful modern REST operation returns exactly 200 without
  checking the pinned library's behavior;
- retry only safe reads automatically; writes need a stable operation ledger or
  reconciliation to avoid duplicates;
- cancel or ignore stale responses after the active contact/profile changes;
- show a re-authentication path for expired CCP sessions without logging tokens or
  whole error bodies.

```js
async function safeSearch(profiles, request, signal) {
  try {
    const response = await profiles.searchProfiles(request);
    if (signal.aborted) return { kind: "stale" };
    return { kind: "ok", items: response.data?.Items ?? [] };
  } catch (error) {
    const status = Number(error?.status ?? 0);
    if (status === 401 || status === 403) return { kind: "reauth-or-denied" };
    if (status === 429 || status >= 500) return { kind: "retryable" };
    return { kind: "invalid", status };
  }
}
```

The client has no native `AbortSignal` contract; the example suppresses stale UI
application, not the network call. Bind results to current contact/profile IDs so
late responses cannot overwrite a newly selected customer's UI.

## Security and observability checklist

- Exact HTTPS instance URL and exact allowlisted application origin.
- Streams and CustomerProfilesJS versions pinned and integrity-reviewed.
- Agent security profiles separated into view, create, and edit needs.
- No AWS credentials, CCP tokens, bearer headers, profile PII, or response bodies
  in browser logs/telemetry.
- CSP and frame/connect source policies limited to intended Connect endpoints.
- UI output encoded; external references allowlisted and opened safely.
- Metrics for initialization time/failure, API method/status/latency, ambiguity,
  stale-response suppression, and re-authentication without customer identifiers.
- Browser test for sign-in, sign-out/expiry, hidden widget readiness, denied agent,
  multiple results, double submit, throttling, and active-contact switch.
- Server/API readback or agent workspace confirmation after writes; promise resolve
  alone is not end-to-end verification.

## Authoritative local pages

- [Agent workspace access and embedding](../../../references/aws-docs/administrator-guide/pages/0778-access-customer-profiles-in-the-agent-workspace.md)
- [Agent permissions](../../../references/aws-docs/administrator-guide/pages/0781-update-customer-profiles-permissions-for-agents.md)
- [Customer Profiles API and client recommendation](../../../references/aws-docs/administrator-guide/pages/0922-use-the-connect-customer-customer-profiles-api.md)
