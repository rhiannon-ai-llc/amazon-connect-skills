# Rules Function grammar

Authoritative local sources:

- [Language overview](../../../references/aws-docs/developer-guide/pages/0106-connect-rules-language.md)
- [Concept definitions](../../../references/aws-docs/developer-guide/pages/0107-rules-language-concepts.md)
- [AWS example](../../../references/aws-docs/developer-guide/pages/0108-example-rule-function.md)
- [Trigger condition index](../../../references/aws-docs/developer-guide/pages/0109-rule-function-conditions.md)
- [PatternMatch operands](../../../references/aws-docs/developer-guide/pages/0122-patternmatch-operands.md)

## Envelope

```json
{
  "Version": "2022-11-25",
  "RuleFunction": {
    "Operator": "AND",
    "Operands": [
      {
        "Operator": "EQUALS",
        "Operands": ["open"],
        "ComparisonValue": "$.Case.Fields.status",
        "Negate": false
      }
    ]
  }
}
```

The top `Operator` is `AND` or `OR`. The leaf operator is defined by the trigger
condition page and is frequently uppercase (`EQUALS`, `CONTAINS_ANY`,
`CONTAINS`) for Rules Function conditions. Do not substitute the Flow language's
mixed-case operators unless that exact Rules page uses them; metric pages do use
mixed-case numeric operators such as `NumberGreaterOrEqualTo`.

## Post-call transcript and queue example

This strict-JSON form removes comments from AWS's example. It evaluates true
when a customer says “refund” and the contact used the selected queue.

```json
{
  "Version": "2022-11-25",
  "RuleFunction": {
    "Operator": "AND",
    "Operands": [
      {
        "Operator": "CONTAINS_ANY",
        "Operands": ["refund"],
        "ComparisonValue": "$.ContactLens.PostCall.ExactMatch.Transcript",
        "FilterClause": {
          "LogicOperator": "AND",
          "Filters": [
            {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER"
            }
          ]
        },
        "Negate": false
      },
      {
        "Operator": "CONTAINS_ANY",
        "Operands": ["11111111-1234-5678-9123-123456789012"],
        "ComparisonValue": "$.ContactLens.PostCall.Queue.QueueId",
        "Negate": false
      }
    ]
  }
}
```

Do not change `PostCall` to `RealTimeCall` without revalidating the complete leaf.
Real-time exact match fixes `Negate` to false and has its own filter rules.

## Leaf anatomy

```json
{
  "Operator": "CONTAINS_ANY",
  "Operands": ["value-a", "value-b"],
  "ComparisonValue": "$.Trigger.Specific.Path",
  "FilterClause": {
    "LogicOperator": "AND",
    "Filters": [
      { "Type": "TriggerSpecificFilter", "Data": "value" }
    ]
  },
  "Negate": false
}
```

Only include `FilterClause` when the trigger page documents it, and use the exact
filter data type. Some filters accept a scalar enum, some an ID array, and some
an object such as `{ "Past": 300 }`.

### Negation

Given a leaf `P`, `"Negate": true` means logical NOT P. It does not invert a
sibling or the top-level connective. When the event page fixes `Negate: false`,
do not simulate negation with an unsupported operator; restructure the business
rule or explain that the language does not express it.

## PatternMatch object values

Every pattern operand is composed of objects with required `Type` and a
type-dependent `Value`:

| Type | `Value` shape |
| --- | --- |
| `PLAIN` | string |
| `LIST` | array of `PLAIN` PatternMatch objects |
| `PROXIMITY` | `{ "Distance": number, "IsWithin": boolean }` |
| `NUMERICAL` | `{ "Decimal": boolean }` |

Pattern-match transcript conditions use `CONTAINS_ANY` and a trigger-specific
path such as `$.ContactLens.PostCall.PatternMatch.Transcript`. Post-call/chat
filters can include first/last contact period, participant role, and language;
real-time uses participant role and language. Read the exact trigger page because
negation and time filters differ.

Do not reinterpret these objects as regular expressions, and do not emit the
documentation's word `number` or Boolean unions as literal JSON values.

## Semantic review format

Before deployment, render the Boolean tree in prose:

```text
AND
  transcript contains any ["refund"] where participant role = CUSTOMER
  queue id is any ["..."]
```

This catches three common structural bugs: an accidental `OR`, a filter attached
to the wrong leaf, and `Negate` applied to the wrong predicate.
