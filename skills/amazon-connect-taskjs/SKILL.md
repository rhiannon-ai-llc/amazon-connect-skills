---
name: amazon-connect-taskjs
description: Implement, migrate, or troubleshoot Amazon Connect agent-side Task contacts with amazon-connect-taskjs and Streams, including task creation, templates, references, scheduled delivery, updates, media-controller events, transfers, and expiry. Use for the legacy TaskJS runtime extension; not for task-template administration, contact-flow design, or general Connect Tasks APIs.
---

# Amazon Connect TaskJS

Use TaskJS as a narrow adapter over Streams. It patches global Streams prototypes,
so load order, version compatibility, callback handling, and cleanup are part of
the implementation.

## Read the relevant evidence

- Read [the chat, Tasks, and UI field guide](../../references/repositories/chat-tasks-ui-field-guide.md)
  for load order, create/update/template examples, reference types, and task
  session events.
- Read [the workspace runtime field guide](../../references/repositories/workspace-runtime-field-guide.md)
  for the underlying agent/contact/connection lifecycle.
- Read [version drift, gaps, and testing](../../references/repositories/version-drift-gaps-and-testing.md)
  before choosing TaskJS and Streams versions.
- Use the generated [AWS source map](references/source-map.md) for current Tasks,
  template, quota, and agent behavior. Repository evidence is frozen at
  `amazon-connect-taskjs@0385177a4e91` (`2.1.0`).

Use `$amazon-connect-api-automation` for server-side Task/template APIs and
`$amazon-connect-streams-ccp` for the general CCP.

## Establish compatibility and load order

1. Load/import Streams first so `connect.Agent` exists.
2. Load TaskJS once; it adds `createTask`, `getTaskTemplate`,
   `listTaskTemplates`, and `updateContact` to `connect.Agent.prototype`.
3. Record exact resolved versions. TaskJS v2 requires Streams v2.2 or later, but
   that lower bound is not proof every newer private/global change is compatible.
4. Put the global calls behind one typed application adapter. Do not scatter
   prototype-dependent calls throughout UI components.

Fail startup clearly if any required patched method is absent.

## Choose task creation mode

### Non-templated task

Require name and an agent/queue endpoint returned by `agent.getEndpoints`.
TaskJS generates a UUID idempotency token for this path. The repository notes
that non-templated references are more restricted; validate the current service
behavior rather than assuming every enum type is accepted.

### Templated task

Require `taskTemplateId`. Optionally provide an endpoint, which TaskJS converts
to a quick-connect ID. It recursively normalizes reference field casing before
the request. Validate fields/defaults/constraints from `getTaskTemplate` before
submit, and do not mutate the source form object in place because the legacy
normalizer changes key casing.

### Scheduled task

`scheduledTime` is epoch seconds. Validate it is sufficiently in the future,
display it in the user's time zone, and send the normalized UTC value. Do not
confuse scheduling with a local timer.

## References

TaskJS exposes `URL`, `EMAIL`, `NUMBER`, `STRING`, and `DATE`. Validate each by
type, length, and template constraint. Treat URL values as untrusted when later
rendered; permit approved schemes and reject ambiguous redirects. Do not put
credentials or unrestricted customer secrets into a reference.

## Callback adapter

Convert callback-style operations to one Promise boundary and preserve the
service error:

```js
function createTask(agent, task) {
  return new Promise((resolve, reject) => {
    agent.createTask(structuredClone(task), {
      success: resolve,
      failure: reject,
    });
  });
}
```

Prevent duplicate clicks while pending. After success, retain the returned
contact ID and reconcile it through Streams rather than assuming immediate
routing/visibility.

## Template inventory and update

- `listTaskTemplates({ status, maxResults })` returns instance templates through
  the agent runtime. Do not assume one call is a full administrative inventory;
  follow the returned shape/version's pagination behavior.
- `getTaskTemplate({ id, version })` returns fields, defaults, and constraints.
- `updateContact({ contactId, name, description, references })` updates a task
  created from a template. It is not arbitrary contact update or template CRUD.

Use IDs and versions, not names, as stable selection keys.

## Task session lifecycle

Obtain the Task session from the Task connection's media controller. Handle:

```text
connection established/broken
transfer initiated/succeeded/failed
task expiring/expired
generic incoming message
```

Task expiry warning occurs before expiry but is not a guaranteed scheduling
mechanism. Render both warning and final expiry, deduplicate by event ID/contact,
and reconcile current contact state after reconnect. Call `taskSession.cleanUp()`
when the contact/UI is removed.

## Boundaries and security

- TaskJS is agent runtime code; it does not create/administer task templates or
  configure routing, flows, queues, or security profiles.
- Gate creation/update/transfer on current agent/contact state and permissions.
- Treat endpoint, template, and contact IDs from the current instance as opaque;
  never construct them from labels.
- Log operation, contact/template ID where allowed, request outcome, and timing.
  Omit descriptions, reference values, customer content, and tokens.
- A task creation callback succeeding does not prove delivery to the intended
  agent/queue. Verify the routed contact when behavior matters.

## Validation and deliverables

Test load order, duplicate library load, version pair, non-templated and
templated creation, endpoint/quick-connect conversion, validation and casing,
scheduled time, update failure, duplicate submission, reconnect, transfer event
order, expiry, cleanup, and permission denial.

Return the adapter, exact versions/load order, validated task models, callback
to Promise/error mapping, UI pending/error state, event cleanup, required
permissions/routing assumptions, and static plus live sandbox evidence.
