# Rules, evaluations, recordings, and operations

This reference owns the lifecycle around conversational analytics Rules and
quality management. The exact Rule condition language belongs to
`$amazon-connect-rules-language`.

## Rules are prospective automation

Conversational analytics Rules can categorize a contact, alert supervisors,
send email, emit a custom EventBridge event, create/end tasks, create/update a
case, or submit an automated evaluation. Build them event-first:

1. select the exact trigger and channel/mode;
2. author its condition with `$amazon-connect-rules-language`;
3. configure actions with concrete IDs/ARNs and least privilege;
4. activate it before the test contact begins; and
5. confirm both analysis and the downstream action.

Rules apply only to new contacts analyzed after the rule is created. They cannot
run retroactively over stored conversations. A category/rule failure and a rule
action failure are separate observability paths.

## Analysis and action failure events

Analysis failures use EventBridge source `aws.connect` and detail type
`conversational analytics Analysis State Change` in the local snapshot:

```json
{
  "source": "aws.connect",
  "detail-type": "conversational analytics Analysis State Change",
  "detail": {
    "instance": "arn:aws:connect:us-east-1:123456789012:instance/instance-id",
    "contact": "arn:aws:connect:us-east-1:123456789012:instance/instance-id/contact/contact-id",
    "channel": "VOICE",
    "state": "FAILED",
    "reasonCode": "RECORDING_FILE_CANNOT_BE_READ"
  }
}
```

Other documented reasons include invalid analysis configuration, too-small,
too-large, invalid, empty, and unsupported-sample-rate recordings. These events
are best effort; also alarm when expected S3/Kinesis completion misses its SLO.

Rule action failures use an EventBridge payload such as:

```json
{
  "source": "aws.connect",
  "detail-type": "Amazon Connect Rules Action Execution Failed",
  "detail": {
    "ruleId": "rule-id",
    "actionType": "CREATE_TASK",
    "triggerEvent": "POST_CALL",
    "instanceArn": "arn:aws:connect:us-east-1:123456789012:instance/instance-id",
    "reasonCode": "ResourceNotFoundException",
    "error": "ContactFlowId provided does not belong to connect instance",
    "additionalInfo": "{...serialized downstream error...}"
  }
}
```

Never log `additionalInfo` blindly; parse to a size limit and redact sensitive
values. Supported action/trigger sets can change, so match the target account's
actual events and quarantine unknown values.

## Automated evaluation lifecycle

An evaluation form is versioned configuration. Activate the intended version,
tag it for ownership, and record its ID/version with every result. Generative AI
answers can include justification and transcript references, but remain model
output that requires evaluation criteria, accuracy testing, and human escalation.

A server-side evaluation start in AWS SDK v3:

```ts
import {
  ConnectClient,
  DescribeContactEvaluationCommand,
  StartContactEvaluationCommand,
} from "@aws-sdk/client-connect";

const connect = new ConnectClient({ region: process.env.AWS_REGION! });
const started = await connect.send(new StartContactEvaluationCommand({
  InstanceId: process.env.CONNECT_INSTANCE_ID!,
  ContactId: "contact-id",
  EvaluationFormId: "active-form-id",
  AutoEvaluationConfiguration: { Enabled: true },
  ClientToken: "evaluation/contact-id/active-form-id/v3",
  Tags: { Workload: "quality-automation" },
}));
if (!started.EvaluationId) throw new Error("evaluation ID missing");

const result = await connect.send(new DescribeContactEvaluationCommand({
  InstanceId: process.env.CONNECT_INSTANCE_ID!,
  EvaluationId: started.EvaluationId,
}));
```

Use the identical `ClientToken` only for an identical contact/form logical request.
Do not mark `DRAFT` as failed: it commonly represents an evaluation that has just
started. A robust state mapper considers both evaluation status and
`Metadata.AutoEvaluation.AutoEvaluationStatus`:

```ts
function evaluationState(status?: string, auto?: string) {
  if (auto === "FAILED") return "failed";
  if (status === "SUBMITTED" && auto === "SUCCEEDED") return "completed";
  if (auto === "IN_PROGRESS" || status === "DRAFT") return "in_progress";
  if (status === "SUBMITTED") return "completed"; // manual/non-auto path
  return "pending";
}
```

The bundled [AI Agents Lab field guide](../../../references/repositories/ai-agents-lab-field-guide.md#automated-evaluations),
derived from repository source `ai-agents-lab-amazon-connect/src/evaluations/evaluation-poller.ts`,
starts at bounded concurrency, backs off throttled starts with jitter, polls in
batches, honors cancellation, and requires terminal status for every evaluation.
Adopt the pattern; tune intervals/concurrency from current quotas rather than
copying constants blindly.

### Evaluation failure events

Subscribe to `Contact Lens Automated Evaluation Submission Failed` and
`Contact Lens Evaluation Export Failed` from `aws.connect`. A submission failure
contains contact, instance, form, reason, and message:

```json
{
  "detail-type": "Contact Lens Automated Evaluation Submission Failed",
  "source": "aws.connect",
  "detail": {
    "version": "1.0.0",
    "metadata": {
      "contactId": "contact-id",
      "instanceId": "instance-id",
      "formId": "form-id"
    },
    "data": {
      "reasonCode": "ANALYSIS_FILE_ERROR",
      "message": "Automated contact evaluation submission failed due to an analysis file error."
    }
  }
}
```

Submission reasons include `AUTOMATED_SUBMISSION_FAILED`, `ANALYSIS_FILE_ERROR`,
`INTERNAL_SERVER_ERROR`, and `QUOTA_EXCEEDED_ERROR`. Export failures distinguish
S3 access, missing storage configuration, and internal errors. Route retryable
conditions through bounded retry; configuration and permission errors need a
human-owned remediation queue.

## Sampling and auditability

Random sampling supports up to a five-week contact window in the snapshot. Filters
can require analysis/transcript, audio/screen recording, duration, and unevaluated
status. Sampling filters can introduce bias, so retain and audit the criteria.
Creating draft evaluations is required to retrieve the sample later, and saved
samples are specific to the user who generated them.

For external back-office activities, create a completed `TASK` contact with
`InitiationMethod: API`, the responsible Connect user ARN, searchable attributes,
and safe references to the source system. Searchability settings apply only to
contacts created after the setting is configured. Use a stable client token and
do not put sensitive customer data into a free-form description merely for search.

## Screen recording has a multi-stage state

`Screen Recording Status Changed` events from `aws.connect` use:

- `INITIATED`: contact accepted; recording may not have started yet.
- `COMPLETED`: desktop recording ended; upload is not proven.
- `PUBLISHED`: S3 upload succeeded and location/size/duration are available.
- `FAILED`: includes best-effort client/service failure information.

Use `detail.eventDeduplicationId` for durable dedupe. Alert when `INITIATED` lacks a
terminal event or when `COMPLETED` lacks `PUBLISHED` within the upload SLO. Client
failures include application not running, unsupported OS, authentication/network
issues, multiple CCP interaction, and configuration errors. Do not treat a valid
contact recording as proof that screen recording exists.

## Permissions and data protection

- Separate permissions for conversational analytics, contact search, recordings,
  evaluation forms, performing evaluations, coaching, sampling, and exports.
- Tag-based access on evaluation resources must be tested with both allowed and
  denied principals. IAM for automation and Connect security profiles for users
  are separate planes.
- Protect transcript, raw/redacted recording, screen recording, evaluation answers,
  justifications, and coaching data with narrowly scoped IAM/KMS and retention.
- S3 Object Lock can make recordings immutable; treat that as a retention/legal
  design decision, not merely an implementation flag.
- Generated summaries, semantic matches, extracted facts, and generative evaluation
  answers must not directly authorize payments, identity changes, or disciplinary
  action without an explicit confidence/human policy.

## Production telemetry and acceptance

Measure by channel and mode:

- contacts expected versus contacts analyzed;
- time to first segment, completion, and S3 object;
- `FAILED` reasons and output timeouts;
- Kinesis iterator age, throttles, consumer lag, duplicate/replay and parse errors;
- rule matched/action succeeded/action failed counts;
- evaluation start latency, terminal latency, failure reason, and S3 export status;
- screen recording transitions and publish latency;
- redacted/raw access and deletion completion.

Acceptance test each intended channel with controlled phrases and a unique contact
ID. Verify the flow configuration, STARTED/SEGMENTS/terminal sequence or S3 object,
participant-role mapping, category/sentiment/summary as non-deterministic output,
Rules side effect, redacted artifact policy, evaluation terminal state, and alarm
path. Record actual IDs/timestamps and never claim semantic-model exactness from a
single sample.

## Authoritative local pages

- [Rules overview](../../../references/aws-docs/administrator-guide/pages/0657-create-rules-with-conversational-analytics.md)
- [Rules affect new contacts only](../../../references/aws-docs/administrator-guide/pages/0675-rules-are-applied-to-new-contacts.md)
- [Analysis failure events](../../../references/aws-docs/administrator-guide/pages/0676-error-notifications-when-conversational-analytics-can-t-analyze-a-contact.md)
- [Rule-action failures](../../../references/aws-docs/administrator-guide/pages/0677-error-notifications-when-connect-customer-rules-action-fails-to-run.md)
- [Generative evaluations](../../../references/aws-docs/administrator-guide/pages/0712-evaluate-performance-using-generative-ai.md)
- [Random sampling](../../../references/aws-docs/administrator-guide/pages/0719-random-sampling-of-contacts-for-evaluation.md)
- [Evaluation failures](../../../references/aws-docs/administrator-guide/pages/0725-monitor-evaluation-failure-events.md)
- [External activities](../../../references/aws-docs/administrator-guide/pages/0727-evaluate-activities-performed-outside-of-connect-customer.md)
- [Screen recording events](../../../references/aws-docs/administrator-guide/pages/0738-use-amazon-eventbridge-events-to-track-screen-recording-status.md)
