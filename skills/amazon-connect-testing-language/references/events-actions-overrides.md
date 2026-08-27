# Events, actions, and overrides

## Observable events

| Event type | Fixed actor | Properties | Full local AWS page |
| --- | --- | --- | --- |
| `TestInitiated` | `System` | `{}`; use for pre-execution overrides | [0128](../../../references/aws-docs/developer-guide/pages/0128-testing-language-events-test-initiated.md) |
| `TestCompleted` | `System` | `{}` | [0129](../../../references/aws-docs/developer-guide/pages/0129-testing-language-events-test-completed.md) |
| `MessageReceived` | `System` | one of prompt/text/SSML/media plus `Similarity` or `Inclusion` matching | [0130](../../../references/aws-docs/developer-guide/pages/0130-testing-language-events-message-received.md) |
| `FlowActionStarted` | `System` | action type plus identifying action parameters | [0131](../../../references/aws-docs/developer-guide/pages/0131-testing-language-events-flow-action-started.md) |

The documented `FlowActionStarted` variants are:

- `InvokeLambdaFunction` with `LambdaFunctionARN`;
- `CheckHoursOfOperation` with `HoursOfOperationId`;
- `TransferContactToQueue` with `QueueId` and optional `AgentId`;
- `ConnectParticipantWithLexBot` with `LexV2Bot.AliasArn`.

Use the exact production action parameters. A broad action-type-only observation
can match the wrong block when a flow invokes several Lambdas or queues.

## Test actions

| Action type | Purpose | Full local AWS page |
| --- | --- | --- |
| `Assert` | compare a flow-data namespace to an expected value | [0133](../../../references/aws-docs/developer-guide/pages/0133-testing-language-actions-assertion.md) |
| `SendInstruction` | simulate customer DTMF, utterance, or disconnect | [0134](../../../references/aws-docs/developer-guide/pages/0134-testing-language-actions-send-instruction.md) |
| `OverrideSystemBehavior` | substitute a dependency or mock execution result/error | [0135](../../../references/aws-docs/developer-guide/pages/0135-testing-language-actions-override-system-behavior.md) |
| `TestControl` | end the test or log selected data | [0136](../../../references/aws-docs/developer-guide/pages/0136-testing-language-actions-test-control.md) |

### Assertions

Supported operators:

- `Equals`
- `TextStartsWith`
- `TextEndsWith`
- `TextContains`
- `NumberGreaterThan`
- `NumberGreaterOrEqualTo`
- `NumberLessThan`
- `NumberLessOrEqualTo`
- `Exists`

`Exists` has no operand:

```json
{
  "Identifier": "assert-external-result",
  "Type": "Assert",
  "Parameters": {
    "Namespace": "$.External.customerId",
    "Operator": "Exists"
  },
  "Transitions": {}
}
```

All other documented assertion operators compare against `Operand`. Preserve its
type as required by the simulator; the AWS generic example shows a string.

### Customer instructions

```json
{
  "Identifier": "say-refund",
  "Type": "SendInstruction",
  "Parameters": {
    "ActionType": "SendInstruction",
    "Actor": "Customer",
    "Instruction": {
      "Type": "Utterance",
      "Properties": {
        "Text": "I need a refund",
        "LanguageCode": "en-US"
      }
    }
  },
  "Transitions": {}
}
```

For an utterance, choose `Text` or `SSML` rather than providing conflicting
representations. `Disconnect` has no properties. DTMF uses
`Instruction.Type: "DtmfInput"` and `Properties.Value` as a string.

## Override matrix

| Flow action selector | `SubstituteResource` | Successful `MockResponse` | Error `MockResponse` |
| --- | --- | --- | --- |
| `InvokeLambdaFunction` | replacement Lambda ARN | `ExecutionResult` with optional delay and serialized `LoadedData` | `TimeLimitExceeded` or `NoMatchingError` |
| `CheckHoursOfOperation` | replacement hours ARN | `ExecutionResult.Value`: `InHours` or `OutOfHours` | `NoMatchingError` |
| `ConnectParticipantWithLexBot` | replacement Lex alias ARN | `ExecutionResult` with delay/serialized loaded data | `TimeLimitExceeded` or `NoMatchingError` |
| `TransferContactToQueue` | replacement queue ARN | not documented in this snapshot | `QueueAtCapacity` or `NoMatchingError` |
| `DequeueAndTransferToQueue` | replacement queue ARN | not documented in this snapshot | `QueueAtCapacity` or `NoMatchingError` |

Do not invent success mocks where the snapshot documents only substitution/error.

### Lambda success mock

```json
{
  "Identifier": "mock-customer-lookup",
  "Type": "OverrideSystemBehavior",
  "Parameters": {
    "ActionType": "OverrideSystemBehavior",
    "Behavior": {
      "Type": "FlowAction",
      "Properties": {
        "ActionType": "InvokeLambdaFunction",
        "ActionParameters": {
          "LambdaFunctionARN": "arn:aws:lambda:us-west-2:123456789012:function:customer-lookup"
        },
        "Strategy": {
          "Type": "MockResponse",
          "Response": {
            "Type": "ExecutionResult",
            "ExecutionResult": {
              "DelaySeconds": 0,
              "LoadedData": "{\"customerId\":\"C-123\",\"tier\":\"gold\"}"
            }
          }
        }
      }
    }
  },
  "Transitions": {}
}
```

`LoadedData` is a serialized JSON string. Supplying a nested object changes the
wire type and does not follow the documented schema.

### Lambda timeout mock

```json
{
  "Identifier": "timeout-customer-lookup",
  "Type": "OverrideSystemBehavior",
  "Parameters": {
    "ActionType": "OverrideSystemBehavior",
    "Behavior": {
      "Type": "FlowAction",
      "Properties": {
        "ActionType": "InvokeLambdaFunction",
        "ActionParameters": {
          "LambdaFunctionARN": "arn:aws:lambda:us-west-2:123456789012:function:customer-lookup"
        },
        "Strategy": {
          "Type": "MockResponse",
          "Response": {
            "Type": "Error",
            "Error": {
              "DelaySeconds": 8,
              "Value": "TimeLimitExceeded"
            }
          }
        }
      }
    }
  },
  "Transitions": {}
}
```

Use a timeout delay consistent with the flow action's invocation limit when the
timing itself matters.

## Test controls

Explicit termination:

```json
{
  "Identifier": "end-test",
  "Type": "TestControl",
  "Parameters": {
    "ActionType": "TestControl",
    "Command": { "Type": "EndTest" }
  },
  "Transitions": {}
}
```

Diagnostic data:

```json
{
  "Identifier": "log-routing-state",
  "Type": "TestControl",
  "Parameters": {
    "ActionType": "TestControl",
    "Command": {
      "Type": "LogData",
      "Properties": {
        "Expressions": {
          "contactId": "$.ContactId",
          "queueName": "$.Queue.Name"
        }
      }
    }
  },
  "Transitions": {}
}
```

Logged values appear in results but do not fail a test. Pair critical expectations
with `Assert`.
