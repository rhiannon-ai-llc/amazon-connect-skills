

# Best practices for Connect Customer outbound campaigns using Pinpoint
<a name="campaign-best-practices"></a>

**Important**  
**End of support notice:** On October 30, 2026, AWS will end support for Amazon Pinpoint. After October 30, 2026, you will no longer be able to access the Amazon Pinpoint console or Amazon Pinpoint resources (endpoints, segments, campaigns, journeys, and analytics). For more information, see [Amazon Pinpoint end of support](https://docs.aws.amazon.com/console/pinpoint/migration-guide). **Note:** APIs related to SMS, voice, mobile push, OTP, and phone number validate are not impacted by this change and are supported by AWS End User Messaging.

The topics in this section explain best practices for outbound calling campaigns using Pinpoint. These practices can increase agent productivity, help you comply with regulations, and help protect the integrity of your phone numbers.

**Note**  
Connect Customer outbound campaigns work in concert with Amazon Pinpoint journeys. Journeys have their own best practices. The topics in this section describe some of those practices, but for more information, see [Tips and best practices for journeys](https://docs.aws.amazon.com/pinpoint/latest/userguide/journeys-best-practices.html), in the *Amazon Pinpoint User Guide*.

**Topics**
+ [Choose the right campaign](#right-campaign-for-cc)
+ [Agent staffing best practices](#agent-staffing)
+ [Connection latency best practices](#call-latency)
+ [Best practices for answering machine detection](#machine-detection)
+ [Journey best practices](#journey-settings)
+ [Schedule best practices](#schedule-settings)
+ [Best practices for activity settings](#activity-no-call)
+ [Do Not Call best practices](#dnc)
+ [Best practices for managing redials](#manage-redials)

## Choose the right campaign
<a name="right-campaign-for-cc"></a>

Connect Customer provides several types of dialing campaigns. The following sections describe each type so that you can implement the campaign that best meets your needs.

**Topics**
+ [Predictive campaigns](#predictive-campaigns)
+ [Progressive campaigns](#progressive-campaigns)
+ [Agentless campaigns](#agentless-campaigns)
+ [Preview campaigns](#preview-campaigns)

### Predictive campaigns
<a name="predictive-campaigns"></a>

When agent productivity, cost per calls, or contact center efficiency are critical metrics, use predictive dialers. Predictive dialers anticipate that many calls won't be answered. They counterbalance that by dialing as many phone numbers in a list as possible during an agent's shift by making predictions about agent availability. 

 The predictive algorithm calls ahead based on certain performance metrics. This means that calls can be connected before an agent becomes available, and a customer is connected to the next available agent. The predictive algorithm constantly analyzes, evaluates, and makes agent availability predictions in real-time so that agent productivity and efficiency can improve.

### Progressive campaigns
<a name="progressive-campaigns"></a>

When you need to reduce answer speeds, use progressive mode. A progressive mode campaign dials the next phone number in a list after an agent completes the previous call. If there are multiple campaigns targeting the same set of agents, then each of them might end up dialing contacts for the same agents. There are two ways to prevent this: 
+ Change the bandwidth allocation of the campaigns so the sum of the bandwidth allocation of each of those campaigns is less than or equal to 100%. This greatly reduces the likelihood of multiple campaigns dialing contacts for the same agents, but it does not completely eliminate it. 
+ If a 1:1 guarantee is required, then have an exclusive set of agents for each campaign. To do this, assign the campaign's queue to a single routing profile. That routing profile must only have this campaign's queue, must only allow voice calls, and no inbound contacts should be put into this queue.

You can use integrated answering machine detection to help identify a live customer pickup or a voicemail, and customize your contact strategy accordingly. For example, if a person answers a call, you can present options for them to select. If a call goes to voicemail, you can leave a message.

You can also manage pacing by specifying capacity for each campaign. For example, you can send more voice notifications faster by setting a higher capacity for a given agentless campaign compared to other dialer campaigns.

### Agentless campaigns
<a name="agentless-campaigns"></a>

You use agentless campaigns to send high-volume personalized voice notifications, appointment reminders, or to enable self-service using the Interactive Voice Response (IVR) with no agents needed.

### Preview campaigns
<a name="preview-campaigns"></a>

Use preview dialing for personalized customer conversations and to support compliance. Preview dialing enables agents to review recipient details such as name, address, product usage, prior interactions before initiating an outbound call, ensuring personalized and efficient proactive engagement while supporting compliance.

Best Practice for Preview Dialing Mode: disable call classification.

## Agent staffing best practices
<a name="agent-staffing"></a>

When call recipients answer a call and hear silence in return, they often hang up. For predictive campaigns, use the following best practices to help reduce that silence:
+ Make sure that you have enough agents logged in to your call queue. For more information about staffing, see [Forecasting & agent scheduling in Connect Customer](forecasting-capacity-planning-scheduling.md).
+ Consider using the machine learning services of Connect Customer.
  + [Forecasting](forecasting.md). Analyze and predict contact volume based on historical data. What will future demand—the contact volume and handle time—look like? Connect Customer forecasting provides accurate and auto-generated forecasts that are automatically updated daily.
  + [Capacity planning](capacity-planning.md). Predict how many agents your contact center will require. Optimize plans by scenarios, service level goals, and metrics, such as shrinkage.
  + [Scheduling](scheduling.md). Generate agent schedules for day-to-day workloads that are flexible, and meet business and compliance requirements. Offer agents flexible schedules and work-life balance. How many agents are needed in each shift? Which agent works in which slot?

    [Schedule adherence](schedule-adherence.md). Enable contact center supervisors to monitor schedule adherence and improve agent productivity. Schedule adherence metrics are available after the agent schedules are published.

## Connection latency best practices
<a name="call-latency"></a>

Successful outbound calling campaigns avoid silent calls, the period of silence after a person answers a call and before an agent comes on the line. Legal requirements to limit the number of silent or abandoned calls and keep the called party informed might also apply. You can configure Connect Customer in different ways to reduce call connection delays.

**Topics**
+ [Pinpoint segment attributes](#pinpoint-segment-attributes)
+ [Outbound agent-staffed calling](#outbound-agent-staffed)
+ [Outbound agentless calling](#outbound-agentless)
+ [Whisper and queue flow best practices](#whisper-and-queue)
+ [User administration best practices](#user-admin)
+ [Workstation and network best practices](#workstations)
+ [Testing best practices](#testing)

### Pinpoint segment attributes
<a name="pinpoint-segment-attributes"></a>

When creating an Amazon Pinpoint segment file, add the data (attributes) required for routing logic, custom greetings, or agent screen pop. Do not use Lambda functions in the flow to extract additional information, such as `EffectiveDate`, A`ttributes.CampaignIdentifier`, or `User.UserId` before connecting to an agent.

![The fields that you do not add to a Pinpoint segment file.](http://docs.aws.amazon.com/connect/latest/adminguide/images/cmpgn-pinpoint-attributes-small.png)


For more information, see [Supported attributes](https://docs.aws.amazon.com/pinpoint/latest/userguide/segments-importing.html#segments-importing-available-attributes) in the *Amazon Pinpoint User Guide*.

### Outbound agent-staffed calling
<a name="outbound-agent-staffed"></a>

When using the [Check call progress](check-call-progress.md) flow block:
+ Call Answered branch - Remove all flow blocks between the [Check call progress](check-call-progress.md) and [Transfer to queue](transfer-to-queue.md) blocks. This minimizes delay between the dialed party saying hello, and the agent answer time.
+ Not Detected branch - This branch should be treated in the same manner as a Call Answered with routing to a [Transfer to queue](transfer-to-queue.md) block. This branch is used when the ML-model was not able to classify the answer type. Since this could be a voicemail or a live person, you can play a message before to the **Transfer to queue** block in the event that there is a voicemail answering a message can be left.

  For example, "This is Example Corp. calling to confirm your appointment. We couldn't tell if you or your voicemail answered this call. Please stay on the line while we connect you with an agent."

### Outbound agentless calling
<a name="outbound-agentless"></a>

Outbound campaigns often use custom greetings and self service functions. Do not use Lambda functions to get contact attributes. Instead, provide customer data (attributes) through the campaign segment. Use these attributes from the campaign segment to play custom greetings.
+ Example - Call Answered or Not Detected: "Hello, `$.Attributes.FirstName`. This is `$.Attributes.CallerIdentity` calling to confirm your upcoming appointment on `$.Attributes.AppointmentDate` at `$.Attributes.AppointmentTime`. If this is still a good time and date for you, just say, "Confirm". If you would like to use our self service system to modify your appointment, just say, "self service" or stay on the line and we will connect you with the next available agent."
+ Example - Voicemail with or without beep: "Hello, `$.Attributes.FirstName`. This is `$.Attributes.CallerIdentity` calling to confirm your upcoming appointment on `$.Attributes.AppointmentDate` at `$.Attributes.AppointmentTime`. If this is still a good time and date for you, we will see you then. If you would like to modify your appointment, please call us back at `$.SystemEndpoint.Address` to reschedule your appointment"
+ Error branch - Occasionally there could be an issue that causes a call to follow the Error branch. As a best practice, use a [Play prompt](play.md) block with a message that applies to the contact that was dialed, with instruction to "Please call us at `$.SystemEndpoint.Address` to confirm or reschedule your appointment." Do this before the [Disconnect / hang up](disconnect-hang-up.md) block in case the call recipient answered, but an error occurred in the processing.

![Flow block with answered calls transferred to queue.](http://docs.aws.amazon.com/connect/latest/adminguide/images/outbound-contact-attributes.png)


### Whisper and queue flow best practices
<a name="whisper-and-queue"></a>
+ Remove the **Loop prompts** from the **Default customer queue** flow and replace them with **End flow / Resume**.  
![The Default customer queue set to End flow / Resume.](http://docs.aws.amazon.com/connect/latest/adminguide/images/cmpgn-default-customer-queue.png)
+ If agents don't answer within 2 seconds of calls going to queue, you can minimize silent calls by using **Loop prompts** and play a message for the customer. The following image shows a typical flow block with a Loop prompt.  
![The Default customer queue with a Loop prompt.](http://docs.aws.amazon.com/connect/latest/adminguide/images/cmpgn-queue-with-loop-prompt.png)
+ Use the **Disable agent whisper** and **Disable customer whisper** options on the [Set whisper flow](set-whisper-flow.md) block. This is so customers perceive less connection latency as part of an outbound campaign. The following image shows the location of the **Disable agent whisper** setting on the block's properties page.  
![The Set whisper flow block, the Disable agent whisper setting.](http://docs.aws.amazon.com/connect/latest/adminguide/images/set-whisper-flow-properties4.png)

### User administration best practices
<a name="user-admin"></a>

We recommend setting the following options for your users to reduce connection times. To access these settings, in the Connect Customer admin website navigate to **Users**, **User management**, **Edit**. 

These options apply to soft phones only. 
+ [Enable the Auto-accept calls](enable-auto-accept.md). It reduces the potential for call connection latency/delay after a dialed party answers.
+ [Set After Contact Work (ACW) timeout](configure-agents.md) to 30. Minimizing the ACW time will optimize the dialing algorithm when using Predictive dialing campaigns. 
+ [Enable persistent connection](enable-persistent-connection.md). This maintains agent connection after a call ends. It enables subsequent calls to connect faster.

 The following image shows the **Settings** section of the **Edit user** page.

![The Auto-accept calls, After Contact Work timeout, and Enable persistent connection settings.](http://docs.aws.amazon.com/connect/latest/adminguide/images/cmpgn-user-admin-settings.png)


### Workstation and network best practices
<a name="workstations"></a>

The following best practices can help optimize agent efficiency by ensuring adequate hardware and network resources.
+ Make sure that agent workstations meet the minimum requirements. For more information, see [Agent headset and workstation requirements for using the Contact Control Panel (CCP)](ccp-agent-hardware.md).
+ Make sure that the agent has the CCP or agent workspace open and present on their desktop. This reduces the time spent bringing the screen to the front before greeting the caller.
+ On the local network, make sure that the agents are connected to a LAN. This mitigates potential wireless network latency
+ If possible, minimize the geographic distance between the AWS Region that hosts your Connect Customer instance and the agents that interact with the outbound campaigns. The greater the geographic distance between your agents and the hosting Region, the higher the possible latency.

**Note**  
Outbound campaigns have limitations on the numbers that agents can dial, depending on the origin of the Connect Customer instance. For more information, see the [Connect Customer Telecoms Country Coverage Guide](https://d1v2gagwb6hfe1.cloudfront.net/Amazon_Connect_Telecoms_Coverage.pdf).

### Testing best practices
<a name="testing"></a>

As a best practice, run tests at scale. To achieve the lowest call connection latency, use outbound campaigns to make hundreds of thousands of continuous calls to mimic your production environment. Call connection latency can be relatively high when making a handful of campaign calls.

## Best practices for answering machine detection
<a name="machine-detection"></a>

To use Answering Machine Detection (AMD) in a campaign, use the [Check call progress](check-call-progress.md) flow block. It provides call progress analysis. This is an ML-model that detects an answered call condition so that you can provide different experiences for calls answered by people and calls answered by machine, with or without a beep. The flow block also provides a branch for routing calls when the ML-model can't distinguish between people and voicemail, or when errors occur in call processing.

AMD uses the following criteria to detect live calls:
+ Background noise associated with a pre-recorded message.
+ Long strings of words such as "Hello, I am sorry I missed your call. Please leave a message at…"
+ A live caller saying something similar to "Hello, hello?" followed by a post-greeting silence.

Forty to 60-percent of calls to consumers go to voicemail. AMD helps eliminate the number of voicemail calls over live calls. However, the detection accuracy has limitations.
+ If the voicemail greeting is a short "Hello" or includes a pause, AMD detects it as a live customer (a false negative).
+ Sometimes a long greeting by a live customer is incorrectly detected as a voicemail (a false positive).
+ There is a small delay while the system connects the call to an agent, which could result in the customer possibly hanging up.
+ PBX (private branch exchange) numbers with multiple levels of voicemail prompts are not supported.

### The pros, cons, and best uses of Answering Machine Detection
<a name="amd-pros-cons"></a>

The use of Answering Machine Detection (AMD) might not comply with telemarketing laws. You are responsible for implementing AMD in a manner that is compliant with applicable laws, and you should always consult your legal advisor regarding your specific use case.

Use case 1: AMD is on and leaving automatic voicemails
+ **Pros** – Agents primarily interact with live calls 95-percent of the time, maximizing talk time. AMD can leave automatic voicemails if a voicemail is detected.
+ **Cons** – The technology leaves a voicemail 50-percent to 60-percent of the time due to false positives due to the large variety of answering machine types. Also, AMD can irritate customers because it adds a short delay to live calls.
+ **Best uses** – Calling consumers during the day when you might get a large quantity of answering machines and it's not urgent to ensure every call receives a voicemail.

Use case 2: AMD is on but not leaving automatic voicemails
+ **Pros** – Agents primarily interact with live calls 95-percent of the time, maximizing talk time.
+ **Cons** – Cannot leave any voicemails. Adds a delay to live calls which can annoy customers.
+ **Best uses** – Calling consumers during the day when you might get a large quantity of voicemails and you don't want to leave any voicemails.

Use case 3: AMD is off and agents can leave manual voicemails
+ **Pros** – Voicemails can be left 100-percent of the time.
+ **Cons** – Agents must determine whether they are receiving a live call or voicemail. Must manually leave a voicemail. Most time consuming and can lower the number of calls your agents make in a day.
+ **Best uses** – Calling consumers or businesses and leaving customized voicemails.

Use case 4: AMD is off and agents can leave a prerecorded voicemail
+ **Pros** – Agents can leave a personalized, pre-recorded voicemail 100% of the time saving significant time by avoiding repeating the same message over and over with 'Voicemail Drop'.
+ **Cons** – Agents must determine whether they are receiving a live call or voicemail. More time consuming than AMD but quicker than manually leaving a voicemail.
+ **Best uses** – Calling consumers or businesses and leaving generic voicemails.

## Journey best practices
<a name="journey-settings"></a>

As a best practice, give each Amazon Pinpoint journey a single, well-defined goal rather than covering a customer's entire experience in one journey. Keep the scope narrow, such as one goal, one audience, and one time window. A narrow scope lets you measure whether the journey works and adjust it. You can then chain related journeys together, using the results of one journey to decide who enters the next.

For example, a first journey can welcome new customers and suggest first steps during their first seven days. Based on how each customer responds, you route them into a follow-up journey that matches their level of engagement. If your customers engaged heavily, the follow-up journey provides advanced next steps. If they engaged less, it promotes other products or services. Because each journey stays focused on one goal, you can measure its results and improve it over time.

After you define a goal for your journey, choose journey settings that support it. The settings define the timing, volume, and frequency with which any part of a journey can engage participants. 

**Note**  
The following steps assume that you have at least one project and one journey in Amazon Pinpoint. If not, see [Managing Amazon Pinpoint projects](https://docs.aws.amazon.com/pinpoint/latest/userguide/projects-manage.html), and [Create a journey](https://docs.aws.amazon.com/pinpoint/latest/userguide/journeys-create.html), both in the *Amazon Pinpoint User Guide*

**To access journey settings**

1. Open the Amazon Pinpoint console at [https://console.aws.amazon.com/pinpoint/](https://console.aws.amazon.com/pinpoint/).

1. In the navigation pane, choose **Journeys**, then open a journey with a status of **Draft** or **Paused**. 

   You can also choose **Stop journey** to stop a journey.

1. Open the **Actions** list and choose **Settings**. 

1. Expand the following sections to implement the various best practices.

### Time zone detection
<a name="time-zone-mgt"></a>

Time zone detection helps estimate an endpoint's time zone based on `Endpoint.Location.Country` and any combination of `Endpoint.Address` and `Endpoint.Location.PostalCode`. The endpoint's time zone is used to avoid calling at inappropriate times of the day, when quiet time is configured, and also when a journey sends messages based on a local time zone. Time zone estimation is only performed on endpoints that do not have a value for the `Demographic.Timezone` attribute.

**Note**  
AWS GovCloud (US-West) does not support time zone detection.

If a journey contains endpoints with multiple time zones:
+ When you enable `Recipient's local time zone`: 
  + The journey calls or sends a message according to the latest time zone for an endpoint.
  + The journey stops sending when all messages have been sent, or according to the earliest time zone for an endpoint.

### Journeys with endpoints in multiple time zones and quiet time
<a name="quiet-time-journeys"></a>

When you enable **Quiet time**, and you have endpoints on multiple time zones, the journey does not call or send messages to an endpoint during the quiet time of any timezone. The journey only calls and sends messages when all the endpoints can receive them, as controlled by the journey's sending rules.

For example, if your journey's quiet time runs from 20:00 (8:00 PM) to 08:00 (8:00 AM), and the journey uses endpoints in UTC-8 America/Los\_Angeles and UTC-5 America/New\_York, the journey starts sending messages at 08:00 America/Los\_Angeles (11:00 America/New\_York) and stops sending messages at 17:00 America/Los\_Angeles (20:00 America/New\_York).

### Store and use local time zones
<a name="use-local-time-zones"></a>

To optimize participant engagement in a journey that has a scheduled start and end time, configure the journey to use each participant's local time zone. This helps to make sure that journey activities occur when a participant is most likely to participate in those activities.

**To use recipient time zones**
+ Under **When to send**, choose the **Recipeints local time zone** radio button.

**Note**  
That setting's usefulness depends on whether you store local time zone values in the endpoint definitions for participants. If you use this setting and the endpoint definition for a participant doesn't specify a time zone, Amazon Pinpoint doesn't include the participant in the journey. To avoid this issue, use the `Demographic.Timezone` attribute to store time zone information for participants. This is a standard attribute provided by Amazon Pinpoint.

### Address quiet time conflicts
<a name="address-qt-conflicts"></a>

If you configure an activity to send messages at a time that conflicts with the quiet-time settings for the journey, Amazon Pinpoint doesn't send messages until the quiet time ends. If you chose to resume sending messages after quiet time ends, Pinpoint also sends any messages held during quiet time. If not, it drops the held messages.

### Journey limits
<a name="advanced-limits"></a>

For certain use cases, such as telemarketing, organizations limit attempts to call an endpoint over a certain number of days. Amazon Pinpoint provides the following ways to configure the number of attempts: 
+ Specify the maximum contact attempts made to an endpoint in a 24 hour period.
+ Specify the maximum number of times you can reach an endpoint for a particular journey, and across journeys.
+ Set a rolling limit by specifying the maximum number of times you can reach an endpoint within a certain time period. For example, contact an endpoint at most 2 times over the next 7 days.

The following image shows the various journey limit settings.

![The advanced journey settings.](http://docs.aws.amazon.com/connect/latest/adminguide/images/cmpgn-journey-advanced-settings.png)


## Schedule best practices
<a name="schedule-settings"></a>

Connect Customer outbound campaigns enable you to limit calls to certain times of day and avoid calls during quiet times in the evening or during weekends. You can also set calling exceptions in an Amazon Pinpoint journey. The exceptions overwrite the sending times configured for days of the week.

We recommend using both features. For more information about scheduling in Connect Customer, see . For more information about scheduling in Amazon Pinpoint, see [Step 4: Choose when to send the campaign](https://docs.aws.amazon.com/pinpoint/latest/userguide/campaigns-schedule.html), in the *Amazon Pinpoint User Guide*.

In addition to exceptions, you can:
+ Stop calls from predictive and progressive campaigns by logging all agents out of the campaign queue.
+ Use the Connect Customer console to manually pause a campaign.

## Best practices for activity settings
<a name="activity-no-call"></a>

In the **Entry** activity of your journey, only use the **Add participants from a segment** option.

## Do Not Call best practices
<a name="dnc"></a>

Many countries have created DNC (Do Not Call) lists. These allow telephone subscribers to not receive marketing calls. Companies must check customer phone numbers against such DNC lists, and remove those numbers before placing a call. You use Amazon Pinpoint to manage DNC lists in outbound campaigns.

Journeys allow you to check the status of an endpoint against third-party data sources before sending the messages. You can also add an AWS Lambda function that conducts external DNC checks and does or does not dial based on the response.

The following image shows the suggested DNC flow.

![Image showing the DNC flow described in the text above.](http://docs.aws.amazon.com/connect/latest/adminguide/images/cmpgn-dnc-flow.png)


## Best practices for managing redials
<a name="manage-redials"></a>

The following sections provide best practices for managing redials and differentiating your call center from spammers.

### Automate workflows and use multiple channels
<a name="workflow-channels"></a>

As a best practice, don't persistently call leads and hope the contact answers. The more you call, the less likely the contact might be to answer. Instead, use automation to move the contact to another list and call back 30 days later, then perhaps 60 days later.

Also, look at the number of times a call goes to voicemail. At some point, you might want to stop calling that lead.

An optimal strategy uses automated workflows with multiple communication channels to build an outreach cadence. For example, you start with a phone call, then send an SMS message, then an email. This can significantly increase the chances of contacting the lead. For more information about setting up multiple channels, see:
+  [Tutorial: Using Postman with the Amazon Pinpoint API](https://docs.aws.amazon.com/pinpoint/latest/developerguide/tutorials-using-postman.html), in the *Amazon Pinpoint Developer Guide*.
+  [Tutorial: Setting up an SMS registration system](https://docs.aws.amazon.com/pinpoint/latest/developerguide/tutorials-two-way-sms.html), in the *Amazon Pinpoint Developer Guide*.

The next sections provide other tips for managing redials.

### Manage your call volume
<a name="call-volume"></a>

The following best practices can help differentiate your call center from spammers and help protect the integrity of your phone numbers.
+ Place no more than 50 calls per area code, per carrier, per day.
+ To configure how often a number is dialed, use the **Send through a contact center** activity with a **Wait** activity in your journey. Amazon Pinpoint supports a maximum of three **Send through a contact center** activities per journey. Use that activity strategically.

  For example, use it when a call is **Not answered**, but choose another follow up method for **Voicemail beep** and **Voicemail no beep**, such as email or SMS. Those channels can still provide in-session engagement with the contact by using hyperlinks in emails, or keyword responses such as YES in SMS, to provide self service or contact an agent. This allows contacts to connect when they want to.

**To limit dialing**

1. As needed, [create a journey in Amazon Pinpoint](https://docs.aws.amazon.com/pinpoint/latest/userguide/journeys-create.html).

1. Set up the journey entry and add the **Send through a contact center** activity.

   For more information about doing that, see [Set up the journey entry activity](https://docs.aws.amazon.com/pinpoint/latest/userguide/journeys-entry-activity.html), in the *Amazon Pinpoint User Guide*.

1. After the activity, add a multivariate split.

   For more information about doing that, see [Set up a multivariate split activity](https://docs.aws.amazon.com/pinpoint/latest/userguide/journeys-add-activities.html#journeys-add-activities-procedures-multivariate-split), in the *Amazon Pinpoint User Guide*.

1. Open the split and add **Branch B** and **Branch C**.

1. Edit the branches in the split as follows:
   + **Branch A**

     1. Open the **Choose a condition** list and select **Event**.

     1. Open the **Choose a journey message activity and event** list and select the **Contact center key**.

     1. Open the **Event** list and select **Not answered**.
   +  **Branch B**
     + Repeat the same steps as Branch A but choose **Voicemail beep**.
   + **Branch C**
     + Repeat the same steps as Branch A but choose **Voicemail no beep**.

1. Add a **Wait** activity after each branch, then edit each **Wait** activity as follows:
   + Branch A

     1. In the **Time period** section, enter **4**.

     1. In the **Unit** list and select **hours**.

     1. Select **Save**.
   + Branch B

     1. In the **Time period** section, enter **1**.

     1. In the **Unit** list and select **hours**.

     1. Select **Save**.
   + Branch C

     1. In the **Time period** section, enter **4**.

     1. In the **Unit** list and select **days**.

     1. Select **Save**.

1. After Branch A, add the **Send through a contact center** activity. Set the parameters of this activity similar as Lab 2.

1. After branches B and C, add the **Send an email** or **Send an SMS** activities. Set up a message template to complete this activity. For more information, see [Amazon Pinpoint message templates](https://docs.aws.amazon.com/pinpoint/latest/userguide/messages-templates.html).

   The following image shows the workflow:  
![Workflow diagram showing contact center, multivariate split, and wait steps for different branches.](http://docs.aws.amazon.com/connect/latest/adminguide/images/cmpgn-redial-multi-flow.png)