---
name: amazon-connect-rules-language
description: Author, transform, validate, review, or troubleshoot Amazon Connect Customer Rules Function language JSON used by CreateRule and UpdateRule. Use for trigger-specific conditions, comparison paths, operands, filters, metric groups, Contact Lens analysis, Cases, and CRM events; do not use for contact-flow transitions or Testing language assertions.
---

# Amazon Connect Rules Language

Construct the rule condition from its trigger event outward. A condition valid for
one trigger can be invalid—or silently meaningless—for another because the JSON
path, operators, filters, operand cardinality, and negation rules are event-specific.

## Route to authoritative detail

- Read [references/rule-function-grammar.md](references/rule-function-grammar.md)
  for the envelope, composition model, valid JSON examples, filters, negation,
  and PatternMatch value shapes.
- Read [references/trigger-condition-routing.md](references/trigger-condition-routing.md),
  select the exact trigger, and open its linked local AWS page before emitting a
  condition. The table covers every trigger in the Developer Guide snapshot.
- Use the [complete local snapshot](../../references/aws-docs/developer-guide/README.md)
  for provenance. Rules pages are `0106`–`0122`; the snapshot was captured
  2026-08-27 UTC.

Use `$amazon-connect-api-automation` to create/update/list the Rule resource.
This skill owns the `RuleFunction` condition language, not the surrounding API
request's actions, publish state, or IAM policy.

## Fixed language envelope

- Emit strict JSON with top-level `Version: "2022-11-25"`, the only version
  documented by AWS.
- `RuleFunction` is a condition object whose top-level `Operator` must be `AND`
  or `OR`.
- Its `Operands` are condition objects. Leaf fields are normally `Operator`,
  `Operands`, `ComparisonValue`, optional `FilterClause`, and `Negate`, but the
  trigger page determines exactly which are legal and required.
- `ComparisonValue` is a trigger-specific JSON path such as
  `$.ContactLens.PostCall.Sentiment.State`; it is not arbitrary JSONPath over a
  contact record.
- Treat operator names and enum values as case-sensitive. Preserve operand JSON
  types: metric thresholds are numbers where documented; IDs and enum values are
  strings; “no value” is not the same as an empty string.

## Author event-first

1. Resolve the Rule API's `TriggerEventSource` and intended semantic sentence,
   for example: “When a post-call customer transcript contains refund and the
   queue is X.”
2. Open that event's local condition page. Copy its exact `ComparisonValue`,
   allowed operator, operand count/type/range, filter types, and `Negate` rule.
3. Group leaves under top-level `AND`/`OR`. Avoid redundant nesting and make
   negation readable; prefer a positive leaf with explicit `Negate` over trying
   to invent a NOT operator.
4. Validate cross-leaf restrictions. Metric groups require consistent periods,
   end dimensions, and channel filters. Contact Lens filters often allow only
   `LogicOperator: "AND"`.
5. Serialize without comments or placeholder unions such as
   `"CUSTOMER" | "AGENT"`; select one concrete value.
6. If modifying an existing rule, obtain the current canonical condition from
   `DescribeRule`, preserve unrelated actions/metadata, and diff semantics before
   calling `UpdateRule`.

## High-risk invariants

- A rule function must begin with `AND` or `OR`, even if it has only one leaf.
- Do not reuse a RealTimeCall path in PostCall/PostChat/Email rules. Their
  namespaces and supported analyses differ.
- `Negate` negates that leaf's operator. It does not negate a sibling group and
  is fixed to `false` for many condition types.
- `FilterClause` is part of the condition semantics. Participant role, analysis
  period, language, queue/agent dimension, and metric window cannot be moved
  into arbitrary operands.
- Pattern matching operands are typed objects (`PLAIN`, `LIST`, `PROXIMITY`, or
  `NUMERICAL`), not regex strings.
- `OnMetricDataUpdate` supports at most two metric groups and at most ten metric
  conditions in each. The trailing period is less than 86,400 seconds.
- Historical/derived metric conditions require their documented duration filter;
  service level additionally requires a threshold filter. Do not combine metrics
  that AWS marks incompatible in one metric group.
- Case and third-party CRM paths contain exact casing and provider/event segments.
  Do not normalize `$.ThirdParty.Zendesk.StatusUpdate.*` or
  `$.Case.Fields.*` into a home-grown schema.

## Validation and delivery

Validate:

- strict JSON and exact version;
- top-level operator and nonempty operand structure;
- trigger-to-namespace match;
- operator, operand type/count/range, `Negate`, and filter contract for every leaf;
- metric grouping and filter consistency;
- concrete IDs/ARNs/enums in the intended instance and Region;
- a semantic restatement of the resulting Boolean expression.

For implementation, return the rule-function JSON separately from the full
CreateRule/UpdateRule payload so each can be reviewed. Show a normalized diff for
updates. Do not claim that a rule fired because creation succeeded; verify with
an appropriate event and resulting rule action, or state that runtime verification
was not performed.
