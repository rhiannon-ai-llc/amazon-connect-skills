

# Monitor automated interactions (IVR) in Connect Customer
<a name="monitor-automated-interaction-logs"></a>

You can use automated interaction logs to review the automated portion of your customers' Connect Customer experience . The interaction logs appear on the **Contact details** page. They include the following information:
+ Key interaction points, that is, flows, prompts, menus, keypad selections.
+ A full bot transcript.

 You can use the logs to monitor and improve your automated customer interactions, and maintain audio and system execution records of the interaction for compliance purposes.

## Enable automated interaction logs
<a name="enable-automated-interaction-logs"></a>

Complete the following steps to check that automated interaction logs are enabled for your Connect Customer instance.

**Note**  
Currently, Connect Customer doesn’t support S3 buckets with [Object Lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html) enabled. 

1. Open the Connect Customer console at [https://console.aws.amazon.com/connect/](https://console.aws.amazon.com/connect/).

1. Automated interactions logs are saved to the **S3 bucket you configured for call recordings**. If the call recordings feature is not yet enabled for your instance, enable it now. 

   1. On the navigation pane, choose **Data storage**, **Call recordings**, **Edit**, **Enable call recording**, and create or select your S3 bucket. 

1. In the navigation pane, choose **Flows**.

1. Under the **Amazon Lex Bots** section, select **Enable Bot Analytics, Transcripts, and AI Agent Traces in Amazon Connect**. Choose this option to log a full transcript of the Amazon Lex portion of the customer's experience. The transcript and traces is then available for you to read on the **Contact details** page.
**Note**  
If you previously enabled **Bot Analytics, Transcripts, and AI Agent Traces in Amazon Connect** (prior to June 5, 2026), you must disable and re-enable this setting to activate the AI agent traces feature.

1. Under the **Automated interaction logs** section, select **Enable Automated Interaction Logs**. This enables you to view Flow details, Lex bot, and AI agent traces on the **Contact details** page.

## Permissions for automated interaction logs
<a name="permissions-automated-interaction-logs"></a>

To keep customer data secure, you can set up permissions to have granular control over who can access automated interaction logs. Access to automated interaction logs are gated by the following security profile permissions:
+ **Flows** and **Flow modules – View** permissions: These permissions are required to see flow and module specific data on the automated interaction logs.
+ **Recordings and Transcripts** - **Automated interaction voice (IVR) transcripts (unredacted)** permissions: These permissions are required to access logs of the IVR interaction such as keypad inputs in response to IVR prompts, transcripts of Lex interactions, AI agent traces and more.

## Navigate automated interactions logs and audio recording
<a name="navigate-automated-interaction-logs"></a>

The following image shows an example of an automated interaction log on the **Contact details** page on the Connect Customer admin website.

![An example of an automated interaction log.](http://docs.aws.amazon.com/connect/latest/adminguide/images/automated-interaction-log.png)


**Note**  
AI agent trace details are currently available for the voice channel.

**To navigate the log**

1. Use tabs to toggle between the automated interaction and agent interaction to see the end-to-end interaction of your customer.

1. Choose **Show flow & trace details** to show or hide system details about the flows and flow blocks.
**Note**  
Please allow up to 30 minutes after a contact terminates for the Automated Interaction Log to become available, and the toggle to be activated.

1. Choose the flow and block hyperlinks to open the flow designer in a new tab, enabling you to quickly follow along with your flow.

1. Choose **Play** to play the specific prompt within your audio recording file. 
**Note**  
If no audio recording is available, the Play option does not appear.

1. Quickly see where errors have occurred including customer timeouts or Lambda function errors.

1. See where bot intents are detected and resolved.

1. Knowledge base citation reference is available under the Prompt (inference span) under Span details, when configured and available. To make sure you have your citations configured, see [Knowledge base retrieval configuration](https://docs.aws.amazon.com/connect/latest/adminguide/multiple-knowledge-base-setup-and-content-segmentation.html#add-citation-data-ai-agent-trace).

1. To learn more about enabling AI agent traces, see [AI agent traces](ai-agent-traces.md).