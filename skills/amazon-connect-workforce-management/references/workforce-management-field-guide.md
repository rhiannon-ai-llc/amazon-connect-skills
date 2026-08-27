# Workforce-management field guide

## Roles and state transitions

| Persona | Owns | Important gate |
|---|---|---|
| Connect administrator | feature enablement, integrations, security profiles | data and permission readiness |
| forecaster | groups, inputs, generated forecast, overrides, publish | forecast review and provenance |
| capacity planner | scenarios, backlog, shrinkage, available/hire FTE, plan | finance/operations approval |
| scheduler | staffing groups, rules, activities, generation, draft edits | schedule publish |
| supervisor | exceptions, adherence, approved adjustments | fair, explained intervention |
| agent | calendar, time-off/overtime/VTO requests | acknowledgement/response |

The same human can hold several roles, but preserve the state transitions and audit evidence.

## Data readiness

Inventory at interval granularity:

- contact volume and average handle time by queue/channel;
- abandoned, transferred, callback, task, email, and backlog behavior;
- hours, closures, holidays, launches, incidents, campaigns, and one-off events;
- queue renames/merges/splits and routing-policy changes;
- agent status and activity semantics;
- imported history source, extraction timestamp, time zone, interval, transformations, missingness, and duplicates.

Example validation summary:

```yaml
forecast_group: consumer-support
timezone: America/Chicago
interval_minutes: 30
history:
  start: 2023-09-01
  end: 2026-08-31
  source: connect-native
  queue_channels:
    - queue: billing
      channel: VOICE
      contacts_last_6_months: 18420
      active_last_28_days: true
quality:
  missing_intervals: 0
  duplicate_intervals: 0
  exceptional_periods:
    - range: 2026-02-01/2026-02-03
      reason: carrier incident
      treatment: retain-and-annotate
```

The bundled snapshot gives minimum guidance of 1,000 contacts per month for at least one forecast group over the prior six months, up to 156 weeks of history, and at least one recent record in 28 days for a non-zero queue/channel forecast. Those are snapshot facts, not evergreen constants; verify before gating a deployment.

## Groups and multi-skill demand

A forecast group defines a workload aggregation. A demand group is a set of queue-channel pairs within a multi-skill forecast group. When demand groups are enabled, assign every combination exactly once according to the current rules and create the desired design before the first forecast.

```yaml
forecast_group: service
demand_groups:
  - name: general-voice
    queue_channels:
      - [general, VOICE]
  - name: digital-tier1
    queue_channels:
      - [general, CHAT]
      - [email, EMAIL]
  - name: claims-specialists
    queue_channels:
      - [claims, VOICE]
      - [claims, TASK]
```

Document the skill/eligibility model that allows agents to serve multiple demand groups. A queue-channel grouping alone does not establish which agents may handle it.

## Forecast review

Inspect interval-level volume and AHT, weekly/seasonal shape, confidence/variance, peaks, zeros, discontinuities, demand-group mix, and known events. Compare to a simple baseline and prior forecast. Do not override a model merely because the result is inconvenient.

Override record:

```json
{
  "forecastGroup": "service",
  "demandGroup": "claims-specialists",
  "interval": "2026-11-02T09:00:00-06:00",
  "measure": "CONTACT_VOLUME",
  "generated": 82,
  "override": 124,
  "reason": "Renewal mailing approved 2026-08-18",
  "source": "campaign-plan-2026-Q4",
  "approvedBy": "operations-director"
}
```

The snapshot describes short-term forecasts up to 18 weeks and long-term up to 64 weeks for multi-skill workflows, generated/refreshed by the service. Refresh exact horizons and generation behavior live.

## Capacity planning

The snapshot defines:

- **Hiring plan**: daily/weekly/monthly FTE for workforce and finance; needs published long- and short-term forecasts with at least one overlapping day, with four weeks recommended.
- **Scheduling plan**: interval headcount/service-level needs; needs a published short-term forecast and dates within its range.

Model each scenario explicitly:

```yaml
scenario: base-2027
service_goals:
  voice: {service_level_percent: 80, seconds: 20}
  chat: {max_concurrent: 3, response_seconds: 30}
shrinkage:
  default_percent: 28
  overrides_file: shrinkage-by-day.csv
starting_backlog:
  email: 420
available_fte_file: available-fte.csv
future_events:
  - {name: product-launch, start: 2027-03-01, volume_multiplier: 1.35}
```

Keep productive hours, occupancy, concurrency, shrinkage, attrition, hiring lead time, training/ramp, leave, and budget assumptions separate. Run base, high-demand, low-demand, and disruption scenarios; publish the selected plan with approval and variance bounds.

## Scheduling constraints

Define hard versus soft constraints:

```yaml
hard:
  - agent eligibility and staffing-group membership
  - legal rest, maximum hours, and approved availability
  - required shift activities and site/channel restrictions
  - published time off
soft:
  - preferences and fairness rotation
  - minimize split shifts
  - stable start times
  - minimize understaffed intervals
```

Resource model:

- shift activity: work, break, lunch, meeting, training, or other scheduled state plus productivity/adherence mapping;
- shift profile: shift window and activity structure;
- staff rule: agent scheduling constraints/preferences;
- staffing group: agents serving a forecast/demand-group workload;
- rotation pattern: recurring assignment of profiles;
- draft schedule: scheduler-only generated/editable state;
- published schedule: visible operational commitment.

Inspect coverage by interval and demand group, unassigned agents, constraint violations, overtime, fairness, break placement, activity feasibility, and channel concurrency before publish.

## Time off, overtime, and VTO

Treat these as inventory-backed workflows with states, eligibility, allowance, deadlines, notifications, manager override, cancellation, and audit:

```text
slot/balance configured -> request/offer -> pending -> accepted/approved
                                          |              |
                                          +-> declined    +-> schedule update
                                                         +-> cancelled/overridden
```

Protect payroll/HR data and define the system of record. Reconcile imported balances and resulting schedule changes. For multi-skill agents, measure the capacity impact across every demand group, not only the agent's primary group.

## Adherence semantics

Adherence starts from a published schedule and activities marked for tracking. The default method compares productive activities to `Available` and nonproductive activities to offline/custom status behavior; the custom method maps specific activities to allowed statuses. Unscheduled agents are distinct from non-adherent agents.

Example explicit mapping:

```yaml
activities:
  customer-work:
    statuses: [Available]
    start_threshold_minutes: 2
  training:
    statuses: [Training, Offline]
    start_threshold_minutes: 5
    end_threshold_minutes: 5
```

The snapshot allows activity thresholds from 1–10 minutes and notes that changes affect future calculations; verify live. Store which mapping and threshold version produced a metric. A retroactive schedule edit can recalculate recent adherence, so downstream exports need an as-of timestamp and revision policy.

Alert on sustained conditions, not noisy single samples. Route real-time metric rules to a task, EventBridge event, or email according to privacy and operations policy. Include schedule publication state, current activity, observed status, threshold, duration, and supervisor action in the runbook.

## Reconciliation and observability

Track forecast error for volume and AHT, plan-versus-actual FTE, coverage gap, service level, occupancy, shrinkage, schedule generation failures, publish state, unassigned shifts, time-off inventory, overtime/VTO acceptance, adherence and non-adherent duration, and data/import freshness. Slice by forecast group, demand group, queue/channel, interval, staffing group, site, and revision.

Root-cause variance into demand error, handle-time error, routing change, staffing/absence, schedule constraint, adherence, system incident, or measurement lag. Correct the relevant layer instead of masking every error with a forecast override.

## Production checklist

- feature and Regions confirmed; correct permissions assigned;
- data thresholds, time zone, interval, history quality, and queue/channel mapping verified;
- forecast and demand-group design reviewed before initial generation;
- overrides and scenario assumptions approved and versioned;
- hard/soft constraints, labor/compliance rules, and agent eligibility tested;
- draft coverage, violations, fairness, and exceptions reviewed;
- publish notification and correction workflow exercised;
- time-off/overtime/VTO balances and downstream HR/payroll boundaries reconciled;
- adherence definitions communicated and used with human context;
- private IAM actions preserved only as documented service permissions, not called as APIs;
- dashboards, exports, alarms, and variance review cadence assigned.
