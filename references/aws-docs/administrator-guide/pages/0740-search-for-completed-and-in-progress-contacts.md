

# Search for completed and in-progress contacts in Connect Customer
<a name="contact-search"></a>

**Note**  
End of support notice: On May 20, 2026, AWS will end support for Amazon Connect Customer Voice ID. After May 20, 2026, you will no longer be able to access Voice ID on the Amazon Connect Customer console, access Voice ID features on the Connect Customer admin website or Contact Control Panel, or access Voice ID resources. For more information, visit [Amazon Connect Customer Voice ID end of support](https://docs.aws.amazon.com/connect/latest/adminguide/amazonconnect-voiceid-end-of-support.html). 

This topic is for administrators and contact center managers who need to search for contacts using the Connect Customer admin website. For the APIs used to search for contacts programmatically, see [APIs to search contacts](#apis-search-contacts). 

**Topics**
+ [Important things to know](#important-contact-search)
+ [Key search features](#key-search-features)
+ [Manage who can search for contacts and access detailed information](#required-permissions-search-contacts)
+ [How to search for a contact](#how-to-search-contacts)
+ [Additional fields: Add columns to your search results](#additional-fields)
+ [Download search results](#download-search-results)
+ [APIs to search contacts](#apis-search-contacts)
+ [Search for in-progress contacts in Connect Customer](search-in-progress-contacts.md)
+ [Search for contacts in Connect Customer by using custom contact attributes or contact segment attributes](search-custom-attributes.md)

## Important things to know
<a name="important-contact-search"></a>
+ You can search for contacts as far back as two years ago.
+ You can search for both completed and in-progress contacts. For contacts handled by agents, a contact is only marked as completed after the agent has completed After Contact Work (ACW).
+ The ability to search for in-progress contacts varies by channel (see [Contact events data model](contact-events.md#contact-events-data-model) for reference):
  + **Voice**
    + You can search for in-progress queued callbacks after they are queued, connected to an agent or disconnected.
    + For other voice contacts, you can search them only after they are connected to an agent, or have been disconnected. Queued in-progress voice contacts (with the exception of callbacks) are not shown on the **Contact search** page.
  + **Chat**: You can search for contacts after they are connected to system, queued, connected to an agent or disconnected.
  + **Tasks** and **Email**: You can search for all in-progress after they are initiated.
+ The search results for a given query are limited to the first 10K results returned.
+ You cannot search for multiple contact IDs at the same time.

## Key search features
<a name="key-search-features"></a>
+ [Search by custom contact attributes](search-custom-attributes.md) (user-defined attributes).
+ [Search for contacts that are in progress](search-in-progress-contacts.md) or completed using the **Contact status** filter.
+ Search a time range up to 8 weeks. Within the time range filter, you can specify the **Timestamp type**. This enables you to specify the time range. You can choose from initiated, connected to agent, disconnected, and scheduled timestamps.
**Important**  
Time range filter on Contact search has Timestamp type set to "Initiated" by default. Before the Timestamp type selection was introduced, the Timestamp type used by the Time Range filter was "Disconnected".
Saved searches on Contact search created before the launch of the ability to search for in-progress contacts (launched September 2023) have been updated with the filters Contact status = "Completed" and Timestamp type = "Disconnected". These selections were implied before the launch of in-progress contacts.
+ Multi-select filters for agent names, contact queues and the name of the initial flow for the contact.
+ Filter for agent hierarchy. You can progressively apply filters to drill-down into agent hierarchy levels. 
**Note**  
When you select multiple values at any hierarchy level, you cannot filter on the next hierarchy level(s).
+ Filter contacts by channel and channel subtype, such as SMS.
+ Filter to search for email contacts using email address (To, From and CC) and email subject. Searching on an email subject is not case sensitive. Also, searching for a subset of words within an email subject provides search results. For example, if you enter **inquiry**, Connect Customer return emails with the subject **Customer Inquiry**.
+ Filters for [conversation analytics](analyze-conversations.md). You can search for contacts that have conversational analytics enabled. for example, **Conversational analytics: Voice - Agent interaction** returns contacts where the agent interaction has been analyzed by conversational analytics. You can [search for Contact categories](search-conversations.md#contact-category-search) by specifying the full category name. Choose to search using **Match any** or **Match all** or **Match none**. For example, you can search contacts with both "category A" and "category B", or with either one of the two categories. 

   For the complete list of conversational analytics filters, see [Search conversations analyzed by conversational analytics](search-conversations.md). You can apply these filters only if your organization has enabled conversational analytics. 

  In the **Add filter** drop-down box, the conversational analytics filters have **CL** next to them. You can apply these filters only if your organization has enabled conversational analytics.   
![The contact search page, the filters section, the filter dropdown menu.](http://docs.aws.amazon.com/connect/latest/adminguide/images/contact-lens-search-contact-category-1.png)

  If you want to remove the conversational analytics filters from a user's drop-down list, remove the following permissions from their security profile: 
  + **Search contacts by conversation**: This controls access to the sentiment scores, non-talk time, and category searches.
  +  **Search contacts by keywords**: This controls access to the keywords search.
  +  **Conversational analytics**: On the **Contact details** page, this displays graphs that summarize conversational analytics.
+ Filters for recordings. Using the **recording** filter, you can filter for contacts with a screen recording (video) or audio recording (voice). 
+ Filter for Active Region. Search for contacts by the AWS Region where they were handled. This filter is available for Connect Customer instances using global resiliency, where contacts might be handled in a different AWS Region than the region you are logged into.
**Important**  
Some Connect Customer features might be unavailable when accessing cross-region contact data. For complete details, refer to the [Set up Connect Customer Global Resiliency](setup-connect-global-resiliency.md).
+ Filters for [Voice ID](voice-id.md). You can search for the Voice ID authentication and fraud detection status of contacts, if your organization has enabled Voice ID. To access this functionality, on your security profile, you need **Analytics and Optimization**, **Voice ID - attributes and search** - **View** permission.

  The following image shows the filters available to search Voice ID: **Authentication result**, **Fraud detection result**, **Speaker actions**.  
![The filter dropdown menu, filters for Voice ID.](http://docs.aws.amazon.com/connect/latest/adminguide/images/voiceid-search-filters.png)

## Manage who can search for contacts and access detailed information
<a name="required-permissions-search-contacts"></a>

Before users can search for contacts in Connect Customer, or access detailed contact information, they need to be assigned to the **CallCenterManager** security profile, or have the following **Analytics and Optimization** permissions:
+ At least one of the following permissions is required to view contacts on **Contact search** and **Contact details** pages:
  + **Contact search - View**: Allows a user to access all contacts on **Contact search** and **Contact details** pages.
  + **View my contacts - View**: On the **Contact search** and **Contact details** pages, allows agents to view only those contacts that they handled.
+ **Restrict contact access** (Optional): Manage a user's access to results on the **Contact search** page based on their agent hierarchy group. For example:
  + Agents who are assigned to AgentGroup-1 can only view contact records for contacts handled by agents in that hierarchy group, and any groups below them. (If they have permissions for **Recorded conversations**, they can also listen to call recordings and view transcripts.)
  + Agents assigned to AgentGroup-2 can only access contact records for contacts handled by their group, and any groups below them. 
  + Managers and others who are in higher level groups can view contact records for contacts handled by all the groups below them, such as AgentGroup-1 and 2.

  For this permission, **All** = **View** since **View** is the only action granted.

  For more information about hierarchy groups, see [Organize agents into teams and groups for reporting and access by creating hierarchies](agent-hierarchy.md).
**Important**  
Deleting a hierarchy level severs the link to existing contacts. This action can not be reversed.
When you change a user's hierarchy group, it might take a couple of minutes for their contact search results to reflect their new permissions.

  The following table lists the typical permissions and what contacts can be views on **Contact search** and **Contact details** pages.    
[See the AWS documentation website for more details](http://docs.aws.amazon.com/connect/latest/adminguide/contact-search.html)
**Important**  
We do not recommend assigning permissions in any other combination than what is shown in the preceding table.
+ **Conversational analytics**: On the ** Contact details** page for a contact, you can view graphs that summarize conversational analytics: customer sentiment trend, sentiment, and non-talk time. 
+ **Call recordings (redacted) - Access**: If your organization uses conversational analytics, you can assign this permission so agents access only those agent call recordings in which sensitive data has been redacted.
+ **Contact transcripts (redacted) - Access**: If your organization uses conversational analytics, you can assign this permission so agents access only those contact transcripts in which sensitive data has been redacted.
+ **Call recordings (unredacted) - Access**: Use this permission to manage who can access recordings on the **Contact search** and **Contact details** pages. If desired, you can use **Restrict contact access** to make sure they only have access to detailed information for those contacts handled by their hierarchy group.
+ **Contact transcripts (unredacted) - Access**: Use this permission to manage who can view unredacted chat and email conversations, and unredacted voice transcripts produced by conversational analytics on the **Contact search** and **Contact details** pages. If desired, you can use **Restrict contact access** to make sure they only have access to detailed information for those contacts handled by their hierarchy group.
+ **Evaluation forms - perform evaluations**: Allows users to [search for](search-evaluations.md) evaluations by evaluation form, score, last updated date/range, evaluator, and status. 
+ **Voice ID - attributes and search**: If your organization uses Voice ID, users with this permission can search for and view Voice ID results in the **Contact detail** page. 
+ **Users - View** permission: You must have this permission to use the **Agent** filter on the **Contact search** page.

By default, the Connect Customer **Admin** and **CallCenterManager** security profiles have these permissions.

For information about how to add more permissions to an existing security profile, see [Update security profiles in Connect Customer](update-security-profiles.md).

## How to search for a contact
<a name="how-to-search-contacts"></a>

1. Log in to Connect Customer with a user account that has [permissions to access contact records](#required-permissions-search-contacts).

1. In Connect Customer choose **Analytics and optimization**, **Contact search**.

1. Use the filters on the page to narrow your search. For date, you can search up to 8 weeks at a time.

**Tip**  
To see if a conversation was recorded, you need to be assigned to a profile that has **Manager monitor** permissions. If a conversation was recorded, by default the search result will indicate so with an icon in the **Recording** column. You won't see this icon if you don't have permission to review the recordings.

## Additional fields: Add columns to your search results
<a name="additional-fields"></a>

Use the options under **Additional fields** to add columns in your search results. These options are not used to filter your search.

For example, if you want to include columns for **Agent Name** and **Routing profile** in your search output, choose those columns here.

**Tip**  
The **Is transferred out** option indicates whether the contact was transferred out to another agent, queue, or an external number. This option only indicates cold transfers, where the agent disconnected before the contact was transferred. For the date and time (in UTC time) when the transfer was connected, see `TransferCompletedTimestamp` in the [ContactTraceRecord](ctr-data-model.md#ctr-ContactTraceRecord). 

## Download search results
<a name="download-search-results"></a>

You can download up to 3,000 search results at a time. 

## APIs to search contacts
<a name="apis-search-contacts"></a>

Use the following APIs to search contacts programmatically:
+ [SearchContacts](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchContacts.html)
+ [DescribeContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeContact.html)
+ [DescribeContactEvaluation](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeContactEvaluation.html)