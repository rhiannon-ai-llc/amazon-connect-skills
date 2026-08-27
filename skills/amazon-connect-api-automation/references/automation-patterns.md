# Amazon Connect automation patterns

Use these patterns for control-plane jobs. Replace operation names and fields
with the exact types from the installed SDK. The local AWS source for the limits
and workflows below is the August 26, 2026 (America/Chicago) Developer Guide snapshot; its validation artifacts were finalized after midnight UTC on August 27:

- [API best practices](../../../references/aws-docs/developer-guide/pages/0003-best-practices-connect-apis.md)
- [Attachments](../../../references/aws-docs/developer-guide/pages/0004-working-with-acps-api.md)
- [Outbound dial batches](../../../references/aws-docs/developer-guide/pages/0005-api-outbound-campaign-calls.md)
- [Eventual consistency](../../../references/aws-docs/developer-guide/pages/0006-eventual-consistency.md)

## Pagination without fan-out

AWS SDK for JavaScript v3 example:

```ts
import {
  ConnectClient,
  ListUsersCommand,
  type UserSummary,
} from "@aws-sdk/client-connect";

const connect = new ConnectClient({
  region: process.env.AWS_REGION,
  maxAttempts: 5,
  retryMode: "adaptive",
});

export async function listAllUsers(
  instanceId: string,
): Promise<UserSummary[]> {
  const users: UserSummary[] = [];
  let nextToken: string | undefined;

  do {
    const page = await connect.send(
      new ListUsersCommand({
        InstanceId: instanceId,
        MaxResults: 1000,
        ...(nextToken ? { NextToken: nextToken } : {}),
      }),
    );
    users.push(...(page.UserSummaryList ?? []));
    nextToken = page.NextToken;
  } while (nextToken);

  return users;
}
```

The token is opaque. Never persist it as a durable cursor: AWS documents a
24-hour lifetime. If a long inventory cannot complete in that window, restart
from the first page and deduplicate by resource ID.

For operations whose documented `MaxResults` is lower than 1,000, use that
operation-specific maximum. An SDK validation error is not a reason to retry.

## Bounded eventual-consistency polling

Do not use a fixed sleep followed by one read. Poll only the postcondition that
matters, with an elapsed-time deadline and jitter:

```ts
import {
  ConnectClient,
  DescribeQueueCommand,
  ResourceNotFoundException,
} from "@aws-sdk/client-connect";

const sleep = (ms: number) =>
  new Promise<void>((resolve) => setTimeout(resolve, ms));

export async function waitForQueueName(
  client: ConnectClient,
  instanceId: string,
  queueId: string,
  expectedName: string,
  timeoutMs = 60_000,
): Promise<void> {
  const deadline = Date.now() + timeoutMs;
  let attempt = 0;

  while (Date.now() < deadline) {
    attempt += 1;
    try {
      const response = await client.send(
        new DescribeQueueCommand({ InstanceId: instanceId, QueueId: queueId }),
      );
      if (response.Queue?.Name === expectedName) return;
    } catch (error) {
      // A just-created resource may briefly be absent. Authorization,
      // validation, and unrelated service errors must escape immediately.
      if (!(error instanceof ResourceNotFoundException)) throw error;
    }

    const cap = Math.min(5_000, 250 * 2 ** Math.min(attempt, 5));
    await sleep(Math.floor(Math.random() * cap));
  }

  throw new Error(
    `Queue ${queueId} did not converge to name ${JSON.stringify(expectedName)}`,
  );
}
```

Use the exact exception class exposed by the selected SDK. Some postconditions
need `Search*` because a create response may not expose the final identifier;
detect zero, one, and multiple matches explicitly.

## Reconciliation state machine

For each desired resource:

1. Normalize and validate input locally.
2. Find candidates using a stable ID, ARN, controlled tag, or migration map.
3. Fail on ambiguity; do not update the first name match.
4. If absent, create once and capture the returned ID/ARN.
5. If present, compare normalized mutable fields and issue the narrowest update.
6. Poll until the desired state is visible.
7. Record `{logicalKey, operation, resourceArn, requestId, outcome}` to a durable
   checkpoint without secrets or customer content.

Deletion is a separate phase. Compute `actual - desired`, show the explicit
targets and dependency consequences, and delete only when the user's requested
mode includes pruning.

Across instances, maintain a mapping such as:

```json
{
  "sourceInstanceArn": "arn:aws:connect:us-east-1:111111111111:instance/source",
  "targetInstanceArn": "arn:aws:connect:us-west-2:222222222222:instance/target",
  "resources": {
    "queue/source-id": "queue/target-id",
    "hours-of-operation/source-id": "hours-of-operation/target-id",
    "contact-flow/source-id": "contact-flow/target-id"
  }
}
```

Do not copy source ARNs into target flow content. Rewrite dependencies through
the mapping and stop if a referenced resource has no target.

## Throttling model

- HTTP 429 is the public API throttling signal.
- Limits apply separately to each API but are shared by the AWS account in a
  Region; another instance or workload can consume the same bucket.
- Burst capacity is not a sustainable request rate.
- Use SDK jittered backoff, bounded concurrency, and an overall job deadline.
- Preserve work checkpoints so a quota or service interruption does not require
  replaying successful mutations.
- If a quota increase is genuinely required, first measure current request rate,
  resource volume, duration at the default rate, and the requested rate. AWS notes
  that large increases can take weeks and worldwide increases can take months.

## Three-phase attachment upload

Participant Service chat upload (browser-side token shown only as an injected
value; never log it):

```ts
type StartUpload = {
  AttachmentId: string;
  UploadMetadata: {
    Url: string;
    HeadersToInclude: Record<string, string>;
  };
};

async function uploadChatAttachment(
  participantEndpoint: string,
  connectionToken: string,
  file: File,
): Promise<string> {
  const authHeaders = {
    "Content-Type": "application/json",
    "X-Amz-Bearer": connectionToken,
  };

  const startedResponse = await fetch(
    `${participantEndpoint}/participant/start-attachment-upload`,
    {
      method: "POST",
      headers: authHeaders,
      body: JSON.stringify({
        AttachmentName: file.name,
        AttachmentSizeInBytes: file.size,
        ContentType: file.type,
      }),
    },
  );
  if (!startedResponse.ok) throw new Error("StartAttachmentUpload failed");
  const started = (await startedResponse.json()) as StartUpload;

  const put = await fetch(started.UploadMetadata.Url, {
    method: "PUT",
    headers: started.UploadMetadata.HeadersToInclude,
    body: file,
  });
  if (!put.ok) throw new Error("Presigned attachment PUT failed");

  const completed = await fetch(
    `${participantEndpoint}/participant/complete-attachment-upload`,
    {
      method: "POST",
      headers: authHeaders,
      body: JSON.stringify({ AttachmentIds: [started.AttachmentId] }),
    },
  );
  if (!completed.ok) throw new Error("CompleteAttachmentUpload failed");
  return started.AttachmentId;
}
```

The endpoint path is environment/client dependent; use the participant client's
actual endpoint rather than hard-coding the illustrative path. The invariant is
the sequence and exact returned upload headers. Do not add an application content
type to the presigned PUT unless it is among `HeadersToInclude`.

For Connect attached files, use `StartAttachedFileUpload`, PUT bytes to the
returned URL with returned headers, and call `CompleteAttachedFileUpload`. When
the target entity is a Case, the caller also needs `cases:CreateRelatedItem`.

## Outbound campaign ingestion

1. Start the campaign with `StartCampaign` before sending records.
2. Use a unique client-side record key so results can be reconciled.
3. Set each `DialRequest.expirationTime` in the future, allowing minutes for the
   dialer to obtain agent and telecom capacity.
4. Classify each batch item result:
   - `InvalidInput`: repair the record; do not retry unchanged.
   - `RequestThrottled`: stop feeding, wait for capacity, and retry later.
   - `UnknownError`: bounded retry with jitter.
5. Track disposition from contact records or events via `DisconnectReason`;
   distinguish successful dial, expected expiry, and system/telecom failure.

Do not equate an accepted dial request with a completed call.
