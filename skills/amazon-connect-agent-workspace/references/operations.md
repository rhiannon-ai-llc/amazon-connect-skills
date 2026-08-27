# Agent workspace operations

Workspaces combine layout, assignment, permissions, data, and embedded applications. Diagnose each layer separately.

## Workspace administration

### Assignment model

~~~text
Connect user
  -> workspace assignment (which workspace/layout)
  -> security profiles (which Connect actions/data)
  -> third-party app permission (which app is visible)
  -> iframe/browser permission (what app can do in browser)
  -> app identity/authorization (what app backend allows)
~~~

One successful layer does not imply another. A workspace page can render while its Cases, Customer Profiles, queue, or app request fails due to security profile.

Snapshot behavior:

- up to 17 custom pages per instance;
- visibility can be all users, assigned users, or no users;
- a user with one workspace enters it automatically;
- a user with multiple workspaces can switch, and the last-used workspace resumes;
- a workspace assigned to users cannot be deleted;
- tag-based access control can narrow administration/visibility.

Roll out:

1. clone/document the current workspace and assignments;
2. create the theme/home/custom pages;
3. assign only builders and a pilot cohort;
4. test every component with least-privilege profiles;
5. validate desktop sizes, notifications, apps, deep links, and logout/login;
6. expand assignment;
7. remove the old assignment only after rollback criteria pass.

Sources: [workspace setup](../../../references/aws-docs/administrator-guide/pages/0551-set-up-workspaces-for-your-business-users.md), [theme](../../../references/aws-docs/administrator-guide/pages/0552-customize-the-theme-of-a-workspace.md), [home](../../../references/aws-docs/administrator-guide/pages/0553-customize-the-home-page.md), [custom pages](../../../references/aws-docs/administrator-guide/pages/0554-create-custom-workspace-pages.md), [notifications](../../../references/aws-docs/administrator-guide/pages/0556-notifications-in-the-workspace-header.md).

## Data tables

Data tables provide typed runtime configuration without republishing a flow. Design:

~~~yaml
table: escalation-policy
primary_attributes:
  - region
  - queueType
attributes:
  region: {type: string, required: true}
  queueType: {type: string, required: true}
  destinationQueueArn: {type: string, required: true}
  enabled: {type: boolean, required: true}
  allowedLanguages: {type: list, items: string}
concurrency: optimistic-lock
owner: contact-platform
~~~

Non-obvious rules:

- primary attributes form the record identity;
- after records exist, primary attributes cannot be added or removed;
- without primary attributes, the table can hold one record;
- attributes can be scalar or list and have validation;
- updates are near immediate; flows do not cache a stale table value;
- use locking/optimistic concurrency for critical updates.

Treat primary-key design like an API compatibility decision. To change it, create and migrate to a new table rather than attempting an in-place edit.

For a critical change:

1. read current record/version;
2. validate referential values such as queue ARN;
3. update with optimistic lock;
4. read back;
5. execute a synthetic flow path;
6. record actor/time/old/new value;
7. restore old record on failure.

Source: [data tables](../../../references/aws-docs/administrator-guide/pages/0555-create-and-configure-data-tables.md).

## Third-party applications

### Choose integration type

| Type | Runtime | Best for |
|---|---|---|
| standard application | iframe opened from Apps | agent-interactive web UI |
| service | headless, starts with workspace session | contact-event automation, authentication/bootstrap, screen-pop control |
| MCP server | AgentCore gateway; one MCP server per gateway | tools callable by Connect AI agents |

Third-party apps are supported in the Connect agent workspace, not custom agent desktops.

### Onboarding contract

Record:

~~~yaml
display_name: Order Lookup
integration_type: standard-application
identifier: https://orders.example.com
contact_scope: contact
initialization_timeout_ms: 5000
access_url: https://orders.example.com/connect
approved_origins:
  - https://auth.example.com
instance_associations:
  - INSTANCE_ID
workspace_permissions:
  events: [contact-connected, contact-destroyed]
  requests: [get-contact, open-app]
iframe:
  allow: [clipboard-write]
  sandbox: [allow-forms, allow-popups, allow-same-origin, allow-scripts]
~~~

The identifier is unique and cannot be changed. Access URL must be HTTPS except localhost. Choose contact versus browser-session scope deliberately; it controls refresh. An app can take up to 10 minutes to appear after assignment.

The Connect instance must use the service-linked role. Integrations created before December 15, 2023 can need:

~~~text
app-integrations:CreateApplicationAssociation
app-integrations:DeleteApplicationAssociation
~~~

Disassociate an app to suspend it without deletion. Delete fails while any instance association remains.

Sources: [3P apps](../../../references/aws-docs/administrator-guide/pages/0560-integrate-third-party-applications-3p-apps.md), [assign permission](../../../references/aws-docs/administrator-guide/pages/0561-assign-permissions.md), [access/pinning](../../../references/aws-docs/administrator-guide/pages/0564-access-3p-apps-in-the-agent-workspace.md).

### Framing and origin security

The application response must allow the exact Connect origin:

~~~http
Content-Security-Policy: frame-ancestors https://example.my.connect.aws
~~~

Avoid <code>*</code> for frame ancestors. Approved origins are additional trusted application origins, not a substitute for the app's CSP.

Default iframe behavior is easy to misread. Blank or <code>{}</code> grants the default sandbox tokens:

~~~json
{
  "IframeConfig": {
    "Allow": [],
    "Sandbox": [
      "allow-forms",
      "allow-popups",
      "allow-same-origin",
      "allow-scripts"
    ]
  }
}
~~~

To grant no iframe permissions:

~~~json
{
  "IframeConfig": {
    "Allow": [],
    "Sandbox": []
  }
}
~~~

Optional browser permissions include clipboard read/write, microphone, and camera. Optional sandbox tokens include downloads, modal, storage-access-by-user-activation, and popups-to-escape-sandbox. Grant only functionality the app demonstrably needs and test browser support.

Source: [iframe permissions](../../../references/aws-docs/administrator-guide/pages/0562-iframe-permissions-for-3p-apps.md).

### Events and requests

Grant the narrowest events and requests. Treat inbound workspace event payloads as sensitive. For each permission document:

- business need;
- triggering contact/session state;
- fields consumed;
- app-side authorization;
- idempotency/replay behavior;
- timeout/error behavior;
- audit/redaction.

Never trust iframe UI state as authorization for a backend operation. Bind the agent/application identity server-side and reauthorize the requested resource.

Source: [events and requests](../../../references/aws-docs/administrator-guide/pages/0563-events-and-requests-for-3p-apps.md).

### SSO

The IdP login page must be iframe-compatible. Validate:

- <code>frame-ancestors</code> permits the instance;
- cookies work in the embedded context under current browser policy;
- SameSite/Secure attributes;
- redirect origins and approved origins;
- session expiration and silent renewal;
- logout across workspace, app, and IdP;
- no tokens in URL, logs, or contact attributes.

Use a headless service for session bootstrap when appropriate, but do not bypass the app's own authorization.

Source: [3P app SSO](../../../references/aws-docs/administrator-guide/pages/0565-set-up-sso-federation-for-3p-apps.md).

## Validation matrix

Test at least:

- assigned and unassigned user;
- allowed and denied security-profile action;
- app permission allowed/denied;
- Chrome/Firefox or the supported enterprise browser set;
- first load, contact switch, browser refresh, session timeout, logout/login;
- network failure and app initialization timeout;
- CSP/frame error and blocked cookie;
- default versus explicitly empty iframe configuration;
- page at common desktop and VDI resolutions;
- data-table concurrent edit and invalid value;
- disassociation and rollback.

Capture browser console/network evidence without tokens or customer data.
