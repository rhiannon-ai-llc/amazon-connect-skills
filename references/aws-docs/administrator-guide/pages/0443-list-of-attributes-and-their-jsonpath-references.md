

# List of available contact attributes in Connect Customer and their JSONPath references
<a name="connect-attrib-list"></a>

The following tables describe the contact attributes available in Connect Customer.

The JSONPath reference for each attribute is provided so you can [create dynamic text strings](create-dynamic-text-strings.md). 

**Topics**
+ [System attributes](#attribs-system-table)
+ [Segment attributes](#attribs-segment-attributes)
+ [Views attributes](#attribs-views)
+ [Capabilities attributes](#attribs-capabilities)
+ [Agent attributes](#attribs-agent)
+ [Queue attributes](#attribs-system-metrics-table)
+ [Contact Metric attributes](#attribs-contact-metrics-table)
+ [Telephony call metadata attributes (call attributes)](#telephony-call-metadata-attributes)
+ [Chat initial message attributes](#chat-initial-message-attributes)
+ [Email attributes](#email-attribs)
+ [Media streams attributes](#media-stream-attribs)
+ [Amazon Lex contact attributes](#attribs-lex-table)
+ [Case contact attributes](#attribs-case-table)
+ [Lambda contact attributes](#attribs-lambda-table)
+ [External tool attributes](#external-tool-attributes)
+ [User-defined attributes](#user-defined-attributes)
+ [Flow attributes](#flow-attributes)
+ [Loop Attributes](#w2aac18c54b9c43)
+ [Flow modules attributes](#flow-modules-attributes)
+ [Data Table attributes](#data-table-attributes)
+ [Apple Messages for Business attributes](#apple-messages-for-business-attributes)
+ [Customer Profiles attributes](#customer-profiles-attributes)
+ [Outbound campaign attributes](#campaign-attributes)
+ [agent assist attribute](#qic-attributes)

## System attributes
<a name="attribs-system-table"></a>

These are predefined attributes in Connect Customer. You can reference system attributes, but you cannot create them. 

Not all blocks in a flow support using System attributes. For example, you cannot use a System attribute to store customer input. Instead, use a [ user-defined attribute](#user-defined-attributes) to store the data input by a customer.


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| AWS Region | When used, this returns the AWS Region where the contact is being handled. For example, us-west-2, us-east-1, and so on. | System | $.AwsRegion or $['AwsRegion'] | 
| Customer address or number | The customer's phone number, or email address if using the EMAIL channel.<br />Supported in voice calls, SMS, WhatsApp business messaging, and email.<br />When used in an outbound whisper flow, this is the number that the agents dialed to reach the customer. When used in inbound flows, this is the number from which the customer placed the call. This attribute is included in contact records. When used in a Lambda function, it's included in the input object under CustomerEndpoint.  | System | $.CustomerEndpoint.Address | 
| Customer ID | The customer's identification number. For example, the CustomerId might be a customer number from your CRM. You can create a Lambda function to pull the unique customer ID of the caller from your CRM system. Voice ID uses this attribute as the `CustomerSpeakerId` for the caller. | System | $.CustomerId | 
| System address or number | Supported in voice calls, SMS, email, and WhatsApp business messaging.<br />The number the customer dialed to call your contact center or the email address that the contact sent the email to if using the EMAIL channel.<br />This attribute is included in contact records. When used in a Lambda function, it's included in the input object under SystemEndpoint. | System | $.SystemEndpoint.Address | 
| Customer display name | The customer's name on the email that they sent to your contact center. | System | $.CustomerEndpoint.DisplayName | 
| System display name | The display name of the email address that the customer sent. | System | $.SystemEndpoint.DisplayName | 
| CC Email Address List | The full list of cc'd email addresses on the inbound email sent to your contact center. | System | $.AdditionalEmailRecipients.CcList | 
| To Email Address List | The full list of To email addresses on the inbound email sent to your contact center. | System | $.AdditionalEmailRecipients.ToList | 
| Customer callback number | The number that Connect Customer uses to call back the customer.<br />This number can be the one used for a queued callback, or when an agent is dialing from the CCP. Transfer to callback queue functionality, or for an agent dialing from the CCP.<br />The default value is the number that the customer used to call your contact center. However, it can be overwritten with the [Set callback number](set-callback-number.md) block. <br />This attribute is not included in contact records, and it's not accessible in Lambda input. However, you can copy the attribute to a user-defined attribute with the [Set contact attributes](set-contact-attributes.md) block, which is included in contact records. You can also pass this attribute as a Lambda input parameter in an [AWS Lambda function](invoke-lambda-function-block.md) block, which is not included in contact records. | System | not applicable | 
| Stored customer input | An attribute created from the most recent invocation of a [Store customer input](store-customer-input.md) block.<br />The attribute values created from the most recent[Store customer input](store-customer-input.md) block invocation. This attribute is not included in contact records, and is not accessible in Lambda input. You can copy the attribute to a user-defined attribute with the [Set contact attributes](set-contact-attributes.md) block, which is included in contact records. You can also pass this attribute as a Lambda input parameter in an [AWS Lambda function](invoke-lambda-function-block.md) block. | System | $.StoredCustomerInput | 
| Queue name | The name of the queue. | System | $.Queue.Name | 
| Queue ARN | The ARN for the queue. | System | $.Queue.ARN | 
| Queue outbound number | The Outbound caller ID number for the selected queue. This attribute is only available in outbound whisper flows. | System |  | 
| Text to speech voice | The name of the Amazon Polly voice to use for text-to-speech in a contact flow. | System | $.TextToSpeechVoiceId | 
| Contact id | The unique identifier of the contact. | System | $.ContactId | 
| Initial Contact id | The unique identifier for the contact associated with the first interaction between the customer and your contact center. Use the initial contact ID to track contacts between flows. | System | $.InitialContactId | 
| Task Contact id | The unique identifier for the task contact. Use the task contact ID to track tasks between flows. | System | $.Task.ContactId | 
| Previous Contact id | The unique identifier for the contact before it was transferred. Use the previous contact ID to trace contacts between flows. | System | $.PreviousContactId | 
| Channel | The method used to contact your contact center: VOICE, CHAT, TASK, EMAIL.  | System | $.Channel | 
| Instance ARN | The ARN for your Connect Customer instance. | System | $.InstanceARN | 
| Initiation method | How the contact was initiated. Valid values include: INBOUND, OUTBOUND, TRANSFER, CALLBACK, QUEUE\_TRANSFER, EXTERNAL\_OUTBOUND, MONITOR, DISCONNECT, WEBRTC\_API, and API.  | System | $.InitiationMethod | 
| Name | The name of the task. | System | $.Name | 
| Description | A description of the task. | System | $.Description | 
| References | Links to other documents that are related to a contact. | System | $.References.{{ReferenceKey}}.Value and $.References.{{ReferenceKey}}.Type where {{ReferenceKey}} is the user-defined Reference name. | 
| Language | The language of content.<br />Use the standard java.util.Locale. For example, en-US for United States English, ja-JP for Japanese. | System | $.LanguageCode | 
| System Endpoint Type | The type of the system endpoint. Valid value is TELEPHONE\_NUMBER. | System | $.SystemEndpoint.Type | 
| Customer Endpoint type | The type of the customer endpoint. Valid value is TELEPHONE\_NUMBER. | System | $.CustomerEndpoint.Type | 
| Queue Outbound Caller ID number | The outbound caller ID number defined for the queue. This can be useful for reverting the caller ID after setting a custom caller ID. | System | $.Queue.OutboundCallerId.Address | 
| Queue Outbound Caller ID number type | The type of the outbound caller ID number. Valid value is TELEPHONE\_NUMBER. | System | $.Queue.OutboundCallerId.Type | 
| Tags | The tags used to organize, track, or control access for this resource. For more information about tags, see [Add tags to resources in Connect Customer](tagging.md) and [Set up granular billing for a detailed view of your Connect Customer usage](granular-billing.md).  | System | $.Tags | 

## Segment attributes
<a name="attribs-segment-attributes"></a>

Segment attributes are a set of system defined key-value pairs stored on individual contact segments using an attribute map. However, it's possible to create user-defined segment attributes, as described in the following table..


| Attribute | Description | Allowed values | Type | JSONPath Reference | 
| --- | --- | --- | --- | --- | 
| connect:Subtype | Represents the subtype of the channel used for the contact. |  +  "connect:SMS" <br />+  "connect:WebRTC" <br />+  "connect:Guide" <br />+  "connect:Apple" <br />+  "connect:WhatsApp" <br />+  "connect:ExternalAudio" <br />+  "connect:Chat" <br />+  "connect:Telephony" <br />+  "connect:Task" <br />+  "connect:Email"   | ValueString | $.SegmentAttributes['connect:Subtype'] | 
| connect:Direction | Represents the direction of the contact. For example, inbound or outbound. |  +  "INBOUND" <br />+  "OUTBOUND"   | ValueString | $.SegmentAttributes['connect:Direction'] | 
| connect:BlockReasonHeader | Provides access to the 603\+ Network Blocked information. | Redress header, for example: `SIP; cause=603; text=\"v=analytics1;url=https://carrier-example.com/redress;tel=+18005551234;email=support@carrier-example.com;id=block-12345\"; location=LN"` | ValueString | $.SegmentAttributes['connect:BlockReasonHeader'] | 
| connect:CreatedByUser | Represents the user's ARN who created the task. |  | ValueString | $.SegmentAttributes['connect:CreatedByUser'] | 
| connect:AssignmentType | Represents how a task is assigned. | "SELF" | ValueString | $.SegmentAttributes['connect:AssignmentType'] | 
| connect:EmailSubject | Represents the subject of an email contact. |  | ValueString | $.SegmentAttributes['connect:EmailSubject'] | 
| connect:RedactedFields | This attribute lists the categories of personally identifiable information (PII) that you redacted from the contact using the [DeleteContactData API reference](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteContactData.html). This is a system-managed attribute that Connect Customer sets during redaction. You cannot set or modify this attribute using the [UpdateContact API reference](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateContact.html) or the [Set contact attributes](set-contact-attributes.md) block. The value is a comma-separated list of the redacted field categories. | A comma-separated list of one or more of the following values:+  "CUSTOMER\_ENDPOINT" <br />+  "ADDITIONAL\_EMAIL\_RECIPIENTS" <br />+  "EMAIL\_SUBJECT" <br />For example: `"CUSTOMER_ENDPOINT,EMAIL_SUBJECT"` | ValueString | $.SegmentAttributes['connect:RedactedFields'] | 
| connect:ScreenSharingDetails | The `ScreenSharingDetails` section holds information about the screensharing activity performed on the contact.<br />The `ScreenSharingActivated` key indicates whether or not the screen sharing session is activated for the contact or not. | `"connect:ScreenSharingDetails": { "ScreensharingActivated" : "TRUE" // Allowed Values "TRUE" and "FALSE" }` | ValueString | $.SegmentAttributes['connect:ScreenSharingDetails'] | 
| connect:ContactExpiry | Contains the details of contact expiry such as `ExpiryDuration` and `ExpiryTimeStamp` for Task and Email contacts. |  | valueMap | $.SegmentAttributes['connect:ContactExpiry'] | 
| connect:CustomerAuthentication | The chat contact's authentication details. | `"connect:CustomerAuthentication": { "valueMap": { "IdentityProvider": { "ValueString": ""}, "ClientId": { "ValueString": ""}, "Status": { "ValueString": *AUTHENTICATED \| FAILED \| TIMEOUT*}, "AssociatedCustomerId": { "ValueString": ""} "AuthenticationMethod": { "ValueString": "*CONNECT" \| "CUSTOM*" } } }` | ValueMap | $.SegmentAttributes['connect:CustomerAuthentication'] | 
| connect:ValidationTestType | Represents the testing and simulation type. This field remains empty for non-simulated contacts. You can use this attribute in the analytics dashboard to filter out actual customer contacts or to identify whether a contact is simulated within your contact record object. | "EXPERIENCE\_VALIDATION" | ValueString | $.Segment.Attributes['connect:ValidationTestType'] | 
| Client Id | The Amazon Cognito app client identifier. |  | ValueString | $.SegmentAttributes['connect:CustomerAuthentication']['ClientId'] | 
| Identify Provider | The identity provider used to authenticate the customer. |  | ValueString | $.SegmentAttributes['connect:CustomerAuthentication']['IdentityProvider'] | 
| Status | The status of the authentication process. | `AUTHENTICATED` \| `FAILED` \| `TIMEOUT` | ValueString | $.SegmentAttributes['connect:CustomerAuthentication']['Status'] | 
| Associated Customer Id | The customer's identifier number. This is either a custom identifier or a Customer Profile identifier.  |  | ValueString | $.SegmentAttributes['connect:CustomerAuthentication']['AssociatedCustomerId'] | 
| Authentication Method | An Connect Customer-managed authentication workflow or customer-managed authentication workflow. | `CONNECT` \| `CUSTOM` | ValueString | $.SegmentAttributes['connect:CustomerAuthentication']['AuthenticationMethod'] | 
| Email Subject | The email subject in the email that the customer sent to your contact center. This useful in case you want to look at the email subject for certain keywords. |  | Segment attribute | $.SegmentAttributes['connect:EmailSubject'] | 
| Amazon SES Spam Verdict | When the email comes into your contact center, Amazon SES scans it for spam. You can check for the FAILED condition and then either drop the email or put it in a special queue for supervisors to review it.  |  | Segment attribute | $.SegmentAttributes['connect:X-SES-SPAM-VERDICT'] | 
| Amazon SES Virus Verdict | When the email comes into your contact center, Amazon SES scans it for viruses. You can check for the FAILED condition and then either drop the email or put it in a special queue for supervisors to review it.  |  | Segment attribute | $.SegmentAttributes['connect:X-SES-VIRUS-VERDICT'] | 
| User-defined attributes | You can choose any user-defined attribute and store it on the contact under segment attributes. The attribute must be predefined before it can be used to store values on contact. See [Use contact segment attributes](use-contact-segment-attributes.md). | If no values are predefined, Connect Customer allows all string values. This is also the case when the [Enforce valid values](use-contact-segment-attributes.md) option on the **Add predefined attributes** page is not selected. When the **Enforce valid values** option is selected and values are predefined, the contact stores only valid and predefined values for the predefined attribute key. (If using the API, see the [EnableValueValidationOnAssociation](https://docs.aws.amazon.com/connect/latest/APIReference/API_InputPredefinedAttributeConfiguration.html) parameter.) | String | $.SegmentAttributes['Attribute\_key\_name'] | 

## Views attributes
<a name="attribs-views"></a>

The following table lists the Views attributes available in Connect Customer.


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| Action | The action taken by the user interacting with the view. Actions appear as flow branches from the [Show view](show-view-block.md) block | Views |  $.Views.Action | 
| View result data | The output data from the user's interaction with the view based on the component they took an action on. | Views |  $.Views.ViewResultData | 

## Capabilities attributes
<a name="attribs-capabilities"></a>

The following table lists the Capabilities attributes available in Connect Customer. These attributes support the screen and video sharing capabilities. For more information, see [Set up in-app, web, video calling, and screen sharing capabilities](inapp-calling.md).


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| Agent screen share capability | The screen sharing capability that is enabled for the participant. | Capabilities | $.Capabilities.Agent.ScreenShare | 
| Agent video capability | The video sharing capability that is enabled for the participant over the call.  | Capabilities | $.Capabilities.Agent.Video | 
| Customer screen share capability | The screen sharing capability that is enabled for the participant.  | Capabilities | $.Capabilities.Customer.ScreenShare | 
| Customer video capability | The video sharing capability that is enabled for the participant over the call.  | Capabilities | $.Capabilities.Customer.Video | 

## Agent attributes
<a name="attribs-agent"></a>

The following table lists the agent attributes available in Connect Customer.


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| Agent User name | The user name an agent uses to log in to Connect Customer. | System | $.Agent.UserName | 
| Agent First name | The agent's first name as entered in their Connect Customer user account.  | System | $.Agent.FirstName | 
| Agent Last name | The agent's last name as entered in their Connect Customer user account. | System | $.Agent.LastName | 
| Agent ARN | The ARN of the agent. | System | $.Agent.ARN | 

**Note**  
When you use an agent contact attribute in a **Transfer to agent** flow, the agent attributes reflect the target agent, not the one who initiated the transfer.

Agent attributes are available only in the following types of flows:
+ Agent whisper
+ Customer whisper
+ Agent hold
+ Customer hold
+ Outbound whisper
+ Transfer to agent. In this case, the agent attributes reflect the target agent, not the one who initiated the transfer.

Agent attributes are not available in the following flow types:
+ Customer queue
+ Transfer to queue
+ Inbound flow

## Queue attributes
<a name="attribs-system-metrics-table"></a>

These system attributes are returned when you use a [Get metrics](get-queue-metrics.md) block in your flow.

If there is no current activity in your contact center, null values are returned for these attributes.


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| Queue name | The name of the queue for which metrics were retrieved. | System | $.Metrics.Queue.Name | 
| Queue ARN | The ARN of the queue for which metrics were retrieved. | System | $.Metrics.Queue.ARN | 
| Contacts in queue | The number of contacts currently in the queue. | System | $.Metrics.Queue.Size | 
| Oldest contact in queue | For the contact that has been in the queue the longest, the length of time that the contact has been in the queue, in seconds. | System | $.Metrics.Queue.OldestContactAge | 
| Queue Estimated Wait Time | An estimate, in seconds, of how long a contact will wait in queue before being connected to an agent. | System | $.Metrics.Queue.EstimatedWaitTime | 
| Agents online | The number of agents currently online, which means logged in and in any state other than offline. | System | $.Metrics.Agents.Online.Count | 
| Agents available | The number of agents whose state is set to Available. | System | $.Metrics.Agents.Available.Count | 
| Agents staffed | The number of agents currently staffed, which is agents logged in and in Available, ACW, or Busy states. | System | $.Metrics.Agents.Staffed.Count | 
| Agents in After contact work | The number of agents currently in the ACW state. | System | $.Metrics.Agents.AfterContactWork.Count | 
| Agents busy | The number of agents currently active on a contact. | System | $.Metrics.Agents.Busy.Count | 
| Agents missed count | The number of agents in the Missed state, which is the state an agent enters after a missed contact. | System | $.Metrics.Agents.Missed.Count | 
| Agents in non-productive state | The number of agents in a non-productive (NPT) state. | System | $.Metrics.Agents.NonProductive.Count | 

## Contact Metric attributes
<a name="attribs-contact-metrics-table"></a>

These system attributes are returned when you use a [Get metrics](get-queue-metrics.md) block in your flow.

If there is no current activity in your contact center, null values are returned for these attributes.


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| Estimated Wait Time | An estimate, in seconds, of how long the current contact will wait in queue before being connected to an agent. | System | $.Metrics.Contact.EstimatedWaitTime | 
| Position in Queue | The position of the contact in a queue while accounting for the channel (voice, chat, task, or email) and whether a routing step is used. | System | $.Metrics.Contact.PositionInQueue | 

## Telephony call metadata attributes (call attributes)
<a name="telephony-call-metadata-attributes"></a>

Telephony metadata provides additional information related to call origination from telephony carriers. 


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| P-Charge-Info | The party responsible for the charges associated with the call. | System | $.Media.Sip.Headers.P-Charge-Info | 
| From | The identity of the end user associated with the request. | System | $.Media.Sip.Headers.From | 
| To | Information about the called party or the recipient of the request.  | System | $.Media.Sip.Headers.To | 
| ISUP-OLI | Originating Line Indicator (OLI). Shows the type of line placing call (for example, PSTN, 800 service call, wireless/cellular PCS, payphone). | System | $.Media.Sip.Headers.ISUP-OLI | 
| JIP | Jurisdiction Indication Parameter (JIP). Indicates geographic location of caller/switch. <br />Example value: 212555 | System | $.Media.Sip.Headers.JIP | 
| Hop-Counter | Hop Counter. <br />Example value: 0 | System | $.Media.Sip.Headers.Hop-Counter | 
| Originating-Switch | Originating Switch. <br />Example value: 710  | System | $.Media.Sip.Headers.Originating-Switch | 
| Originating-Trunk | Originating Trunk.<br />Example value: 0235 | System | $.Media.Sip.Headers.Originating-Trunk | 
| Call-Forwarding-Indicator | Call Forwarding Indicators (for example, Diversion header). Indicates domestic or international origin of call. <br />Example value: sip:\+15555555555@public-vip.us2.telphony-provider.com;reason=unconditional | System | $.Media.Sip.Headers.Call-Forwarding-Indicator | 
| Calling-Party-Address | Calling Party Address (number). NPAC dip shows true line type and native geographic switch.<br />Example value: 15555555555;noa=4 | System | $.Media.Sip.Headers.Calling-Party-Address | 
| Called-Party-Address | Called Party Address (number).<br /> Example value: 15555555555;noa=4  | System | $.Media.Sip.Headers.Called-Party-Address | 
| SIPREC metadata |  SIPREC metadata XML received by Amazon Contact Lens connector | System |  $.Media.Sip.SiprecMetadata | 

**Note**  
The availability of telephony metadata is not consistent across all telephony providers and might not be available in all cases. This might result in empty values. 

## Chat initial message attributes
<a name="chat-initial-message-attributes"></a>


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| InitialMessage | The initial message supplied by the customer on a web chat or SMS. | System | $.Media.InitialMessage | 

## Email attributes
<a name="email-attribs"></a>

The following table lists the email attributes available in Connect Customer.


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| Email message (Plain text) | When using the [Get stored content](get-stored-content.md) flow block, this will store the plain text version of the email message from email contacts. | System | $.Email.EmailMessage.Plaintext | 

## Media streams attributes
<a name="media-stream-attribs"></a>

The following table lists the attributes that you can use to identify the location in the live media stream where the customer audio starts and stops.


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| Customer audio stream ARN | The ARN of the Kinesis Video stream used for Live media streaming that includes the customer data to reference. | Media streams | $.MediaStreams.Customer.Audio.StreamARN | 
| Customer audio start timestamp in the Kinesis video stream used for Live media streaming. | When the customer audio stream started. | Media streams | $.MediaStreams.Customer.Audio.StartTimestamp | 
| Customer audio stop timestamp | When the customer audio stream stopped the Kinesis video stream used for Live media streaming. | Media streams | $.MediaStreams.Customer.Audio.StopTimestamp | 
| Customer audio start fragment number | The number that identifies the Kinesis Video Streams fragment, in the stream used for Live media streaming, in which the customer audio stream started. | Media streams | $.MediaStreams.Customer.Audio.StartFragmentNumber | 

## Amazon Lex contact attributes
<a name="attribs-lex-table"></a>

The following table lists the attributes that are returned from Amazon Lex bots. These are also know as *session attributes*.


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| Alternate Intents | List of alternate intents available from Amazon Lex. Each intent has a corresponding confidence score and slots to fill. | Lex | $.Lex.AlternativeIntents.{{x}}.IntentName<br />$.Lex.AlternativeIntents.{{x}}.IntentConfidence.Score <br />$.Lex.AlternativeIntents.{{x}}.Slots <br />$.Lex.AlternativeIntents.{{y.}}IntentName <br />$.Lex.AlternativeIntents.{{y}}.IntentConfidence.Score <br />$.Lex.AlternativeIntents.{{y}}.Slots <br /> $.Lex.AlternativeIntents.{{z}}.IntentName<br /> $.Lex.AlternativeIntents.{{z}}.IntentConfidence.Score<br />$.Lex.AlternativeIntents.{{z}}.Slots <br />Where {{x}}, {{y,}} and {{z}} are the intent names in the Lex response | 
| Intent Confidence Score | The intent confidence score returned by Amazon Lex. | Lex | $.Lex.IntentConfidence.Score | 
| Intent name | The user intent returned by Amazon Lex. | Lex | $.Lex.IntentName | 
| Sentiment Label | The inferred sentiment that Amazon Comprehend has the highest confidence in.  | Lex | $.Lex.SentimentResponse.Label | 
| Sentiment scores | The likelihood that the sentiment was correctly inferred.  | Lex | $.Lex.SentimentResponse.Scores.Positive<br />$.Lex.SentimentResponse.Scores.Negative<br />$.Lex.SentimentResponse.Scores.Mixed<br />$.Lex.SentimentResponse.Scores.Neutral | 
| Session attributes | Map of key-value pairs representing the session-specific context information.  | Lex | $.Lex.SessionAttributes.attributeKey | 
| Slots | Map of intent slots (key/value pairs) Amazon Lex detected from the user input during the interaction. | Lex | $.Lex.Slots.slotName | 
| Dialog state | The last dialog state returned from an Amazon Lex bot. The value is 'Fulfilled' if an intent was returned to the flow. | N/A (no type appears in the UI) | $.Lex.DialogState | 

## Case contact attributes
<a name="attribs-case-table"></a>

The following table lists the attributes that are used with Connect Customer Cases.


| Attribute | Description | Type | JSONPath Reference | Where the data comes from | 
| --- | --- | --- | --- | --- | 
| Case ID | Unique Identifier of the case in UUID format (for example, 689b0bea-aa29-4340-896d-4ca3ce9b6226) | text | $.Case.case\_id | Connect Customer | 
| Case Reason | The reason for opening the case | single-select | $.Case.case\_reason | Agent | 
| Created By | The identity of the user who created the case. | user | $.Case.created\_by | Connect Customer | 
| Customer | The API is a customer profile ID. On the Cases: Fields page, the customer's name is displayed. | text | $.Case.customer\_id | Connect Customer | 
| Date/Time Closed | The date and time the case was last closed. It does not guarantee that a case is closed. If a case is reopened, this field contains the date/time stamp of the last time the status was changed to closed. | date-time | $.Case.last\_closed\_datetime  | Connect Customer | 
| Date/Time Opened | The date and time the case was opened. | date-time | $.Case.created\_datetime | Connect Customer | 
| Date/Time Updated | The date and time the case was last updated. | date-time  | $.Case.last\_updated\_datetime | Connect Customer | 
| Reference number | A friendly identifier for the case. By default, Cases automatically generates an 8-digit numeric reference number. However, you should treat this value as a string, since you can override the reference number through API to pass in a value with 1–50 alphanumeric characters, for example to carry over an existing identifier from an upstream system.<br />Reference numbers (unlike the Case ID) are not guaranteed to be unique. We recommend that you identify the customer and then collect the reference number to correctly find the right case. | text | $.Case.reference\_number | Agent | 
| Reference ID (coming later in 2026) | An identifier for the case that is unique within a Cases domain, so you can use it to look up a case directly. By default, Cases automatically generates a 9-character alphanumeric reference ID. However, you can override the reference ID through API to pass in a value with 1–50 alphanumeric characters, for example to carry over an existing identifier from an upstream system. Reference IDs are not case-sensitive. | text | $.Case.reference\_id | Agent | 
| Status | Current status of the case | text | $.Case.status | Agent | 
| Summary | Summary of the case | text | $.Case.summary | Agent | 
| Title | Title of the case | text | $.Case.title | Agent | 

## Lambda contact attributes
<a name="attribs-lambda-table"></a>

Lambda attributes are returned as key-value pairs from the most recent invocation of an [AWS Lambda function](invoke-lambda-function-block.md) block. Lambda invocation attributes are overwritten with each invocation of the Lambda function.

To reference attributes in JSONPath, use:
+ `$.LambdaInvocation.ResultData.attributeName`

where `AttributeName` is the attribute name, or the key of the key-value pair returned from the function. 

For example, if the function returns a contact ID, reference the attribute with `$.LambdaInvocation.ResultData.ContactId`. When referencing a contact ID returned from Connect Customer, the JSONPath is `$.ContactId`. 

For more information about using attributes in Lambda functions, see [Grant Connect Customer access to your AWS Lambda functions](connect-lambda-functions.md).

These attributes are not included in contact records, not passed to the next Lambda invocation, and not passed to the CCP for screenpop information. However, they can be passed as Lambda function inputs on an [AWS Lambda function](invoke-lambda-function-block.md) block, or copied to user-defined attributes using the [Set contact attributes](set-contact-attributes.md) block. When used in [Set contact attributes](set-contact-attributes.md) blocks, the attributes that are copied are included in contact records, and can be used in the CCP.

## External tool attributes
<a name="external-tool-attributes"></a>

**Note**  
External tool attributes are only available in [Amazon Connect Customer](https://docs.aws.amazon.com/connect/latest/adminguide/enable-nextgeneration-amazonconnect.html) instances.

External tool attributes are returned from the most recent invocation of an [External Tool](external-tool.md) block. External tool attributes are overwritten with each invocation of the block.

To reference attributes in JSONPath, use:
+ `$.ExternalTool.ResultData.attributeName`, where `attributeName` is a field returned by the tool.
+ `$.ExternalTool.InvocationId` to reference the invocation ID. For asynchronous invocations, pass this to a **Load tool result** action to retrieve the result.

The result is limited to 32 KB and is not included in contact records. To persist a value beyond the next invocation, copy it to a user-defined attribute using the [Set contact attributes](set-contact-attributes.md) block.

## User-defined attributes
<a name="user-defined-attributes"></a>

For all other attributes Connect Customer defines the key and value. For user-defined attributes, however, you provide a name for the key and the value.

Use user-defined attributes in situations where you want to store values in a contact flow, and then refer to those values later. For example, if you integrate Connect Customer and a CRM or other system, you might want to get input from the customer such as their member number. Then you can use that member number retrieve information about the member from the CRM, or use the member number throughout the flow.


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| Any name you choose | A user-defined attribute has two parts:+  Destination key: this is any name you choose for the key. However, the **$** and **.** (period) characters are not allowed because they are both used in defining the attribute paths in JSONPath. <br />+  Value: this is can be any value you choose. You can enter several paragraphs worth of text if you want\! (For the **Max size of the contact record attributes section**, see [Connect Customer feature specifications](feature-limits.md).)  | User-defined | $.Attributes.*name\_of\_your\_destination\_key* | 

To create user-defined attributes, use the [Set contact attributes](set-contact-attributes.md) block. 

## Flow attributes
<a name="flow-attributes"></a>

Flow attributes are like a type user-defined attribute, however, they are restricted to the flow where they are set.

Flow attributes are useful in situations where you don't want to persist the data throughout the contact, such as when you need to use sensitive information like the customer's credit card number to do a Lambda data dip.
+ Flow attributes are temporary variables stored locally and only used in the flow. They aren't visible anywhere outside the flow, not even when the contact is transferred to another flow. 
+ They can be up to 32 KB (the maximum size of the contact record attributes section).
+ They aren't passed to a Lambda unless they are explicitly configured as parameters: in the **Invoke AWS Lambda function** block, choose **Add a parameter**. 
+ They aren't passed to modules. You can set a flow attribute within a module, but it won't be passed out of the module.
+ They don't appear in the contact record. 
+ They don't appear to the agent in the CCP.
+ The `GetContactAttributes` API can't expose them.
+ If you have logging enabled on the flow, the key and value appear in the Cloudwatch log.


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| Any name you choose | A flow attribute has two parts:+  Destination key: this is any name you choose for the key. However, the **$** and **.** (period) characters are not allowed because they are both used in defining the attribute paths in JSONPath. <br />+  Value: this is can be any value you choose.  | Flow | $.FlowAttributes.*name\_of\_your\_destination\_key* | 

## Loop Attributes
<a name="w2aac18c54b9c43"></a>

The following table lists the attributes that are available with the Loop block if a LoopName is specified in the Loop block.


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| Index | Current index of the Loop. The value starts from 0. This is available with both Count and Array based loop | Loop | $.Loop.*name\_of\_your\_loop*.Index  | 
| Element | Current Element of the Loop. This is only available with an Array based loop | Loop | $.Loop.*name\_of\_your\_loop*.Element | 
| Elements | Elements that were provided as input to the Loop. This is only available with an Array based loop | Loop | $.Loop.*name\_of\_your\_loop*.Elements | 

## Flow modules attributes
<a name="flow-modules-attributes"></a>

Flow module Input attribute are attributes passed into a module that has defined input schema from a flow or another module using [Invoke Module block](contact-flow-modules.md#add-modules). Flow modules Output and Result attributes are returned from the most recent invocation of an [Invoke Module block](contact-flow-modules.md#add-modules). Module Output and Result attributes are overwritten with each invocation of the Module function.

These attributes are not included in contact records, not passed to the next module invocation, and not passed to the CCP for screenpop information. However, they can be copied to user-defined attributes using the [Set contact attributes](set-contact-attributes.md) block. When used in [Set contact attributes](set-contact-attributes.md) block, the attributes that are copied are included in contact records, and can be used in the CCP.

The following table lists the flow modules attributes available in Connect Customer.


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| Input | The input data provide access to the input passed into the module. This is returned as a JSON object and the specific format is defined by module input schema. | Modules | $.Modules.Input | 
| Result | The result data captures the branch name returned from the module excluding the error branch. This is returned as a string. | Modules | $.Modules.Result | 
| Output (Attribute reference from UI) | The output data captures the result-data generated from the module execution. This is returned as a JSON object and the specific format is defined by the module output schema. | Modules | $.Modules.ResultData | 

## Data Table attributes
<a name="data-table-attributes"></a>

Attributes returned by Data Table block operations. Use these to access data retrieved from data tables within your contact flows.

### Evaluate Data Table Values attributes
<a name="data-table-evaluate-attributes"></a>

Attributes returned when using the Evaluate action in a Data Table block to query specific attribute values.
+ If the query returns no results or the attribute is not found, the reference will be empty or null.


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| Data Table evaluated query result | The value of a specific attribute retrieved by a named query. Replace `<QueryName>` with the unique name assigned to your query, and `<AttributeName>` with the name of the attribute you selected to retrieve. | Data Table | $.DataTables.<QueryName>.<AttributeName> | 

**JSON path format for Data Tables**  
To access Data Tables query results in a **Check contact attributes** block, use the following JSON path format: `$.DataTables.<QueryName>.<AttributeName>`

### List Data Table Values attributes
<a name="data-table-list-attributes"></a>

Attributes returned when using the List action in a Data Table block to retrieve complete records.
+ The list returns complete records (all attributes), not just selected ones.
+ If no matching records are found, the primaryKeyGroups array will be empty.
+ When no primary key group is configured, the entire table is loaded and results are accessible under a "default" group name: `$.DataTableList.ResultData.primaryKeyGroups.default[index]`.
+ The List namespace has a maximum data limit of 32 KB.
+ When accessing array elements in flow blocks, use backticks to wrap the JSONPath reference: ``$.DataTableList.ResultData.primaryKeyGroups.<GroupName>[index]``


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| Data table ID | The unique identifier of the data table from which records were retrieved. | Data Table List | $.DataTableList.ResultData.dataTableId | 
| Lock version | The lock version information for the data table. | Data Table List | $.DataTableList.ResultData.lockVersion.dataTable | 
| Default group name | When no primary key group is configured, the entire table is loaded and results are accessible under a "default" group name. | Data Table List | $.DataTableList.ResultData.primaryKeyGroups.default[index] | 
| Primary key groups | The collection of retrieved records organized by primary value group name. Replace `<GroupName>` with the name assigned to your primary value group. | Data Table List | $.DataTableList.ResultData.primaryKeyGroups.<GroupName> | 
| Specific row | Access a specific row within a primary key group. Replace `<GroupName>` with your group name and `[index]` with the zero-based index of the row. | Data Table List | $.DataTableList.ResultData.primaryKeyGroups.<GroupName>[index] | 
| Primary key value | Access the value of a primary key attribute in a specific row. | Data Table List | $.DataTableList.ResultData.primaryKeyGroups.<GroupName>[index].primaryKeys[index].attributeValue | 
| Attribute value | Access the value of a non-primary attribute in a specific row. | Data Table List | $.DataTableList.ResultData.primaryKeyGroups.<GroupName>[index].attributes[index].attributeValue | 

## Apple Messages for Business attributes
<a name="apple-messages-for-business-attributes"></a>

Use the following contact attributes to route Apple Messages for Business customers. For example, if you have different lines of business using Apple Messages for Business, you can branch to different flows based on the AppleBusinessChatGroup contact attribute. Or, if you want to route Apple Messages for Business messages differently from other chat messages, you can branch based on MessagingPlatform.


| Attribute | Description | Type | JSON | 
| --- | --- | --- | --- | 
| MessagingPlatform | The messaging platform from where the customer request originated. <br />Exact value: **AppleBusinessChat** | User-defined | $.Attributes.MessagingPlatform | 
| AppleBusinessChatCustomerId | The customer’s opaque ID provided by Apple. This remains constant for the AppleID and a business. You can use this to identify if the message is from a new customer or a returning customer. | User-defined | $.Attributes.AppleBusinessChatCustomerId | 
| AppleBusinessChatIntent | You can define the intent or purpose of the chat. This parameter is included in a URL that initiates a chat session in Messages when a customer chooses the **Business Chat** button. | User-defined | $.Attributes.AppleBusinessChatIntent | 
| AppleBusinessChatGroup | You define the group which designates the department or individuals best qualified to handle the customer’s particular question or problem. This parameter is included in a URL that initiates a chat session in Messages when a customer chooses the **Business Chat** button.  | User-defined | $.Attributes.AppleBusinessChatGroup | 
| AppleBusinessChatLocale | Defines the language and AWS Region preferences that the user wants to see in their user interface. It consists of a language identifier (ISO 639-1) and a Region identifier (ISO 3166). For example, **en\_US**.  | User-defined | $.Attributes.AppleBusinessChatLocale | 
| AppleFormCapability | Whether the customer device supports forms.<br />If true, the customer device is supported.<br />If false, the device is not supported. | User-defined | $.Attributes.AppleFormCapability | 
| AppleAuthenticationCapability | Whether the customer device supports Authentication (OAuth2). If true, the customer device is supported. If false, their device is not supported. | User-defined | $.Attributes.AppleAuthenticationCapability | 
| AppleTimePickerCapability | Whether the customer device supports time pickers.<br />If true, the customer device is supported.<br />If false, the device is not supported. | User-defined | $.Attributes.AppleTimePickerCapability | 
| AppleListPickerCapability | Whether the customer device supports list pickers.<br />If true, the customer device is supported.<br />If false, the device is not supported. | User-defined | $.Attributes.AppleListPickerCapability | 
| AppleQuickReplyCapability | Whether the customer device supports quick replies.<br />If true, the customer device is supported.<br />If false, the device is not supported. | User-defined | $.Attributes.AppleQuickReplyCapability | 

## Customer Profiles attributes
<a name="customer-profiles-attributes"></a>

The following table lists the attributes that are used with Connect Customer Customer Profiles.

The total size of Customer Profiles contact attributes is limited to 14,000 (56 attributes assuming max size of 255 each) characters for the entire flow. This includes all values persisted as **Response** fields in Customer Profiles blocks during the flow.


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| profileSearchKey | The name of the attribute you want to use to search for a profile. | User-defined | Not applicable | 
| profileSearchValue | The value of the key you want to search for, such as customer name or account number. | User-defined | Not applicable | 
| Profile ID | The unique identifier of a customer profile. | text | $.Customer.ProfileId | 
| Profile ARN | The ARN of a customer profile. | text | $.Customer.ProfileARN | 
| First Name | The customer's first name. | text | $.Customer.FirstName | 
| Middle Name | The customer's middle name. | text | $.Customer.MiddleName | 
| Last Name | The customer's last name. | text | $.Customer.LastName | 
| Account Number | A unique account number that you have given to the customer. | text | $.Customer.AccountNumber | 
| Email Address | The customer's email address, which has not been specified as a personal or business address. | text | $.Customer.EmailAddress | 
| Phone Number | The customer's phone number, which has not been specified as a mobile, home, or business number. | text | $.Customer.PhoneNumber | 
| Additional Information | Any additional information relevant to the customer's profile. | text | $.Customer.AdditionalInformation | 
| Party Type | The customer's party type. | text | $.Customer.PartyType | 
| Business Name | The name of the customer's business. | text | $.Customer.BusinessName | 
| Birth Date | The customer's birth date. | text | $.Customer.BirthDate | 
| Gender | The customer's gender. | text | $.Customer.Gender | 
| Mobile Phone Number | The customer's mobile phone number. | text | $.Customer.MobilePhoneNumber | 
| Home Phone Number | The customer's home phone number. | text | $.Customer.HomePhoneNumber | 
| Business Phone Number | The customer's business phone number. | text | $.Customer.BusinessPhoneNumber | 
| Business Email Address | The customer's business email address. | text | $.Customer.BusinessEmailAddress | 
| Address | A generic address associated with the customer that is not mailing, shipping, or billing. | text | $.Customer.Address1<br />$.Customer.Address2<br />$.Customer.Address3<br />$.Customer.Address4<br />$.Customer.City<br />$.Customer.County<br />$.Customer.Country<br />$.Customer.PostalCode<br />$.Customer.Province<br />$.Customer.State | 
| Shipping Address | The customer's shipping address. | text | $.Customer.ShippingAddress1<br />$.Customer.ShippingAddress2<br />$.Customer.ShippingAddress3<br />$.Customer.ShippingAddress4<br />$.Customer.ShippingCity<br />$.Customer.ShippingCounty<br />$.Customer.ShippingCountry<br />$.Customer.ShippingPostalCode<br />$.Customer.ShippingProvince<br />$.Customer.ShippingState | 
| Mailing Address | The customer's mailing address. | text | $.Customer.MailingAddress1<br />$.Customer.MailingAddress2<br />$.Customer.MailingAddress3<br />$.Customer.MailingAddress4<br />$.Customer.MailingCity<br />$.Customer.MailingCounty<br />$.Customer.MailingCountry<br />$.Customer.MailingPostalCode<br />$.Customer.MailingProvince<br />$.Customer.MailingState | 
| Billing Address | The customer's billing address | text | $.Customer.BillingAddress1<br />$.Customer.BillingAddress2<br />$.Customer.BillingAddress3<br />$.Customer.BillingAddress4<br />$.Customer.BillingCity<br />$.Customer.BillingCounty<br />$.Customer.BillingCountry<br />$.Customer.BillingPostalCode<br />$.Customer.BillingProvince<br />$.Customer.BillingState | 
| Attributes | A key value pair of attributes of a customer profile. | text | $.Customer.Attributes.x | 
| Object Attributes | A key value pair of custom object attributes of a customer profile. | text | $.Customer.ObjectAttributes.y | 
| Calculated Attributes | A key value pair of calculated attributes of a customer profile. | text | $.Customer.CalculatedAttributes.z | 
| Asset | A customer's standard Asset. | text | $.Customer.Asset.AssetId<br />$.Customer.Asset.ProfileId<br />$.Customer.Asset.AssetName<br />$.Customer.Asset.SerialNumber<br />$.Customer.Asset.ModelNumber<br />$.Customer.Asset.ModelName<br />$.Customer.Asset.ProductSKU<br />$.Customer.Asset.PurchaseDate<br />$.Customer.Asset.UsageEndDate<br />$.Customer.Asset.Status<br />$.Customer.Asset.Price<br />$.Customer.Asset.Quantity<br />$.Customer.Asset.Description<br />$.Customer.Asset.AdditionalInformation<br />$.Customer.Asset.DataSource<br />$.Customer.Asset.Attributes.x | 
| Order | A customer's standard Order. | text | $.Customer.Order.OrderId<br />$.Customer.Order.ProfileId<br />$.Customer.Order.CustomerEmail<br />$.Customer.Order.CustomerPhone<br />$.Customer.Order.CreatedDate<br />$.Customer.Order.UpdatedDate<br />$.Customer.Order.ProcessedDate<br />$.Customer.Order.ClosedDate<br />$.Customer.Order.CancelledDate<br />$.Customer.Order.CancelReason<br />$.Customer.Order.Name<br />$.Customer.Order.AdditionalInformation<br />$.Customer.Order.Gateway<br />$.Customer.Order.Status<br />$.Customer.Order.StatusCode<br />$.Customer.Order.StatusUrl<br />$.Customer.Order.CreditCardNumber<br />$.Customer.Order.CreditCardCompany<br />$.Customer.Order.FulfillmentStatus<br />$.Customer.Order.TotalPrice<br />$.Customer.Order.TotalTax<br />$.Customer.Order.TotalDiscounts<br />$.Customer.Order.TotalItemsPrice<br />$.Customer.Order.TotalShippingPrice<br />$.Customer.Order.TotalTipReceived<br />$.Customer.Order.Currency<br />$.Customer.Order.TotalWeight<br />$.Customer.Order.BillingName<br />$.Customer.Order.BillingAddress1<br />$.Customer.Order.BillingAddress2<br />$.Customer.Order.BillingAddress3<br />$.Customer.Order.BillingAddress4<br />$.Customer.Order.BillingCity<br />$.Customer.Order.BillingCounty<br />$.Customer.Order.BillingCountry<br />$.Customer.Order.BillingPostalCode<br />$.Customer.Order.BillingProvince<br />$.Customer.Order.BillingState<br />$.Customer.Order.ShippingName<br />$.Customer.Order.ShippingAddress1<br />$.Customer.Order.ShippingAddress2<br />$.Customer.Order.ShippingAddress3<br />$.Customer.Order.ShippingAddress4<br />$.Customer.Order.ShippingCity<br />$.Customer.Order.ShippingCounty<br />$.Customer.Order.ShippingCountry<br />$.Customer.Order.ShippingPostalCode<br />$.Customer.Order.ShippingProvince<br />$.Customer.Order.ShippingState<br />$.Customer.Order.Attributes.y | 
| Case | A customer's standard Case. | text | $.Customer.Case.CaseId<br />$.Customer.Case.ProfileId<br />$.Customer.Case.Title<br />$.Customer.Case.Summary<br />$.Customer.Case.Status<br />$.Customer.Case.Reason<br />$.Customer.Case.CreatedBy<br />$.Customer.Case.CreatedDate<br />$.Customer.Case.UpdatedDate<br />$.Customer.Case.ClosedDate<br />$.Customer.Case.AdditionalInformation<br />$.Customer.Case.DataSource<br />$.Customer.Case.Attributes.z | 

## Outbound campaign attributes
<a name="campaign-attributes"></a>

The following table lists the attribute that Connect Customer automatically makes available in the contact flow when you run an outbound campaign that uses Customer Profiles segments.


| Attribute | Type | JSONPath reference | Description | 
| --- | --- | --- | --- | 
| Profile ID | user-defined | $.Attributes.connect\_customer-profile\_profile-id | The Customer Profiles profile ID associated with the contact being dialed. Use this value with the **Customer Profiles** block to retrieve profile data. | 

To access customer data from a segment in your contact flow, use the **Customer Profiles** block with the **Get profile** action. Set the identifier type to **Profile ID** and use `$.Attributes.connect_customer-profile_profile-id` as the identifier value. After the block runs, you can access standard profile attributes using `$.Customer.<AttributeName>` (for example, `$.Customer.FirstName`). To access custom attributes, use `$.Customer.Attributes.<CustomAttributeName>`.

For more information about creating segments, see [Build customer segments in Connect Customer](customer-segments-building-segments.md).

## agent assist attribute
<a name="qic-attributes"></a>

The following attribute stores the agent assist session ARN. A use case for this attribute is when you want to perform any API action, such as [UpdateSession](https://docs.aws.amazon.com/connect/latest/APIReference/API_amazon-q-connect_UpdateSession.html) [UpdateSessionData](https://docs.aws.amazon.com/connect/latest/APIReference/API_amazon-q-connect_UpdateSessionData.html). You can pass the attribute as input to [AWS Lambda function](invoke-lambda-function-block.md) block. And Lambda can call those APIs against the input session ARN.


| Attribute | Description | Type | JSONPath Reference | 
| --- | --- | --- | --- | 
| SessionArn | The Amazon Resource Name (ARN) of an agent assist session. | Flow | $.Wisdom.SessionArn | 