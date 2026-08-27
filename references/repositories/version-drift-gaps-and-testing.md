# Version drift, overlap, gaps, and validation

Repository examples are not a single version-locked product. Resolve the
compatibility graph before composing them.

## Snapshot drift

| Consumer | Declared dependency or assumption | Nearby source snapshot | Consequence |
|---|---|---|---|
| Streams `2.29.0` | `@amazon-connect/*` around `1.0.12` | AmazonConnectSDK `1.0.14` | Newer client methods/types may not be available through the installed Streams bridge |
| Streams and AI Lab | Chime around `3.29` in their dependency ranges | Chime JS `3.33.0` | Compile and exercise meeting/device lifecycle against the chosen version |
| Chat Interface `1.0.0` | ChatJS `^3.0.3` | ChatJS `5.1.1` | Do not assume the old React widget is source-compatible with every v5 behavior |
| TaskJS `2.1.0` | Streams `2.2+` and prototype patching | Streams `2.29.0` | Load order and private/global API changes need a browser integration test |
| Message streaming sample | CDK v1, SDK v2, Node.js 14 | Current plugin guidance | Rebuild rather than dependency-bumping in place without design review |
| Customer Profiles `1.0.1` | Legacy agent-app iframe and cookies | Modern workspace SDK | Prefer modern provider/origin model where the required API exists |

Record exact resolved package versions and lockfile state in every generated
example. Avoid CDN imports with floating tags for production.

## Overlap that is intentional

### Streams versus modern SDK

Streams is the embedded CCP and legacy runtime object model. The modern SDK is a
typed provider/client model for Agent Workspace and can bridge from Streams. Do
not migrate by replacing method names mechanically; app lifecycle, event
subscriptions, callback versus Promise semantics, and trust context differ.

### ChatJS versus direct Participant SDK

ChatJS adds WebSocket lifecycle, reconnection, transcripts, events, attachment
state, receipts, metrics, and customer/agent session distinctions. The AI Lab's
direct AWS SDK v3 Participant code is deliberately small and deterministic for a
test harness. Use ChatJS for a user-facing chat unless there is a measured reason
to own those behaviors.

### Connect RTC versus Chime

Connect RTC is agent softphone signaling/media controlled by Streams. Chime is
the customer meeting media returned by `StartWebRTCContact`. They are not two
interchangeable implementations of the same token protocol.

### Chat Interface versus hosted widget

Chat Interface is a customizable legacy React UI. The hosted communications
widget is an Amazon-hosted experience configured in Connect. Choose based on the
required customization, accessibility/security ownership, and update model.

## Confirmed implementation gaps

Repository search found no executable coverage for:

| Gap | Misleading nearby match |
|---|---|
| Cases | `connectcases` generated service metadata in Streams |
| Outbound campaigns control plane | preview-campaign runtime methods; `connectcampaigns` metadata |
| Full administration | runtime queue/quick-connect reads and one AI Lab test-flow setup |
| Connect analytics APIs | SDK/RTC internal metrics and AI trace visualizations |
| Real-time Contact Lens | permission registry string only |
| CTR/agent Kinesis, EventBridge, data lake | SNS chat message streaming example |
| Complete Customer Profiles | six legacy agent-app methods |
| Complete Q lifecycle | runtime AI messages and selected list/get trace APIs |
| Full Connect IaC | focused OIDC stack, older digital bridge stack, imperative flow setup |
| Connect emulator | mocks and live tests only |
| Production OTEL/CloudWatch observability | internal logs/metrics and lab UI only |

Use the plugin's documentation-driven skills for these gaps. Do not manufacture
repository citations for functionality the sources do not contain.

## Security debt by source

### Modern SDK

Strongest local cross-frame design: origin, source, and provider identity checks,
plus payload omission for downstream request/response logs. Its generic
`sanitize-data.ts` deep clones data; the name alone is not proof of secret
redaction.

### Chat Interface

The legacy global `message` listener does not validate origin/source and inspects
the wrong layer of the `MessageEvent`. Replace it. Continue to sanitize rendered
Markdown/HTML and URLs.

### Customer Profiles

The hidden-iframe bridge relies on embedding assumptions and does not apply the
new SDK's exact origin/source checks. It is a partial legacy API.

### Message streaming

Bearer participant credentials are stored in DynamoDB; debug paths can print
parameters; CORS is wildcard; webhook digest comparison is not constant-time;
the table expiry attribute is inconsistent; encryption/DLQ/idempotency/cleanup
are incomplete. Treat this as a migration input, not deployment-ready code.

### AI Lab

The browser holds temporary AWS credentials. The design correctly uses PKCE and
temporary roles, but a production derivative needs strict permission sets, CSP,
deployed redirect handling, credential expiry/logout, and careful transcript/
prompt export controls. IAM simulation is advisory, not a live authorization
proof.

## Test toolchains found

| Repository | Test/validation stack |
|---|---|
| AmazonConnectSDK | Nx, Jest, TypeScript, ESLint; extensive provider/client unit tests |
| AI Agents Lab | Vitest, jsdom, fast-check, Playwright browser demo, Jest/CDK assertions |
| Streams | Jest, Mocha, NYC; conduit, API, media integration fixtures |
| ChatJS | Jest; controller/client/session/WebSocket and attachment tests |
| Chat Interface | Jest/React tests and bundle/local integration assets |
| TaskJS | Jest; agent API and task-session tests |
| Connect RTC | Mocha/NYC and integration/demo tooling |
| Chime SDK JS | Mocha/NYC plus browser integration suites |
| Chime React components | Jest, snapshots, Storybook |
| Message streaming | one focused CDK assertion area; limited application behavior testing |
| Customer Profiles | Jest around client/comms behavior |

No tests were executed during the repository census. The revisions were read as
evidence; a generated implementation must run the tests appropriate to its own
dependency versions.

## Validation ladder

Use the smallest level that proves the claim, and report the level explicitly:

1. **Static:** package resolution, format, lint, types, IaC synthesis, policy
   validation.
2. **Unit:** parser, mapping, lifecycle reducer, retry/idempotency, origin checks,
   attachment state, webhook verification.
3. **Browser integration:** iframe/provider handshake, popup auth, WebSocket,
   media permission/device changes, cleanup, accessibility.
4. **AWS sandbox:** real StartChat/Participant, routed agent contact, StartWebRTC
   with audible media, Lex/Q test path, Contact Lens delivery, evaluation.
5. **Failure injection:** token expiry, throttling, duplicated/out-of-order event,
   network interruption, region failover, partial IaC/custom-resource failure.
6. **Production canary:** explicitly authorized, bounded, monitored, and cleaned
   up; never inferred from sandbox success.

## Suggested compatibility test matrix

```text
Streams version x modern SDK bridge version
Streams version x TaskJS version x load order
Streams version x ChatJS version for agent chat
Connect API generated types x Chime SDK version
browser/OS x microphone permission x device switch x VDI strategy
ChatJS version x Chat Interface bundle
Node runtime x AWS SDK v3 x CDK v2 for Lambdas/custom resources
primary/secondary region x contact region x ICE credential source
```

For each matrix cell record build result, bootstrap result, runtime event order,
cleanup, and a customer-visible outcome. A successful import is not runtime
compatibility.

## Migration priorities

1. Replace unsupported Node/CDK/SDK versions in message streaming while retaining
   tests for event order and payload mapping.
2. Put legacy global/prototype libraries behind typed adapters.
3. Add exact origin/source/schema validation to every custom iframe bridge.
4. Encrypt and expire Participant credentials; add deduplication and contact-end
   cleanup.
5. Consolidate package versions for Streams, workspace SDK, ChatJS, TaskJS, and
   Chime; pin them in a lockfile.
6. Add live smoke tests for chat, agent contact handling, media, Q spans, and
   evaluation without logging customer content.
7. Build missing control-plane, analytics, event-streaming, and observability
   functionality from current AWS service models and the bundled guide corpus.

