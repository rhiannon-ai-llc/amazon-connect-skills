# Flow grammar and validation

Authoritative local sources:

- [Language overview](../../../references/aws-docs/developer-guide/pages/0041-flow-language.md)
- [Runtime contexts and action classes](../../../references/aws-docs/developer-guide/pages/0042-flow-language-concepts.md)
- [Complete example](../../../references/aws-docs/developer-guide/pages/0043-flow-language-example.md)
- [Action and transition grammar](../../../references/aws-docs/developer-guide/pages/0044-flow-language-actions.md)
- [Parameter evaluation modes](../../../references/aws-docs/developer-guide/pages/0045-flow-language-actions-parameter-restrictions.md)

Snapshot date: 2026-08-27 UTC. The raw AWS pages are preserved byte-for-byte;
this reference turns their constraints into an implementation checklist.

## Minimal strict-JSON flow

This is a valid JSON rendering of the documentation's prompt-and-disconnect
shape. Unlike the AWS explanatory sample, it contains no comments.

```json
{
  "Version": "2019-10-30",
  "StartAction": "play-welcome",
  "Metadata": {},
  "Actions": [
    {
      "Identifier": "play-welcome",
      "Type": "MessageParticipant",
      "Parameters": {
        "Text": "Thanks for calling."
      },
      "Transitions": {
        "NextAction": "disconnect",
        "Errors": [
          {
            "ErrorType": "NoMatchingError",
            "NextAction": "disconnect"
          }
        ],
        "Conditions": []
      }
    },
    {
      "Identifier": "disconnect",
      "Type": "DisconnectParticipant",
      "Parameters": {},
      "Transitions": {}
    }
  ]
}
```

`MessageParticipant` allows exactly one applicable source among `PromptId`,
`Text`, `SSML`, or supported external `Media`. `PromptId` and `SSML` are
voice-only; non-voice channels use `Text`. Always confirm the current action
page because required errors and channel support are action-specific.

## Action shape

```json
{
  "Identifier": "check-tier",
  "Type": "Compare",
  "Parameters": {
    "ComparisonValue": "$.Attributes.customerTier"
  },
  "Transitions": {
    "NextAction": "standard-path",
    "Conditions": [
      {
        "NextAction": "priority-path",
        "Condition": {
          "Operator": "Equals",
          "Operands": ["gold"]
        }
      }
    ],
    "Errors": [
      {
        "ErrorType": "NoMatchingCondition",
        "NextAction": "standard-path"
      }
    ]
  }
}
```

For `Compare`, `ComparisonValue` must be one complete valid JSONPath identifier.
The runtime result is that path's value. Because conditions are first-match,
place narrow cases before broad ones.

## General condition operators

| Operator | Operand | Semantics |
| --- | --- | --- |
| `Equals` | one string | exact equality |
| `TextStartsWith` | one string | textual prefix |
| `TextEndsWith` | one string | textual suffix |
| `TextContains` | one string | substring occurs at least once |
| `NumberGreaterThan` | one numeric string | result is greater; false if either side is nonnumeric |
| `NumberGreaterOrEqualTo` | one numeric string | result is at least operand |
| `NumberLessThan` | one numeric string | result is less than operand |
| `NumberLessOrEqualTo` | one numeric string | result is at most operand |

The table is the general grammar, not permission to use every operator on every
action. For example, Lex and several input actions restrict conditions to
`Equals`.

## Identifier validator

Apply all checks before graph analysis:

```ts
const forbiddenIdentifierChars = /[%:()\\/=\$,;\[\]{}]/u;
const forbiddenIdentifierNames = new Set([
  "__proto__",
  "constructor",
  "__defineGetter__",
  "__defineSetter__",
  "toString",
  "hasOwnProperty",
  "isPrototypeOf",
  "propertyIsEnumerable",
  "toLocaleString",
  "valueOf",
]);

export function validateIdentifier(id: unknown): string[] {
  if (typeof id !== "string") return ["identifier must be a string"];
  const errors: string[] = [];
  if (id.length === 0 || id.length > 50) errors.push("length must be 1..50");
  if (forbiddenIdentifierChars.test(id)) errors.push("contains forbidden character");
  if (forbiddenIdentifierNames.has(id)) errors.push("uses forbidden prototype name");
  return errors;
}
```

## Graph validator

Build a map by identifier and reject duplicates. Collect references from:

- top-level `StartAction`;
- `Transitions.NextAction`;
- every `Transitions.Errors[].NextAction`;
- every `Transitions.Conditions[].NextAction`.

Then:

1. reject references not present in the map;
2. traverse from `StartAction` and report unreachable nodes;
3. compute strongly connected components and require intentional exit/timeout
   semantics for cycles;
4. require terminal actions to have `{}` transitions;
5. reject more than 250 actions;
6. validate condition depth no greater than five and total subconditions no
   greater than 50.

Unreachable actions may be harmless designer residue, but never silently retain
them in generated content; either remove them or explain why they remain.

## Dynamic parameter modes

Examples using `$.Attributes.customerTier`:

```json
{
  "staticOnly": "gold",
  "staticOrSinglePath": "$.Attributes.customerTier",
  "dynamicAllowed": "Customer tier is $.Attributes.customerTier"
}
```

The object above illustrates modes; it is not a flow parameter object. If an
action documents “static or a single valid JSONPath,” the third value is invalid.
Validate paths against the actual flow data namespaces, not merely a `$` prefix.

## Safe content update

Treat content and metadata as different concerns:

1. `DescribeContactFlow` and preserve the exact known-good content/version.
2. Parse and normalize the JSON for a semantic diff; do not reorder action or
   condition arrays when order affects runtime.
3. Rewrite cross-instance resource IDs through a complete source-to-target map.
4. Send the resulting JSON string through `UpdateContactFlowContent` or create a
   new flow/version as requested.
5. Re-describe and compare the returned content.
6. Run a focused simulation or controlled contact through success and error
   branches before declaring the behavior verified.

`Metadata.ActionMetadata` positions can be preserved for designer usability, but
runtime correctness comes from `StartAction`, `Actions`, parameters, and
transitions.
