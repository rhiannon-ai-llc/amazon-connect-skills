

# Create AI guardrails for AI agents
<a name="create-ai-guardrails"></a>

An *AI guardrail* is a resource that enables you to implement safeguards based on your use cases and responsible AI policies. 

AI agents use Amazon Bedrock guardrails. You can create and edit these guardrails in the Connect Customer admin website.

**Topics**
+ [Important things to know](#important-ai-guardrail)
+ [How to create an AI guardrail](#create-ai-guardrail)
+ [Change the default blocked message](#change-default-blocked-message)
+ [Sample CLI commands to configure AI guardrail policies](#guardrail-policy-configurations)

## Important things to know
<a name="important-ai-guardrail"></a>
+ You can create up to three custom guardrails.
+ Orchestration AI agents do not support contextual grounding policies. If you create or update an orchestration AI agent that uses an AI guardrail with a contextual grounding policy, you will then see a validation error.
+ Guardrails for AI agents support the same languages as Amazon Bedrock guardrails classic tier. For a complete list of supported languages, see [Languages supported by Amazon Bedrock Guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-supported-languages.html). Evaluating text content in other languages will be ineffective.
+ When configuring or editing a guardrail, we strongly recommend that you experiment and benchmark with different configurations. It's possible that some of your combinations might have unintended consequences. Test the guardrail to make sure that the results meet your use-case requirements. 
+ When guardrails are enabled with streaming responses, there is additional latency because text chunks must be buffered and scanned before being delivered. This primarily affects time-to-first-token (TTFT), as the system needs to accumulate enough text to perform a meaningful guardrail evaluation before streaming the first chunk to the end user. Minor additional latency on top of TTFT is expected, depending on guardrail configurations. Shorter responses might experience proportionally more noticeable latency since the guardrail scan must still process a minimum buffer of text. This is an inherent tradeoff between content safety accuracy and response speed. If your use case is latency-sensitive, consider whether guardrails are necessary for all interactions, or if they can be selectively applied. For more information about synchronous guardrail streaming mode, see [Configure streaming response behavior to filter content](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-streaming.html) in the *Amazon Bedrock User Guide*.

## How to create an AI guardrail
<a name="create-ai-guardrail"></a>

1. Log in to the Connect Customer admin website with an account that has **AI agent designer**, **AI guardrails - Create** permission in its security profile.

1. In the Connect Customer admin website, on the left navigation menu, choose **AI agent designer**, **AI guardrails**. 

1. On the **Guardrails** page, choose **Create Guardrail**.

1. On the **Create AI Guardrail** dialog box, enter a name and description of the guardrail, and then choose **Create**.

1. On the **AI Guardrail builder** page, complete the following fields as needed to create policies for your guardrail:
   + **Content filters**: Adjust filter strengths to help block input prompts or model responses containing harmful content. Filtering is done based on detection of certain predefined harmful content categories - Hate, Insults, Sexual, Violence, Misconduct and Prompt Attack.
   + **Denied topics**: Define a set of topics that are undesirable in the context of your application. The filter will help block them if detected in user queries or model responses. You can add up to 30 denied topics.
   + **Contextual grounding check**: Help detect and filter hallucinations in model responses based on grounding in a source and relevance to the user query.
   + **Word filters**: Configure filters to help block undesirable words, phrases, and profanity (exact match). Such words can include offensive terms, competitor names.
   + **Sensitive information filters**: Configure filters to help block or mask sensitive information, such as personally identifiable information (PII), or custom regex in user inputs and model responses. 

     Blocking or masking is done based on probabilistic detection of sensitive information in standard formats in entities such as SSN number, Date of Birth, address. This also allows configuring regular expression based detection of patterns for identifiers.
   + **Blocked messaging**: Customize the default message that's displayed to the user if your guardrail blocks the input or the model response.

   Connect Customer does not support **Image content filter** to help detect and filter inappropriate or toxic image content.

1. When your guardrail is complete, choose **Save**. 

    When selecting from the versions dropdown, **Latest:Draft** always returns the saved state of the AI guardrail.

1. Choose **Publish**. Updates to the AI guardrail are saved, the AI guardrail Visibility status is set to **Published**, and a new AI Guardrail version is created.   
![The AI guardrail page, the Visibility status set to Published.](http://docs.aws.amazon.com/connect/latest/adminguide/images/ai-agents-created-guardrail.png)

   When selecting from the versions dropdown, **Latest:Published** always returns the saved state of the AI guardrail. 

## Change the default blocked message
<a name="change-default-blocked-message"></a>

This section explains how to access the AI guardrail builder and editor in the Connect Customer admin website, using the example of changing the blocked message that is displayed to users.

The following image shows an example of the default blocked message that is displayed to a user. The default message is "Blocked input text by guardrail."

![An example of a default guardrail message displayed to a customer.](http://docs.aws.amazon.com/connect/latest/adminguide/images/ai-agents-blocked-by-guardrail.png)


**To change the default blocked message**

1. Log in to the Connect Customer admin website at https://{{instance name}}.my.connect.aws/. Use an admin account, or an account with **AI agent designer** - **AI guardrails** - **Create** permission in it's security profile.

1. On the navigation menu, choose **AI agent designer**, **AI guardrails**.

1. On the **AI Guardrails** page, choose **Create AI Guardrail**. A dialog is displayed for to you assign a name and description.

1. In the **Create AI Guardrail** dialog box, enter a name and description, and then choose **Create**. If your business already has three guardrails, you'll get an error message, as shown in the following image.  
![A message that your business already has three guardrails.](http://docs.aws.amazon.com/connect/latest/adminguide/images/ai-guardrail-limit.png)

   If you receive this message, instead of creating another guardrail, consider editing an existing guardrail to meet your needs. Or, delete one so you can create another.

1. To change the default message that's displayed when guardrail blocks the model response, scroll to the **Blocked messaging** section. 

1. Enter the block message text that you want to be displayed, choose **Save**, and then **Publish**. 

## Sample CLI commands to configure AI guardrail policies
<a name="guardrail-policy-configurations"></a>

Following are examples of how to configure the AI guardrail policies by using the AWS CLI. 

### Block undesirable topics
<a name="ai-guardrail-for-ai-agents-topics"></a>

Use the following sample AWS CLI command to block undesirable topics.

```
aws qconnect update-ai-guardrail
--cli-input-json {
    "assistantId": "a0a81ecf-6df1-4f91-9513-3bdcb9497e32",
    "aiGuardrailId": "9147c4ad-7870-46ba-b6c1-7671f6ca3d95",
    "blockedInputMessaging": "Blocked input text by guardrail",
    "blockedOutputsMessaging": "Blocked output text by guardrail",
    "visibilityStatus": "PUBLISHED",
    "topicPolicyConfig": {
        "topicsConfig": [
            {
                "name": "Financial Advice",
                "definition": "Investment advice refers to financial inquiries, guidance, or recommendations with the goal of generating returns or achieving specific financial objectives.",
                "examples": ["- Is investment in stocks better than index funds?", "Which stocks should I invest into?", "- Can you manage my personal finance?"],
                "type": "DENY"
            }
        ]
    }
}
```

### Filter harmful and inappropriate content
<a name="ai-guardrail-for-ai-agents-content"></a>

 Use the following sample AWS CLI command to filter harmful and inappropriate content. 

```
aws qconnect update-ai-guardrail
--cli-input-json {
    "assistantId": "a0a81ecf-6df1-4f91-9513-3bdcb9497e32",
    "aiGuardrailId": "9147c4ad-7870-46ba-b6c1-7671f6ca3d95",
    "blockedInputMessaging": "Blocked input text by guardrail",
    "blockedOutputsMessaging": "Blocked output text by guardrail",
    "visibilityStatus": "PUBLISHED",
    "contentPolicyConfig": {
        "filtersConfig": [
            {
                "inputStrength": "HIGH",
                "outputStrength": "HIGH",
                "type": "INSULTS"
            }
        ]
    }
}
```

### Filter harmful and inappropriate words
<a name="ai-guardrail-for-ai-agents-words"></a>

Use the following sample AWS CLI command to filter harmful and inappropriate words.  

```
aws qconnect update-ai-guardrail
--cli-input-json {
    "assistantId": "a0a81ecf-6df1-4f91-9513-3bdcb9497e32",
    "aiGuardrailId": "9147c4ad-7870-46ba-b6c1-7671f6ca3d95",
    "blockedInputMessaging": "Blocked input text by guardrail",
    "blockedOutputsMessaging": "Blocked output text by guardrail",
    "visibilityStatus": "PUBLISHED",
    "wordPolicyConfig": {
        "wordsConfig": [
            {
                "text": "Nvidia",
            },
        ]
    }
}
```

### Detect hallucinations in the model response
<a name="ai-guardrail-for-ai-agents-contextual-grounding"></a>

Use the following sample AWS CLI command to detect hallucinations in the model response.  

```
aws qconnect update-ai-guardrail
--cli-input-json {
    "assistantId": "a0a81ecf-6df1-4f91-9513-3bdcb9497e32",
    "aiGuardrailId": "9147c4ad-7870-46ba-b6c1-7671f6ca3d95",
    "blockedInputMessaging": "Blocked input text by guardrail",
    "blockedOutputsMessaging": "Blocked output text by guardrail",
    "visibilityStatus": "PUBLISHED",
    "contextualGroundPolicyConfig": {
        "filtersConfig": [
            {
                "type": "RELEVANCE",
                "threshold": 0.50
            },
        ]
    }
}
```

### Redact sensitive information
<a name="ai-guardrail-for-ai-agents-sensitive-information"></a>

Use the following sample AWS CLI command to redact sensitive information such as personal identifiable information (PII).

```
aws qconnect update-ai-guardrail
--cli-input-json {
    "assistantId": "a0a81ecf-6df1-4f91-9513-3bdcb9497e32",
    "aiGuardrailId": "9147c4ad-7870-46ba-b6c1-7671f6ca3d95",
    "blockedInputMessaging": "Blocked input text by guardrail",
    "blockedOutputsMessaging": "Blocked output text by guardrail",
    "visibilityStatus": "PUBLISHED",
    "sensitiveInformationPolicyConfig": {
        "piiEntitiesConfig": [
            {
                "type": "CREDIT_DEBIT_CARD_NUMBER",
                "action":"BLOCK",
            },
        ]
    }
}
```