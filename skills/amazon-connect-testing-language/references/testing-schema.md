# Testing language schema and graph

Authoritative local sources:

- [Language purpose](../../../references/aws-docs/developer-guide/pages/0123-testing-language.md)
- [Concepts and actors](../../../references/aws-docs/developer-guide/pages/0124-testing-language-concepts.md)
- [AWS full example](../../../references/aws-docs/developer-guide/pages/0125-testing-language-example.md)
- [Observation object](../../../references/aws-docs/developer-guide/pages/0126-testing-language-observations.md)

## Root and observation shape

```json
{
  "Version": "2019-10-30",
  "Metadata": {},
  "Observations": [
    {
      "Identifier": "observation-id",
      "Event": {
        "Identifier": "event-id",
        "Type": "TestInitiated",
        "Actor": "System",
        "Properties": {}
      },
      "Actions": [],
      "Usage": {
        "Type": "Exactly",
        "Times": 1
      },
      "Transitions": {
        "NextObservations": []
      }
    }
  ]
}
```

`Usage` is optional. Its type values are case-sensitive: `Exactly`, `AtLeast`,
`AtMost`, and `Always`; omit `Times` only for `Always`.

## Complete deterministic scenario

This strict JSON sets an hours-of-operation override before execution, observes
a welcome prompt, supplies DTMF, observes a queue transfer, asserts queue state,
and ends the test.

```json
{
  "Version": "2019-10-30",
  "Metadata": {
    "Purpose": "Route option 1 to Basic Queue while in hours"
  },
  "Observations": [
    {
      "Identifier": "setup",
      "Event": {
        "Identifier": "event-test-started",
        "Type": "TestInitiated",
        "Actor": "System",
        "Properties": {}
      },
      "Actions": [
        {
          "Identifier": "mock-hours",
          "Type": "OverrideSystemBehavior",
          "Parameters": {
            "ActionType": "OverrideSystemBehavior",
            "Behavior": {
              "Type": "FlowAction",
              "Properties": {
                "ActionType": "CheckHoursOfOperation",
                "ActionParameters": {
                  "HoursOfOperationId": "arn:aws:connect:us-west-2:123456789012:instance/11111111-2222-3333-4444-555555555555/operating-hours/aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
                },
                "Strategy": {
                  "Type": "MockResponse",
                  "Response": {
                    "Type": "ExecutionResult",
                    "ExecutionResult": {
                      "Value": "InHours"
                    }
                  }
                }
              }
            }
          },
          "Transitions": {}
        }
      ],
      "Usage": {
        "Type": "Exactly",
        "Times": 1
      },
      "Transitions": {
        "NextObservations": ["welcome"]
      }
    },
    {
      "Identifier": "welcome",
      "Event": {
        "Identifier": "event-welcome",
        "Type": "MessageReceived",
        "Actor": "System",
        "Properties": {
          "Text": "Press 1 to be connected",
          "MatchingCriteria": {
            "Type": "Inclusion"
          }
        }
      },
      "Actions": [
        {
          "Identifier": "press-one",
          "Type": "SendInstruction",
          "Parameters": {
            "ActionType": "SendInstruction",
            "Actor": "Customer",
            "Instruction": {
              "Type": "DtmfInput",
              "Properties": {
                "Value": "1"
              }
            }
          },
          "Transitions": {}
        }
      ],
      "Usage": {
        "Type": "Exactly",
        "Times": 1
      },
      "Transitions": {
        "NextObservations": ["queue-transfer"]
      }
    },
    {
      "Identifier": "queue-transfer",
      "Event": {
        "Identifier": "event-queue-transfer",
        "Type": "FlowActionStarted",
        "Actor": "System",
        "Properties": {
          "ActionType": "TransferContactToQueue",
          "ActionParameters": {
            "QueueId": "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
          }
        }
      },
      "Actions": [
        {
          "Identifier": "assert-queue",
          "Type": "Assert",
          "Parameters": {
            "Namespace": "$.Queue.Name",
            "Operator": "Equals",
            "Operand": "Basic Queue"
          },
          "Transitions": {
            "NextAction": "end-test"
          }
        },
        {
          "Identifier": "end-test",
          "Type": "TestControl",
          "Parameters": {
            "ActionType": "TestControl",
            "Command": {
              "Type": "EndTest"
            }
          },
          "Transitions": {}
        }
      ],
      "Usage": {
        "Type": "Exactly",
        "Times": 1
      },
      "Transitions": {
        "NextObservations": []
      }
    }
  ]
}
```

Replace all example ARNs/IDs with resources from the target instance. The mock
matches both `ActionType` and its identifying parameters; a stale hours ID means
the intended action may not be intercepted.

## Structural validator

Maintain separate symbol tables:

- observation IDs;
- event IDs (required for UI rendering and best kept globally unique);
- action IDs within each observation or globally if the target API requires it.

Validation algorithm:

1. Parse strict JSON and require version `2019-10-30`.
2. Reject duplicate observation IDs.
3. For every `NextObservations` member, require an observation target.
4. Within each observation, map action IDs and require every `NextAction` target
   to be in that action array.
5. Traverse observations from the initial/test-initiated observation; report
   unreachable observations and cycles.
6. Validate `Usage`: `Times` is an integer count for `Exactly`, `AtLeast`, and
   `AtMost` (apply any tighter current service-model range); omit it for `Always`.
7. Validate event/action discriminated unions, not just generic object fields.
8. Require a credible terminating route and identify observations that can wait
   forever for an event the flow cannot emit.

## Test trace review

Render the scenario before execution:

```text
TestInitiated(System)
  -> mock CheckHoursOfOperation = InHours
  -> MessageReceived(System, inclusion "Press 1")
  -> DtmfInput(Customer, "1")
  -> FlowActionStarted(System, TransferContactToQueue)
  -> assert $.Queue.Name == "Basic Queue"
  -> EndTest
```

Compare this trace with the production Flow JSON. It reveals action-name drift,
wrong resource selectors, missing customer responses, and tests that assert state
before the flow can establish it.
