# Cases domain, API, and object model

This reference turns the Cases object model into an implementation sequence. For
the complete source set, use the generated [source map](source-map.md).

## Resource graph

```text
Connect instance
  -> Customer Profiles domain
  -> Cases domain
       -> fields + select options
       -> case rules (required/hidden/dependent options)
       -> templates (schema, requiredFields, inherited tags)
       -> layouts (top panel/more information/order)
       -> cases
            -> fields
            -> related items: Contact | Comment | File | Sla | ConnectCase | Custom
```

Each Connect instance is associated with a Cases domain, and Cases relies on
Customer Profiles. Create fields before templates and templates before cases.
Cases are always created from a template. A template can exist without a linked
layout; the agent application then displays system fields in a default order.

## System fields that matter in code

| ID | Type/meaning | Trap |
| --- | --- | --- |
| `case_id` | service UUID | Canonical identity; immutable. |
| `customer_id` | string containing profile ARN | Not a bare profile ID. Template decides whether required. |
| `reference_number` | 1–50 character string when overridden | Friendly and not guaranteed unique. |
| `status` | single-select option value | Labels and internal values can differ. |
| `assigned_queue` | text/ARN | Ownership, not routing. |
| `assigned_user` | user ARN value | Ownership, not routing. |
| `last_closed_datetime` | timestamp | Last close transition; case may since have reopened. |
| `created_datetime`, `last_updated_datetime` | timestamps | Service-maintained. |
| `title`, `summary`, `case_reason` | business fields | Requiredness is template-specific. |

Custom fields are addressed by UUID, not display name. Supported custom types in
the snapshot are number, text, single-select, boolean, date-time, and URL. A
single-line text field is limited to 500 characters; multi-line text to 4,100.

## Idempotent create and deliberate update

AWS CLI skeleton names are lower camel case; SDK v3 command properties are
PascalCase. Keep a stable token for a retry of the same business command.

```ts
import {
  ConnectCasesClient,
  CreateCaseCommand,
  GetCaseCommand,
  UpdateCaseCommand,
} from "@aws-sdk/client-connectcases";

const cases = new ConnectCasesClient({ region: process.env.AWS_REGION! });
const DomainId = process.env.CASES_DOMAIN_ID!;
const TemplateId = process.env.CASE_TEMPLATE_ID!;
const customerProfileArn = process.env.CUSTOMER_PROFILE_ARN!;

// Persist this with the upstream command; reuse it only for an identical retry.
const ClientToken = "orders/refund-request/01J7Y6M9Y3J8B3KZ9M1N2P4Q5R";

const created = await cases.send(new CreateCaseCommand({
  DomainId,
  TemplateId,
  ClientToken,
  Fields: [
    { Id: "title", Value: { StringValue: "Refund not received" } },
    { Id: "customer_id", Value: { StringValue: customerProfileArn } },
    { Id: "status", Value: { StringValue: "open" } },
    { Id: "priority-custom-field-uuid", Value: { StringValue: "high" } },
  ],
  Tags: { Department: "Billing" },
  PerformedBy: { CustomEntity: "refund-orchestrator" },
}));

if (!created.CaseId) throw new Error("CreateCase returned no CaseId");

await cases.send(new UpdateCaseCommand({
  DomainId,
  CaseId: created.CaseId,
  Fields: [
    { Id: "status", Value: { StringValue: "investigating" } },
    { Id: "assigned_user", Value: { UserArnValue: process.env.OWNER_USER_ARN! } },
  ],
  PerformedBy: { CustomEntity: "refund-orchestrator" },
}));

const confirmed = await cases.send(new GetCaseCommand({
  DomainId,
  CaseId: created.CaseId,
  Fields: [{ Id: "status" }, { Id: "assigned_user" }, { Id: "last_updated_datetime" }],
}));
```

Do not put all members of the field-value union in one object. Select exactly the
member appropriate for the field. To clear a nullable field, use `EmptyValue` only
when the API and field contract allow it.

### Reconciliation strategy

1. Store upstream business key -> `caseId` and `clientToken` atomically.
2. On timeout, retry `CreateCase` with the identical request and token.
3. If state is uncertain after a deployment or lost response, reconcile using the
   stored case ID. Search on `reference_number` only with an additional customer or
   business discriminator because reference numbers can collide.
4. Updates have no event-derived compare-and-swap version. When conflicts matter,
   read, validate business preconditions, update the smallest field set, then read
   again. Design compensation for the remaining race.

## Search by field or tag

```json
{
  "domainId": "cases-domain-id",
  "filter": {
    "andAll": [
      {
        "field": {
          "equalTo": {
            "id": "customer_id",
            "value": { "stringValue": "arn:aws:profile:us-east-1:123456789012:domains/acme/profiles/p-123" }
          }
        }
      },
      {
        "tag": { "equalTo": { "key": "Department", "value": "Billing" } }
      }
    ]
  },
  "fields": [
    { "id": "title" },
    { "id": "status" },
    { "id": "reference_number" }
  ],
  "sorts": [{ "fieldId": "last_updated_datetime", "sortOrder": "Desc" }],
  "maxResults": 25
}
```

Paginate until `nextToken` is absent. A user-provided search term and structured
filter are different contracts; prefer exact field/tag filters for automation.

## Templates, layouts, and field conditions

- Templates define which fields appear and which are required. System `title` and
  `status` are always present and required.
- Layouts define top-panel versus more-information placement and ordering. Do not
  mistake a visual absence for the field being absent from the template schema.
- Field rules cover conditionally required fields, hidden fields, and dependent
  select options. Author against field IDs and option values. Re-test create and
  edit paths because a rule can make existing automation omit a newly required
  field.
- Inactive select options remain on existing cases but cannot be newly selected.
- Template tags automatically propagate to cases. Explicit create tags override
  conflicts and therefore must be authorization-controlled.

## Ownership is not routing

To expose assignment in the agent application, add `assigned_queue` and/or
`assigned_user` to the template. The selectable users and queues are further
filtered by Connect security permissions, user/queue quick connects, the queues
containing those quick connects, and the agent routing profile. Assigning ownership
does not place a contact or task into the queue. If work must be delivered, create
and route a task separately.

## Related items and SLAs

SLAs are related items, not case fields. A minimal CLI-shape request is:

```json
{
  "domainId": "cases-domain-id",
  "caseId": "case-uuid",
  "type": "Sla",
  "content": {
    "sla": {
      "slaInputConfiguration": {
        "name": "Resolve priority case",
        "type": "CaseField",
        "fieldId": "status",
        "targetFieldValues": [{ "stringValue": "closed" }],
        "targetSlaMinutes": 240
      }
    }
  },
  "performedBy": { "customEntity": "sla-orchestrator" }
}
```

Target time can be at most 90 days. Statuses include `Active`, `Due soon`, `Met`,
`Not met`, and `Overdue`. An overdue SLA remains overdue, with negative time to
breach, until the target value is achieved. Rules can add SLAs or act on breach;
manual creation uses `CreateRelatedItem`.

## Authoritative local pages

- [Cases overview](../../../references/aws-docs/administrator-guide/pages/0627-cases.md)
- [Fields and system IDs](../../../references/aws-docs/administrator-guide/pages/0631-create-case-fields.md)
- [Templates](../../../references/aws-docs/administrator-guide/pages/0637-create-case-templates.md)
- [Layouts for developers](../../../references/aws-docs/administrator-guide/pages/0638-case-layouts-for-developers.md)
- [Assignment](../../../references/aws-docs/administrator-guide/pages/0639-set-up-a-case-assignment.md)
- [SLAs](../../../references/aws-docs/administrator-guide/pages/0642-how-slas-work-in-connect-customer-cases.md)
- [Flow-language CreateCase](../../../references/aws-docs/developer-guide/pages/0048-createcase.md)
- [Flow-language UpdateCase](../../../references/aws-docs/developer-guide/pages/0060-updatecase.md)
