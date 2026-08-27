# Trigger-condition routing

Choose exactly one event page based on the Rule API's trigger. A similarly named
path from another page is not a portable alias.

| Trigger event | Main condition families | Exact local AWS page |
| --- | --- | --- |
| `OnMetricDataUpdate` | current/historical metrics, agent activity, service level, flow outcomes; dimension and time filters | [0110](../../../references/aws-docs/developer-guide/pages/0110-OnMetricDataUpdate.md) |
| `OnContactEvaluationSubmit` | hierarchy, initiation/disconnect, routing profile, segment attributes, form/section/question scores and answers, agent/queue/attributes | [0111](../../../references/aws-docs/developer-guide/pages/0111-OnContactEvaluationSubmit.md) |
| `OnPostCallAnalysisAvailable` | transcript exact/semantic/pattern/natural-language matches, sentiment, talk/non-talk/hold/interruption durations, agent/queue/attributes, AI agent | [0112](../../../references/aws-docs/developer-guide/pages/0112-OnPostCallAnalysisAvailable.md) |
| `OnRealTimeCallAnalysisAvailable` | exact/pattern transcript match, agent, queue, contact attributes, sentiment state | [0113](../../../references/aws-docs/developer-guide/pages/0113-OnRealTimeCallAnalysisAvailable.md) |
| `OnPostChatAnalysisAvailable` | transcript matches, sentiment, response times, agent interaction/ACW, routing and contact dimensions, AI agent | [0114](../../../references/aws-docs/developer-guide/pages/0114-OnPostChatAnalysisAvailable.md) |
| `OnEmailAnalysisAvailable` | hierarchy, initiation/disconnect, ACW, routing profile, segment attributes, agent/queue/attributes, interaction duration | [0115](../../../references/aws-docs/developer-guide/pages/0115-OnEmailAnalysisAvailable.md) |
| `OnZendeskTicketCreate` | ticket type, priority, status, IDs, brand/form/channel, tags | [0116](../../../references/aws-docs/developer-guide/pages/0116-OnZendeskTicketCreate.md) |
| `OnZendeskTicketStatusUpdate` | status-update type, priority, status, IDs, brand/form/channel, tags | [0117](../../../references/aws-docs/developer-guide/pages/0117-OnZendeskTicketStatusUpdate.md) |
| `OnSalesforceCaseCreate` | account/name/email/phone/company/type/reason/origin/subject/priority/description/custom attribute | [0118](../../../references/aws-docs/developer-guide/pages/0118-OnSalesforceCaseCreate.md) |
| `OnCaseCreate` | assigned queue/user, reason/status/summary, timestamps, reference/custom fields, template | [0119](../../../references/aws-docs/developer-guide/pages/0119-OnCaseCreate.md) |
| `OnCaseUpdate` | same Case field families evaluated on update | [0120](../../../references/aws-docs/developer-guide/pages/0120-OnCaseUpdate.md) |
| `OnSlaBreach` | SLA configuration name | [0121](../../../references/aws-docs/developer-guide/pages/0121-OnSlaBreach.md) |

## Namespace map

- Contact evaluation: `$.ContactLens.ContactEvaluation.*`
- Post-call: `$.ContactLens.PostCall.*`
- Real-time call: `$.ContactLens.RealTimeCall.*`
- Post-chat: `$.ContactLens.PostChat.*`
- Email: `$.ContactLens.Email.*`
- Zendesk creation: `$.ThirdParty.Zendesk.TicketCreate.*`
- Zendesk update: `$.ThirdParty.Zendesk.StatusUpdate.*`
- Salesforce creation: `$.ThirdParty.Salesforce.CaseCreate.*`
- Native Cases: `$.Case.Fields.*` plus `$.Case.TemplateId`
- SLA breach: `$.RelatedItem.SlaConfiguration.Name`

Copy the full path from the event page, including exact field casing. Custom
attributes replace only the documented placeholder segment.

## Metric Data Update constraints

The root has `Operator: AND|OR`, up to two `MetricGroup` operands, and a rule-level
`MetricDataGrouping` filter whose `LogicOperator` is only `AND`. Each group has up
to ten compatible conditions.

Cross-condition invariants within a group:

- use the same end-dimension filter;
- use the same historical period filter on every condition or on none;
- keep `MetricDataFilterByChannel` consistent when present;
- trailing period/duration is less than 86,400 seconds;
- `AGENT_ACTIVITY` requires `AgentActivityDurationSeconds`;
- `SERVICE_LEVEL_X` requires duration plus `MetricDataThresholdSeconds`, whose
  comparison is documented as `LT`;
- `AGENT_ACTIVITY` and `AGENT_OCCUPANCY` do not accept the channel filter;
- AWS marks `AVG_HANDLE_TIME`, `AVG_QUEUE_ANSWER_TIME`,
  `AVG_INTERACTION_TIME`, `AVG_HOLD_TIME`, `SERVICE_LEVEL_X`, and
  `AGENT_OCCUPANCY` as not combinable with other metrics in the same group.

| Metric family | Grouping | Required/supported end filters |
| --- | --- | --- |
| `AGENT_ACTIVITY` | `AGENT` | duration; agent/hierarchy/queue/routing profile |
| `OLDEST_CONTACT_AGE` | `QUEUE` | queue or routing profile; optional channel |
| `AGENTS_AVAILABLE`, `CONTACTS_IN_QUEUE` | `QUEUE` or documented routing-profile grouping | queue/routing profile; optional channel |
| queue averages (`AVG_QUEUE_ANSWER_TIME`, `AVG_INTERACTION_TIME`, `AVG_HOLD_TIME`) | `QUEUE` | duration plus queue/routing profile; optional channel |
| `AVG_HANDLE_TIME` | `QUEUE` or `AGENT` | duration; filters depend on selected grouping |
| `AGENT_OCCUPANCY` | `AGENT` | duration plus agent/hierarchy/routing profile; no channel |
| `SERVICE_LEVEL` | `QUEUE` | duration and threshold plus queue/routing profile; optional channel |
| flow metrics (`FLOWS_STARTED`, time, outcome, percent outcome) | `FLOW` | duration plus flow/module and, where supported, outcome type; optional channel |

Use the [full metric page](../../../references/aws-docs/developer-guide/pages/0110-OnMetricDataUpdate.md)
for the exact comparison operator, `ComparisonValue`, supported grouping, and
filter names. Some prose examples use legacy-looking `MetricDataDurationSeconds`
while the shared filter section says `MetricDataPeriodSeconds`; preserve the
exact operation/service model expected by the current API rather than silently
normalizing a documentation inconsistency.

## Contact Lens distinctions

- Exact and semantic transcript conditions commonly use `CONTAINS_ANY`; natural
  language semantic phrase conditions use one-string `EQUALS`.
- Pattern matching uses typed PatternMatch operands and a language filter.
- Post-call/post-chat can restrict analysis to `First` or `Last` contact-period
  seconds; real-time does not use that post-contact period filter.
- Participant role filters accept concrete `CUSTOMER`, `AGENT`, or `ANY` values
  where documented; do not copy the documentation's union expression.
- Real-time exact/pattern examples fix `Negate` to false, while post-contact
  transcript conditions may permit true.
- “No queue” conditions use the exact event page's operator and no-value operand
  semantics; an empty-string queue ID is not equivalent.

## Cases and CRM distinctions

- Native Case create/update conditions use predefined field names and custom
  field IDs under `$.Case.Fields.*`. Timestamps use the exact numeric-comparison
  operators documented even though operands are timestamp strings.
- Zendesk fields generally accept one string with `EQUALS`; text collections such
  as tags use `CONTAINS`. Creation and status-update paths are different.
- Salesforce text fields such as name, email, phone, company, subject, and
  description may allow `EQUALS` or `CONTAINS`; categorical fields generally use
  `EQUALS`.
- SLA breach is narrowly `CONTAINS_ANY` over SLA names at
  `$.RelatedItem.SlaConfiguration.Name` with `Negate: false`.
