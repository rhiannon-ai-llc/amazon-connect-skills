

# Create a flow and add your conversational AI bot
<a name="create-bot-flow"></a>

This topic explains how to add a previously created conversational AI bot to a flow. 

1. On the navigation menu in Connect Customer, choose **Routing**, **Flows**, **Create flow**, and type a name for the flow.

1. Under **Interact**, drag a [Get customer input](get-customer-input.md) block onto the designer, and connect it to the **Entry ** point block.

1. Choose the [Get customer input](get-customer-input.md) block to open it.

1. On the Amazon Lex tab, use the dropdown menus to select the bot you created earlier and the alias, as shown in the following image.  
![The Get customer input block properties, the Amazon Lex tab.](http://docs.aws.amazon.com/connect/latest/adminguide/images/get-customer-input-lextab.png)

1. Under **Customer prompt or bot initialization**, choose **Text-to-speech or chat text**.

1. Type a message that provides callers with information about what they can do. For example, use a message that matches the intents used in the bot, such as *To check your account balance, press or say 1. To speak to an agent, press or say 2*. The following image shows this message on the properties page of the [Get customer input](get-customer-input.md) block.  
![The customer prompt or bot initialization section of the Get customer input block.](http://docs.aws.amazon.com/connect/latest/adminguide/images/customer-prompt-bot-initialization.png)

1. Under **Intents**, choose **Add an intent**, and then enter or search for the customer intents that should trigger the bot.   
![The Intents section, the Add an intent button, search button.](http://docs.aws.amazon.com/connect/latest/adminguide/images/add-intent.png)

   When you search for intents, you can filter by the locale. The locale is only used for filtering, it is not tied to the locale when the bot is triggered. For example, you might find the BookHotel intent by using the English (US) locale, but the intent can be successfully returned in both English (US) and English (GB).

   For more information on finding intents, see [How to find intents](#find-notlisted-intents). 

   The following image shows the dialog box to filter intents by locale.  
![The search option, the Filter using locale to add intent dialog box.](http://docs.aws.amazon.com/connect/latest/adminguide/images/filter-intents.png)

1. Choose **Save**.

**Important**  
If you're using an Amazon Lex V2 bot, your language attribute in Connect Customer must match the language model used to build your Lex bot. This is different than Amazon Lex (Classic). Use a [Set voice](set-voice.md#set-voice-lexv2bot) block to indicate the Connect Customer language model, or use a [Set contact attributes](set-contact-attributes.md) block.

## How to find intents for Amazon Lex V1 bots, cross-Region bots, or dynamically set bots
<a name="find-notlisted-intents"></a>

The **Intents** dropdown box does not list intents for Amazon Lex V1 bots, cross region bots, or if the bot ARN is dynamically set. For these intents, try the following options to find them.
+ Check whether the **AmazonConnectEnabled** tag is set to `True`:

  1. Open the Amazon Lex console, choose **Bots**, select the bot, then choose **Tags**.

  1.  If the **AmazonConnectEnabled** tag is not present, add **AmazonConnectEnabled = True**.

  1.  Return to the Connect Customer admin website. Refresh the flow designer to see the selections in **Get customer input** block.
+ Check if the version is associated with the alias: 

  1. In Connect Customer admin website, choose **Routing**, **Flows**, the bot, **Aliases**. Verify that **Use in flow and flow modules** is enabled, as shown in the following image.  
![The Aliases tab, the Use in flow and flow modules toggle.](http://docs.aws.amazon.com/connect/latest/adminguide/images/bot-alias-enabled.png)

  1. Refresh the flow designer to see the selections in **Get customer input** block.