---
name: amazon-connect-workforce-management
description: "Configure and operate Amazon Connect workforce management: forecasting, demand groups, capacity planning, staffing groups, schedules, shift activities, time off, overtime, voluntary time off, multi-skill migration, and schedule adherence. Use for WFM setup, data readiness, plan/schedule generation, operations, metrics, permissions, and troubleshooting."
---

# Operate Amazon Connect workforce management

Read [the WFM field guide](references/workforce-management-field-guide.md), then use [the source map](references/source-map.md) for the exact workflow and snapshot constraints.

## End-to-end model

```text
historical contacts + queues/channels + business calendar
  -> forecast group / demand groups
  -> short- and long-term forecasts
  -> scenarios: service goal, shrinkage, backlog, available FTE
  -> capacity plan
  -> staffing groups + staff rules + shift profiles/activities
  -> generated draft schedule -> reviewed/published schedule
  -> agent calendar + time off/overtime/VTO
  -> real-time and historical adherence -> corrections and next forecast
```

Forecast demand, capacity, and schedule assignments are different decisions. Do not use a published schedule as proof that the forecast is accurate or that the organization has enough employees.

## Workflow

1. Establish personas and least-privilege security profiles for administrator, forecaster, capacity planner, scheduler, supervisor, and agent.
2. Validate historical volume, handle time, queue/channel mapping, time zone, interval, anomalies, closures, backlog, and import provenance.
3. Design forecast groups. For multi-skill, create complete demand groups before the first forecast and assign every queue-channel combination.
4. Generate, inspect, override with rationale, and publish short- and long-term forecasts.
5. Build capacity scenarios with service goals, shrinkage, available FTE, future events, backlog, and hiring constraints; choose hiring versus scheduling plan deliberately.
6. Configure staffing groups, rules, activities, profiles, rotations, and compliance constraints; generate a draft schedule and inspect infeasibility.
7. Publish only after coverage, fairness, labor/compliance, agent eligibility, and exception review.
8. Operate time off, overtime, voluntary time off, changes, adherence thresholds, alerts, and retroactive correction with an audit trail.
9. Compare actual demand/AHT/staffing/adherence to forecast and feed explained variance into the next cycle.

## Hard boundaries

- The snapshot names `connect:BatchAssociateAnalyticsDataSet` and `connect:BatchDisassociateAnalyticsDataSet` as private implementation permissions. Do not call or document them as public optimization APIs; preserve the required role actions unless current AWS guidance says otherwise.
- A forecast override is governed business input. Record original value, replacement, reason, author, approval, and affected horizon.
- Adherence is a coaching/operations metric whose meaning depends on activity/status mapping and thresholds; do not use it without context as a disciplinary truth.
- Publishing changes visibility and operations. Keep drafts, approvals, notifications, rollback/correction, and downstream payroll/HR boundaries explicit.
- Refresh live availability, quotas, data minima, forecast horizons, interval options, permissions, and labor-law requirements.

## Output

Return the WFM object graph, data-readiness report, forecast/capacity assumptions, schedule constraints, persona/permission matrix, import/export schemas, exception workflow, adherence definition, monitoring plan, and unresolved live/compliance decisions. Never claim a plan is feasible without checking coverage, agent eligibility, and all hard constraints.

## References

- [Workforce-management field guide](references/workforce-management-field-guide.md)
- [AWS page ownership for this skill](references/source-map.md)
- [Complete Administrator Guide snapshot](../../references/aws-docs/administrator-guide/amazon-connect-administrator-guide.md)
