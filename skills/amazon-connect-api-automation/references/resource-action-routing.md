# Resource-to-action routing

This index covers every resource family in the Amazon Connect Developer Guide's
“actions by resource” navigation. Open the local source page when selecting an
operation: it contains the complete action list and links each operation to its
request/response API Reference. The examples column is intentionally selective.

| Resource family | Typical operations and selection notes | Complete local action page |
| --- | --- | --- |
| Analytics data lake | `ListAnalyticsDataAssociations`, `ListAnalyticsDataLakeDataSets`, start/stop data access | [0009](../../../references/aws-docs/developer-guide/pages/0009-analyticsdataset-api.md) |
| Agent status | create/describe/list/search/update agent statuses | [0010](../../../references/aws-docs/developer-guide/pages/0010-agent-status-api.md) |
| Chat | `StartChatContact`, message streaming, persistent-contact associations | [0011](../../../references/aws-docs/developer-guide/pages/0011-chat-api.md) |
| Contacts | start/stop/resume/transfer/update contacts, attributes, routing, recording, monitoring | [0012](../../../references/aws-docs/developer-guide/pages/0012-contacts-api.md) |
| Data tables | create/describe/list/search/update/delete tables, record CRUD and batch record APIs | [0013](../../../references/aws-docs/developer-guide/pages/0013-data-tables-api.md) |
| Email | `StartEmailContact`, email address associations and email-message APIs | [0014](../../../references/aws-docs/developer-guide/pages/0014-email-api.md) |
| Evaluations | forms, versions, contact evaluations, calibration sessions, automated evaluations | [0015](../../../references/aws-docs/developer-guide/pages/0015-evaluation-api.md) |
| Files | start/complete/get/list/delete attached files; upload bytes through returned URL | [0016](../../../references/aws-docs/developer-guide/pages/0016-files-api.md) |
| Flows and modules | create/describe/search/update flows and modules; create/list versions; associate flows | [0017](../../../references/aws-docs/developer-guide/pages/0017-flows-api.md) |
| Hierarchy groups | describe/search/update hierarchy groups and structures | [0018](../../../references/aws-docs/developer-guide/pages/0018-hierarchy-groups-api.md) |
| Hours of operation | create/describe/search/update/delete schedules and overrides | [0019](../../../references/aws-docs/developer-guide/pages/0019-hours-of-operation-api.md) |
| Instances | create/replicate/delete; attributes, storage, Lambda/Lex/bot/origin/security-key associations | [0020](../../../references/aws-docs/developer-guide/pages/0020-instances-api.md) |
| Integration associations | create/delete/list instance integrations | [0021](../../../references/aws-docs/developer-guide/pages/0021-integration-association-api.md) |
| Metrics | current, historical, V2, contact, and current-user metrics | [0022](../../../references/aws-docs/developer-guide/pages/0022-metrics-api.md) |
| Notifications | create/describe/list/search/update/delete and user status | [0023](../../../references/aws-docs/developer-guide/pages/0023-notifications-api.md) |
| Phone numbers | search/claim/import/describe/update/release and flow association | [0024](../../../references/aws-docs/developer-guide/pages/0024-phone-numbers-api.md) |
| Predefined attributes | create/describe/list/search/update routing attributes | [0025](../../../references/aws-docs/developer-guide/pages/0025-predefined-attributes-api.md) |
| Prompts | create/describe/get file/list/search/update/delete | [0026](../../../references/aws-docs/developer-guide/pages/0026-prompts-api.md) |
| Queues | create/describe/list/search/update/delete | [0027](../../../references/aws-docs/developer-guide/pages/0027-queues-api.md) |
| Quick connects | create/describe/list/search/update/delete and queue association | [0028](../../../references/aws-docs/developer-guide/pages/0028-quick-connects-api.md) |
| Routing profiles | create/describe/list/search/update/delete and queue association | [0029](../../../references/aws-docs/developer-guide/pages/0029-routing-profiles-api.md) |
| Rules | create/describe/list/update/delete; condition JSON belongs to Rules Function language | [0030](../../../references/aws-docs/developer-guide/pages/0030-rules-api.md) |
| Security profiles | create/describe/list/search/update/delete; list applications/permissions | [0031](../../../references/aws-docs/developer-guide/pages/0031-security-profiles-api.md) |
| Tags | tag/untag/list/search resource tags | [0032](../../../references/aws-docs/developer-guide/pages/0032-tags-api.md) |
| Tasks | `StartTaskContact`, task templates, task-template fields and status | [0033](../../../references/aws-docs/developer-guide/pages/0033-tasks-api.md) |
| Traffic distribution groups | create/describe/list/update/delete, phone-number and user association | [0034](../../../references/aws-docs/developer-guide/pages/0034-trafficdistributiongroups-api.md) |
| Use cases | create/delete/list integration use cases | [0035](../../../references/aws-docs/developer-guide/pages/0035-use-cases-api.md) |
| Users | create/describe/list/search/update/delete; identity info, hierarchy, routing/security profiles | [0036](../../../references/aws-docs/developer-guide/pages/0036-users-api.md) |
| Views | create/describe/list/search/update/delete, versions, and view content | [0037](../../../references/aws-docs/developer-guide/pages/0037-view-api.md) |
| Vocabularies | create/describe/list/search/update/delete custom vocabularies | [0038](../../../references/aws-docs/developer-guide/pages/0038-vocabularies-api.md) |
| Voice | outbound voice contact, voice connector associations, media streams | [0039](../../../references/aws-docs/developer-guide/pages/0039-voice-api.md) |
| Workspaces | create/describe/list/search/update/delete, pages, associations, and themes | [0040](../../../references/aws-docs/developer-guide/pages/0040-workspaces-api.md) |

## API versus CloudFormation

The local action pages identify CloudFormation resources where AWS documents
coverage. Prefer declarative ownership for stable configuration when it covers
the required properties, but do not split ownership of the same mutable field
between CloudFormation and an imperative reconciler.

Commonly documented CloudFormation mappings include instance/storage,
integration association, phone number, predefined attribute, prompt, queue,
quick connect, routing profile, rule, security profile, task template, traffic
distribution group, user/hierarchy, view, vocabulary, flow, and flow module.
The action page—not this summary—is authoritative for current coverage.

## Association semantics

Treat `Associate*`/`Disassociate*` and `Update*` differently:

- Determine whether the API adds/removes a subset or replaces an entire set.
- Fetch current associations before planning changes.
- Preserve unmanaged members unless exact ownership was requested.
- Order dependencies: create referenced resources, associate them, then publish
  dependents; reverse that order for deletion.

Phone-number release, instance deletion, flow deletion, and disassociation can
interrupt live routing. Require explicit targets and show the current attachment
or association graph before executing them.
