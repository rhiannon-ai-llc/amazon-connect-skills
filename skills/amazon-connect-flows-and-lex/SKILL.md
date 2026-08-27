---
name: amazon-connect-flows-and-lex
description: Design, implement, review, and troubleshoot Amazon Connect flows, modules, attributes, Lambda invocations, prompts, queues, error branches, and Amazon Lex integrations. Use for visual flow logic and channel behavior; use flow-language or testing-language skills for low-level JSON schema work.
---

# Build Connect flows and Lex experiences

Model flows as typed, channel-dependent state machines. Make every external dependency, timeout, stored attribute, failure branch, and published-version transition visible.

## Route the task

- Read [flow engineering](references/operations.md#flow-engineering) for lifecycle, modules, logs, import/export, rollback, and deployment.
- Read [attributes and Lambda](references/operations.md#attributes-and-lambda) before using JSONPath, external values, or asynchronous functions.
- Read [Lex integration](references/operations.md#lex-integration) for bot aliases, locales, input handling, fallbacks, and fulfillment.
- Read [channel support and failure design](references/operations.md#channel-support-and-failure-design) whenever a flow is shared by voice, chat, task, SMS, or email.
- Use <code>$amazon-connect-flow-language</code> for exact flow JSON and <code>$amazon-connect-test-and-simulate</code> for service-side simulation.

## Preserve these invariants

- Flow block support differs by channel. A visually valid flow can take an error branch, become a no-op, or report success without customer-visible output on another channel.
- Synchronous Lambda execution is limited to 8 seconds; asynchronous invocation can wait up to 60 seconds and requires a Wait block followed by Load Lambda Result.
- Each Lambda call overwrites the <code>$.External</code> namespace. Copy values that must survive into user-defined contact attributes.
- Contact attributes are strings. Stringify numeric and Boolean Lambda results before relying on them in later comparisons.
- Choose the Lambda response validation shape deliberately: STRING_MAP is flat string data; JSON supports nested results.
- Special-character attribute keys require bracket and single-quote JSONPath notation.
- A draft is not a published flow. Preserve version IDs and a tested prior version for rollback.

## Deliverable

Provide the flow graph, channel matrix, exact attributes and namespaces, integration contracts, timeout and retry behavior, every non-success branch, importable configuration when requested, test cases, logging plan, and safe publish/rollback procedure.

Publishing, associating, or replacing a production flow requires an explicit instance and authorization.

## Sources

- [Focused flows, Lambda, and Lex operations](references/operations.md)
- [Complete owned-page source map](references/source-map.md)
- [Raw flow block catalog](../../references/aws-docs/administrator-guide/pages/0309-flow-block-definitions.md)
- [Complete Administrator Guide navigation](../../references/aws-docs/administrator-guide/nav-tree.md)
