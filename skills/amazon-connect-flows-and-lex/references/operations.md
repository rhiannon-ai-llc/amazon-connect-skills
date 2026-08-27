# Flows, attributes, Lambda, and Lex operations

The flow designer is a programming environment with versioned artifacts, typed integration contracts, and channel-dependent behavior. This playbook focuses on those boundaries.

## Flow engineering

### Design record

Before opening the designer, define:

~~~yaml
flow:
  type: inbound
  entry_resources: [voice-number, sms-number, chat-api]
  supported_channels: [VOICE, CHAT]
  terminal_outcomes:
    - routed
    - self_service_complete
    - graceful_disconnect
    - safe_error
  external_dependencies:
    - name: lookup-customer
      kind: lambda
      mode: synchronous
      timeout_seconds: 5
  attributes:
    input: [CustomerEndpoint.Address]
    created: [customerTier, lookupStatus]
  logging:
    pii_allowed: false
    correlation_attribute: traceId
~~~

Map initiation method and flow type. Default inbound, customer queue, whisper, hold, transfer, outbound, disconnect, and agent-UI flows have different lifecycle positions.

### Build and publish discipline

1. Name blocks by business outcome, not only block type.
2. Add notes for assumptions, attribute contracts, and failure policy.
3. Use modules for stable reusable behavior with explicit inputs/outputs.
4. Give every integration, transfer, media, and attribute-dependent action an error path.
5. Enable flow logs without logging secrets or unnecessary customer data.
6. Validate, save as draft, export, and simulation-test.
7. Publish a new version; do not overwrite the evidence for the current version.
8. Associate only after canary validation.
9. Retain the prior tested version and association map for rollback.

Import/export is a transport mechanism, not environment configuration management. Resolve ARNs, IDs, prompts, queues, Lex aliases, Lambda functions, and Regions explicitly.

Sources: [create flows](../../../references/aws-docs/administrator-guide/pages/0280-create-flows.md), [default flows](../../../references/aws-docs/administrator-guide/pages/0283-default-flows.md), [flow initiation/type](../../../references/aws-docs/administrator-guide/pages/0378-contact-initiation-methods-and-flow-types.md), [modules](../../../references/aws-docs/administrator-guide/pages/0384-flow-modules.md), [import/export](../../../references/aws-docs/administrator-guide/pages/0405-import-and-export-flows-between-flow-designers.md), [logs](../../../references/aws-docs/administrator-guide/pages/0375-generate-logs-for-published-flows.md), [rollback](../../../references/aws-docs/administrator-guide/pages/0376-roll-back-a-flow.md), [best practices](../../../references/aws-docs/administrator-guide/pages/0377-best-practices-for-flows.md).

## Attributes and Lambda

### Namespace discipline

Common references:

~~~text
$.Attributes.customerTier
$.CustomerEndpoint.Address
$.SystemEndpoint.Address
$.External.lookupStatus
$.Lex.IntentName
$.Lex.Slots.accountType
$.Views.ViewResultData
~~~

Keys with spaces, punctuation, or other special characters need bracket/single-quote notation, for example:

~~~text
$.External['customer-tier']
$.Attributes['Case Number']
~~~

Prefer simple, stable attribute names. Document producer, namespace, lifetime, sensitivity, possible absence, and allowed values.

<code>$.External</code> is ephemeral: every subsequent Lambda invocation replaces it. Copy values that must survive:

~~~text
Invoke Lambda: lookup-customer
  -> success
     Set contact attributes:
       customerTier = $.External.customerTier
       lookupStatus = $.External.status
  -> error
     Set contact attributes:
       lookupStatus = unavailable
~~~

Contact attributes are strings. Return strings when using STRING_MAP:

~~~javascript
export const handler = async (event) => {
  const address = event.Details.ContactData.CustomerEndpoint?.Address ?? "";
  const found = address.endsWith("0100");
  return {
    found: String(found),
    customerTier: found ? "gold" : "unknown",
    attempts: "1"
  };
};
~~~

Do not return raw Boolean or numeric values and then expect string comparison to behave consistently.

### Lambda invocation modes

Synchronous:

- timeout up to 8 seconds;
- flow waits for the result;
- appropriate for a bounded lookup required for the next branch.

Asynchronous:

- timeout up to 60 seconds;
- request ID available at <code>$.LambdaInvocation.InvocationId</code>;
- follow with Wait and Load Lambda Result;
- appropriate when the flow can do other work or tolerate delayed completion.

Connect can retry throttles, 500 responses, and some errors up to three times within the configured timeout, then takes Error. Make Lambda side effects idempotent.

Choose response validation:

| Mode | Use | Constraint |
|---|---|---|
| STRING_MAP | simple branch values | flat string keys/values |
| JSON | nested structures | access with exact JSONPath and handle missing/type variance |

Never rely on the error branch as a generic retry loop. Define timeout, retry ownership, idempotency key, and customer fallback.

Sources: [Lambda block](../../../references/aws-docs/administrator-guide/pages/0335-aws-lambda-function.md), [grant Lambda access](../../../references/aws-docs/administrator-guide/pages/0423-invoke-lambda-functions.md), [attribute references](../../../references/aws-docs/administrator-guide/pages/0443-list-of-attributes-and-their-jsonpath-references.md), [attribute notation](../../../references/aws-docs/administrator-guide/pages/0444-how-to-reference-contact-attributes.md), [persist Lambda values](../../../references/aws-docs/administrator-guide/pages/0452-store-a-value-from-a-lambda-functions-as-a-contact-attribute-in-connect-customer.md).

## Lex integration

### Contract

Capture:

- Lex V2 bot ID, version, alias, locale, and Region;
- Connect instance association;
- channel support and input mode;
- intents, slots, slot types, prompts, confirmation, and fulfillment;
- Lambda code hook and timeout behavior;
- fallback, no-input, no-match, and error limits;
- attributes/session attributes passed in/out;
- privacy/redaction for captured values;
- bot-to-agent transfer context.

Use an immutable bot version behind a named alias. Promote the alias only after bot and Connect flow tests pass; preserve the prior version for rollback.

Get customer input uses Lex for conversational collection. Do not assume voice behavior carries to chat. Verify the locale and supported channel matrix.

Example branching contract:

~~~text
Get customer input (Lex alias SupportProd)
  intent = ResetPassword
    -> validate authenticated customer
    -> invoke reset workflow
  intent = CheckOrder
    -> require orderId slot
    -> Lambda lookup
  fallback / max attempts
    -> copy transcript-safe context
    -> Set working queue
    -> Transfer to queue
  error
    -> apology
    -> safe assistance queue
~~~

Never expose authentication secrets in Lex session attributes, contact attributes, or flow logs. For secure data entry, use the documented secure patterns rather than DTMF captured into ordinary attributes.

Sources: [bot architecture](../../../references/aws-docs/administrator-guide/pages/0406-create-conversational-ai-bots.md), [create a bot](../../../references/aws-docs/administrator-guide/pages/0408-create-a-bot.md), [add an Amazon Lex bot](../../../references/aws-docs/administrator-guide/pages/0420-add-an-amazon-lex-bot.md), [Get customer input](../../../references/aws-docs/administrator-guide/pages/0331-get-customer-input.md), [secure agent-assisted input](../../../references/aws-docs/administrator-guide/pages/0307-sample-secure-customer-data-entry-input-in-a-call-with-a-contact-center-agent.md).

## Channel support and failure design

Read the block support matrix before sharing flows across channels. Important snapshot examples:

- Authenticate Customer is chat-only.
- Get customer input supports voice and supports chat only with Lex; it is not a task/email input mechanism.
- Play prompt has no customer-visible effect on task/email but can take Success.
- Wait is unavailable for voice and available for chat, task, and email.
- Show view is supported for chat/email agent-UI use; voice takes Error.
- Start/stop media streaming is voice-only.
- Lambda is available across voice, chat, task, and email.

This means a Success branch does not prove a message was delivered. Build a channel matrix:

| Block/outcome | Voice | Chat/SMS | Task | Email | Fallback |
|---|---|---|---|---|---|
| collect free-form intent | Lex/DTMF | Lex | no | no | route/manual |
| send customer message | prompt | message | channel-specific | message | log + safe route |
| wait | redesign | supported | supported | supported | channel branch |
| agent guide | error in voice leg | supported UI pattern | validate | supported UI pattern | alternate workspace |
| media stream | supported | no | no | no | omit |

Sources: [block definitions](../../../references/aws-docs/administrator-guide/pages/0309-flow-block-definitions.md), [channel matrix](../../../references/aws-docs/administrator-guide/pages/0310-supported-channels-for-flow-blocks-in-connect-customer.md).

### Required failure branches

At minimum:

- Lambda: timeout, throttle/error, malformed response, missing key;
- Lex: no input, no match, fallback, fulfillment error, locale mismatch;
- queue: no working queue, full, no staffing, closed;
- transfer: capacity, invalid destination, no answer, external failure;
- attribute: absent, empty, unexpected value, unsafe value;
- media/storage: stream/recording error;
- Show view: unsupported channel, timeout, invalid action/output;
- module: unhandled return or invalid input.

Error branches should set a low-cardinality diagnostic attribute, avoid exposing internal details to the customer, and converge on a safe customer outcome.

## Review checklist

- Flow type and initiation method correct.
- Every channel validated against the block matrix.
- No dead ends, unintended loops, or unlimited retries.
- Queue is explicitly set before queue-dependent blocks.
- Attributes are strings, documented, and copied out of <code>$.External</code> when needed.
- Lambda timeouts fit 8-second synchronous or 60-second asynchronous limits.
- External side effects are idempotent.
- Lex alias/version/locale are explicit.
- Sensitive values excluded from logs, transcripts, and ordinary attributes.
- Recording/redaction/consent behavior matches policy.
- Draft exported; test passes; new version published; associations can roll back.
