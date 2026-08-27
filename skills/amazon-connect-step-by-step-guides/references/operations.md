# Step-by-step guides and view operations

A guide is a flow-driven agent UI. It has a contact lifecycle, consumes capacity, produces transcript/output data, and can invoke downstream systems.

## Guide architecture

~~~text
customer/contact event
  -> Set event flow or DefaultFlowForAgentUI/DisconnectFlowForAgentUI
  -> guide flow
  -> Show view
       inputs <- contact attributes / Lambda / data table
       action -> flow branch
       output -> $.Views.ViewResultData
  -> Set contact attributes / Lambda / next view / end
~~~

The guide uses a separate chat contact/contact record. The default and disconnect flow behavior can cause one guide to consume two active chat contacts. Raise routing-profile chat concurrency deliberately and test its effect on ordinary chat capacity.

Builders need Channels and flows - Views plus flow create/edit permissions. Agents need Agent Applications - Custom views. Component actions can require additional security-profile permissions.

Sources: [guide overview](../../../references/aws-docs/administrator-guide/pages/0566-step-by-step-guides.md), [enable guides and permissions](../../../references/aws-docs/administrator-guide/pages/0567-enable-step-by-step-guides.md), [Show view block](../../../references/aws-docs/administrator-guide/pages/0359-show-view.md).

## View contracts

### Custom view creation

Create only a published version for production selection:

~~~bash
aws connect create-view \
  --name CustomerManagedCardsNoContainer \
  --status PUBLISHED \
  --content file://view-content.json \
  --instance-id INSTANCE_ID \
  --region REGION
~~~

The content envelope:

~~~json
{
  "Template": "<stringified-template-json>",
  "Actions": ["CardSelected", "Skip"]
}
~~~

<code>Template</code> is a JSON string in the API payload, not a nested object. Keep an unstringified source file and generate the API payload mechanically.

Compact unstringified template:

~~~json
{
  "Head": {
    "Title": "Select outcome",
    "Configuration": {"Layout": {"Columns": ["10", "2"]}}
  },
  "Body": [
    {
      "_id": "case-card",
      "Type": "Card",
      "Props": {
        "Id": "case",
        "Heading": "$.CaseHeading",
        "Description": "Open the associated case",
        "Action": "CardSelected"
      },
      "Content": []
    },
    {
      "_id": "skip",
      "Type": "Button",
      "Props": {"Action": "Skip"},
      "Content": ["Skip"]
    }
  ]
}
~~~

The input contract requires <code>CaseHeading</code>. Show view action becomes a flow branch, and output is exposed at <code>$.Views.ViewResultData</code>.

Output:

~~~json
{
  "Action": "CardSelected",
  "Output": {
    "Heading": "Case",
    "Id": "case"
  }
}
~~~

Form difference:

~~~text
AWS-managed Form: $.Views.ViewResultData.FormData.email
custom form:      $.Views.ViewResultData.email
~~~

Only published view versions appear in Show view.

Sources: [custom views](../../../references/aws-docs/administrator-guide/pages/0570-custom-views.md), [managed views](../../../references/aws-docs/administrator-guide/pages/0571-aws-managed-views.md), [save/publish](../../../references/aws-docs/administrator-guide/pages/0579-save-and-publish-views-to-use-in-a-step-by-step-guide.md), [UI components](../../../references/aws-docs/administrator-guide/pages/0575-ui-component-library.md).

### Runtime data

For complex inputs:

~~~text
Invoke Lambda
  -> validate JSON response
  -> copy durable scalar values to $.Attributes if needed
  -> Show view input from $.External or $.Attributes
~~~

Every later Lambda call overwrites <code>$.External</code>. Do not insert another Lambda between data production and view rendering unless values were copied.

Define:

~~~yaml
view_input:
  CaseHeading: {source: "$.Attributes.caseHeading", required: true}
  CustomerId: {source: "$.CustomerProfile.CustomerId", required: false}
view_actions:
  CardSelected: {output: [Id, Heading], branch: open-case}
  Skip: {output: [action], branch: continue-without-case}
invalid_input: render-safe-error-view
timeout: route-to-manual-workflow
~~~

Source: [view resource](../../../references/aws-docs/administrator-guide/pages/0569-view-resource.md).

## Invocation patterns

### At contact offer

<code>DefaultFlowForAgentUI</code> starts when a contact is offered, not accepted. Design for:

- agent never accepts;
- offer times out or is rejected;
- view initializes before the agent is ready;
- contact transfers and a new agent receives a new leg;
- sensitive data appears before acceptance.

Source: [invoke at contact start](../../../references/aws-docs/administrator-guide/pages/0585-invoke-a-guide-at-the-start-of-a-contact.md).

### After-contact disposition

Flow:

~~~text
before contact ends:
  Set contact attribute DisconnectFlowForAgentUI = disposition-flow-id

disconnect flow:
  Show view Form(disposition, notes)
    Submit -> Set contact attributes
              dispositionCode = $.Views.ViewResultData.FormData.disposition
            optional Lambda persist
            end
    Cancel/timeout -> explicit fallback
~~~

Set the attribute before contact end. Test the exact managed/custom form output path.

Source: [disposition codes](../../../references/aws-docs/administrator-guide/pages/0588-enable-agents-to-enter-disposition-codes.md).

### Chat deployment

Hosted chat must include interactive content types and allow the <code>/views/renderer/</code> path. Validate customer widget CSP/domain configuration and interactive-content handling. The guide contact is not the same as the customer's chat contact.

Source: [guides in chat](../../../references/aws-docs/administrator-guide/pages/0586-deploy-step-by-step-guides-in-chats.md).

### Screen pop

Third-party application name matching is exact, including whitespace. Define domain/path behavior and ensure the app is assigned and initialized before a view action tries to open it.

Source: [screen pop](../../../references/aws-docs/administrator-guide/pages/0581-use-screen-pop-functionality-of-third-party-applications.md).

### Conditional UI

Conditions can control visibility, default values, required state, disabled state, and options. Design a deterministic fallback for missing/invalid input. Avoid hiding a required field while leaving it required.

Source: [conditional views](../../../references/aws-docs/administrator-guide/pages/0584-conditional-uis-on-views.md).

## Privacy and validation

Agent-entered guide values go to the transcript by default. Configure conversational-analytics sensitive-data redaction before collecting PII. Redaction is not a substitute for avoiding unnecessary collection.

Classify each field:

| Class | Example | Handling |
|---|---|---|
| routing-safe | reason code | contact attribute okay |
| customer identifier | account ID | minimize, encrypt, restrict logs |
| sensitive PII | government ID | avoid or redact; secure workflow |
| secret/authenticator | password/OTP | never ordinary view/contact attribute |

UI-builder sample data is preview-only. It is not delivered at runtime. Test views with actual flow inputs and missing/empty variants.

Validation matrix:

- every action/branch;
- missing, null, empty, oversized, and unexpected input;
- managed versus custom Form output path;
- draft versus published version;
- assigned versus unassigned agent;
- insufficient component permission;
- offer rejected/timeout;
- contact transfer;
- chat concurrency impact;
- app not initialized/screen-pop failure;
- transcript redaction;
- Lambda timeout/error;
- rollback to prior published view/flow.

Sources: [sample data](../../../references/aws-docs/administrator-guide/pages/0582-use-sample-data-to-preview-your-view.md), [PII redaction](../../../references/aws-docs/administrator-guide/pages/0589-pii-redaction.md), [smart ACW guide sample](../../../references/aws-docs/administrator-guide/pages/0568-enable-smart-default-guides-for-after-contact-work.md).
