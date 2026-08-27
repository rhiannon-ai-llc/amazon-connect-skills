---
name: amazon-connect-agent-workspace
description: Configure Amazon Connect business-user workspaces, agent workspace pages and themes, data tables, third-party iframe or headless applications, MCP integrations, app permissions, events, requests, pinning, and federated SSO. Use for workspace administration; use the workspace SDK skill for application code.
---

# Configure Connect agent workspaces

Separate workspace assignment, security-profile permissions, application assignment, iframe/browser permissions, and application-internal authorization. Visibility in one layer never implies permission in another.

## Route the task

- Read [workspace administration](references/operations.md#workspace-administration) for pages, themes, assignment, deletion constraints, and controlled rollout.
- Read [data tables](references/operations.md#data-tables) for schema, primary attributes, validation, and optimistic locking.
- Read [third-party applications](references/operations.md#third-party-applications) for iframe, headless session, MCP, CSP, origins, scopes, events, requests, and SSO.
- Use <code>$amazon-connect-workspace-sdk</code> for application code and <code>$amazon-connect-step-by-step-guides</code> for Show view experiences.

## Preserve these invariants

- An instance supports up to 17 custom workspace pages in this snapshot.
- A workspace assigned to users cannot be deleted. Preview with a small assignment set before broad rollout.
- Workspace assignment and security-profile authorization are independent. Components and apps can render but still fail their backing action.
- Data-table primary attributes cannot be added or removed after records exist. A table with no primary attributes supports one record.
- Third-party apps run only in the Connect agent workspace, not an arbitrary custom desktop.
- The application must allow framing from the exact instance origin, typically with CSP <code>frame-ancestors https://alias.my.connect.aws</code>.
- Access URLs must use HTTPS except localhost. Configure approved origins, initialization timeout, contact scope, iframe sandbox, browser permissions, and granular event/request permissions explicitly.
- Empty or omitted iframe configuration does not mean no privileges. To grant none, set both sandbox and allow lists explicitly empty.

## Deliverable

Return the assignment matrix, page/app lifecycle, security profiles, CSP and origin policy, sandbox and browser permissions, event/request surface, data-table schema, SSO flow, staged rollout, telemetry, and rollback.

Creating, assigning, or deleting workspaces or applications requires an explicit instance and authorization.

## Sources

- [Focused workspace and third-party app operations](references/operations.md)
- [Complete owned-page source map](references/source-map.md)
- [Raw workspace setup page](../../references/aws-docs/administrator-guide/pages/0551-set-up-workspaces-for-your-business-users.md)
- [Raw 3P application page](../../references/aws-docs/administrator-guide/pages/0560-integrate-third-party-applications-3p-apps.md)
