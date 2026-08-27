

# Contact data in the Connect Customer data lake
<a name="data-lake-contact-data"></a>

The following tables contain contact data.

**Topics**
+ [Contact record](#data-lake-contacts-record)
+ [Contact statistic record](#data-lake-contact-statistic-record)

## Contact record
<a name="data-lake-contacts-record"></a>

**Table name:** `contact_record`

**Description:** The primary contact record containing comprehensive contact data including agent details, queue information, timestamps, device info, chat metrics, quality metrics, and contact chain references. This is the largest table in the data lake with over 100 columns.

**Primary key:** `instance_id, contact_id`

**Partition key:** `initiation_timestamp` (daily)

**Join keys:**
+ `instance_id` — Joins to all tables
+ `contact_id` — Joins to Contact Statistic Record, Contact Lens, Contact Evaluation Record, Contact Flow Events, AI tables
+ `initial_contact_id`, `previous_contact_id`, `related_contact_id`, `next_contact_id` — Self-joins for contact chains
+ `agent_id` — Joins to Agent Statistic Record (as `user_id`), Agent Queue Statistic Record (as `user_id`), Agent Event (as `agent_arn`), users (as `user_id`)
+ `queue_id` — Joins to Agent Queue Statistic Record, Contact Statistic Record
+ `agent_routing_profile_id` — Joins to routing\_profiles (as `agent_routing_profile_id`)
+ `agent_hierarchy_groups_level_*_id` — Joins to agent\_hierarchy\_groups
+ `campaign_Id` — Joins to Outbound Campaign Events (as `campaign_id`)


|  **Column**  |  **Type**  |  **Nullable**  |  **Description**  | 
| --- | --- | --- | --- | 
|  instance\_id  |  string  |  No  |  The ID of the Connect Customer instance.  | 
|  aws\_account\_id  |  string  |  Yes  |  The ID of the AWS account that owns the contact.  | 
|  contact\_id  |  string  |  No  |  The ID of the contact in the contact record.  | 
|  initial\_contact\_id  |  string  |  Yes  |  The unique identifier for the contact associated with the first interaction between the customer and your contact center. Use the initial contact ID to track contacts between flows.  | 
|  previous\_contact\_id  |  string  |  Yes  |  The unique identifier for the contact before it was transferred. Use the previous contact ID to trace contacts between flows.  | 
|  related\_contact\_id  |  string  |  Yes  |  Each time a contact is connected to an agent, a new contact record is created. The contact records for a contact are linked together through the contactId fields: related.  | 
|  next\_contact\_id  |  string  |  Yes  |  Each time a contact is connected to an agent, a new contact record is created. The contact records for a contact are linked together through the contactId fields: initial, next, previous.  | 
|  channel  |  string  |  Yes  |  The method used to contact your contact center: VOICE, CHAT, TASK, EMAIL.  | 
|  initiation\_method  |  string  |  Yes  |  How the contact was initiated. Valid values include: INBOUND, OUTBOUND, TRANSFER, CALLBACK, QUEUE\_TRANSFER, EXTERNAL\_OUTBOUND, MONITOR, DISCONNECT, and API . | 
|  initiation\_timestamp  | Timestamp  |  Yes  | The contact initiation Timestamp.  | 
|  connected\_to\_system\_timestamp  | Timestamp  |  Yes  |  The Timestamp marking the date and time the customer endpoint connected to Connect Customer, in UTC time. For INBOUND, this matches InitiationTimestamp. For OUTBOUND, CALLBACK, and API, this is when the customer endpoint answers. | 
|  last\_update\_timestamp  | Timestamp  |  Yes  |  The Timestamp, which shows the last time the data lake touched a record in the data lake.  | 
|  scheduled\_timestamp  | Timestamp  |  Yes  |  The date and time when this contact was scheduled to trigger the flow to run, in UTC time. This is supported only for the task channel.  | 
|  transfer\_completed\_timestamp  | Timestamp  |  Yes  |  The Timestamp for the completion of the transfer.  | 
|  disconnect\_timestamp  |  Timestamp  |  Yes  | The contact disconnect Timestamp.  | 
|  disconnect\_reason  |  string  |  Yes  |  The reason for disconnect of the call.  | 
|  queue\_duration\_ms  |  bigint  |  Yes  |  The duration that a contact spent waiting in the queue in milliseconds.  | 
|  queue\_dequeue\_timestamp  | Timestamp  |  Yes  |  The Timestamp of contacts transferred out of the queue from another queue during a Customer queue flow.  | 
|  queue\_enqueue\_timestamp  | Timestamp  |  Yes  |  The Timestamp of contacts transferred into the queue from another queue during a Customer queue flow.  | 
|  queue\_name  |  string  |  Yes  |  The name of the queue.  | 
|  queue\_arn  |  string  |  Yes  |  ARN of the queue.  | 
|  queue\_id  |  string  |  Yes  |  ID of the queue.  | 
|  agent\_connection\_attempts  |  bigint  |  Yes  |  The number of times Amazon Connect Customer attempted to connect this contact with an agent.  | 
|  agent\_connected\_to\_agent\_timestamp  | Timestamp  |  Yes  |  The Timestamp the contact was connected to the agent.  | 
|  agent\_interaction\_duration\_ms  |  bigint  |  Yes  |  The total time that agents spent interacting with customers  in milliseconds.  | 
|  agent\_customer\_hold\_duration\_ms  |  bigint  |  Yes  |  Total time that agents and contact were on hold  in milliseconds.  | 
|  agent\_number\_of\_holds  |  bigint  |  Yes  |  The count of contacts that were placed on hold by the agent  | 
|  agent\_longest\_hold\_duration\_ms  |  bigint  |  Yes  |  The longest time, in whole seconds, that the customer was put on hold by the agent.  | 
|  agent\_after\_contact\_work\_start\_timestamp  | Timestamp  |  Yes  |  The Timestamp marking the start of the AfterContactWork state.  | 
|  agent\_after\_contact\_work\_end\_timestamp  |  Timestamp  |  Yes  |  The Timestamp marking the end of the AfterContactWork state.  | 
|  agent\_after\_contact\_work\_duration\_ms  |  bigint  |  Yes  |  The total time that an agent spent doing ACW for a contact in milliseconds. In some businesses, also known as Call Wrap Up time.  | 
|  attributes  |  map(string,string)  |  Yes  |  A contact attribute represents this data as a key-value pair. You might think of it as a field name together with the data entered into that field.  | 
|  agent\_username  |  string  |  Yes  |  The user name of the agent, as entered in their Connect Customer user account.  | 
|  agent\_arn  |  string  |  Yes  |  The ARN of the agent, as created in their Connect Customer user account.  | 
|  agent\_id  |  string  |  Yes  |  The ID of the agent, as created in their Connect Customer user account.  | 
|  instance\_arn  |  string  |  Yes  |  The ARN of the Connect Customer instance.  | 
|  agent\_hierarchy\_groups\_level\_1\_name  |  string  |  Yes  |  The hierarchy name the agent is assigned to, for first level.  | 
|  agent\_hierarchy\_groups\_level\_1\_arn  |  string  |  Yes  |  The hierarchy ARN the agent is assigned to, for first level.  | 
|  agent\_hierarchy\_groups\_level\_1\_id  |  string  |  Yes  |  The hierarchy ID the agent is assigned to, for first level.  | 
|  agent\_hierarchy\_groups\_level\_2\_name  |  string  |  Yes  |  The hierarchy name the agent is assigned to, for second level.  | 
|  agent\_hierarchy\_groups\_level\_2\_arn  |  string  |  Yes  |  The hierarchy ARN the agent is assigned to, for second level.  | 
|  agent\_hierarchy\_groups\_level\_2\_id  |  string  |  Yes  |  The hierarchy ID the agent is assigned to, for second level.  | 
|  agent\_hierarchy\_groups\_level\_3\_name  |  string  |  Yes  |  The hierarchy name the agent is assigned to, for third level.  | 
|  agent\_hierarchy\_groups\_level\_3\_arn  |  string  |  Yes  |  The hierarchy ARN the agent is assigned to, for third level.  | 
|  agent\_hierarchy\_groups\_level\_3\_id  |  string  |  Yes  |  The hierarchy ID the agent is assigned to, for third level.  | 
|  agent\_hierarchy\_groups\_level\_4\_name  |  string  |  Yes  |  The hierarchy name the agent is assigned to, for fourth level.  | 
|  agent\_hierarchy\_groups\_level\_4\_arn  |  string  |  Yes  |  The hierarchy ARN the agent is assigned to, for fourth level.  | 
|  agent\_hierarchy\_groups\_level\_4\_id  |  string  |  Yes  |  The hierarchy ID the agent is assigned to, for fourth level.  | 
|  agent\_hierarchy\_groups\_level\_5\_name  |  string  |  Yes  |  The hierarchy name the agent is assigned to, for fifth level.  | 
|  agent\_hierarchy\_groups\_level\_5\_arn  |  string  |  Yes  |  The hierarchy ARN the agent is assigned to, for fifth level.  | 
|  agent\_hierarchy\_groups\_level\_5\_id  |  string  |  Yes  |  The hierarchy ID the agent is assigned to, for fifth level.  | 
|  agent\_routing\_profile\_name  |  string  |  Yes  |  The name of routing profile for the agent.  | 
|  agent\_routing\_profile\_arn  |  string  |  Yes  |  The ARN of routing profile for the agent.  | 
|  agent\_routing\_profile\_id  |  string  |  Yes  |  The ID of the routing profile for the agent.  | 
|  agent\_voice\_enhancement\_mode  |  string  |  Yes  |  The voice enhancement mode used by the agent. Valid values: VOICE\_ISOLATION \| NOISE\_SUPPRESSION \| NONE. A value of null indicates this mode has not yet been set for this user.  | 
|  aws\_contact\_trace\_record\_format\_version  |  string  |  Yes  |  The record format version.  | 
|  campaign\_Id  |  string  |  Yes  |  The ID associated with an outbound campaign to assist with tracking campaigns.  | 
|  customer\_endpoint\_type  |  string  |  Yes  |  The type of the customer endpoint. Valid value is TELEPHONE\_NUMBER.  | 
|  customer\_endpoint\_address  |  string  |  Yes  |  The customer or external third party participant endpoint address.  | 
|  transferred\_endpoint\_type  |  string  |  Yes  |  The customer or external third party participant transferred endpoint type.  | 
|  transferred\_endpoint\_address  |  string  |  Yes  |  The customer or external third party participant transferred endpoint address.  | 
|  system\_endpoint\_type  |  string  |  Yes  |  The type of the system endpoint. Valid value is TELEPHONE\_NUMBER.  | 
|  system\_endpoint\_address  |  string  |  Yes  |  The system endpoint type address. | 
|  recording\_deletion\_reason  |  string  |  Yes  |  If the recording was deleted, this is the reason entered for the deletion.  | 
|  recording\_location  |  string  |  Yes  |  The location, in Amazon S3, for the recording.  | 
|  recording\_status  |  string  |  Yes  |  The recording status. Valid values: AVAILABLE \| DELETED \| NULL.  | 
|  recording\_type  |  string  |  Yes  |  The recording type. Valid values: AUDIO.  | 
|  answering\_machine\_detection\_Status  |  string  |  Yes  |  The status of whether an answering machine was detected. | 
|  voice\_id\_result\_authentication\_result  |  string  |  Yes  |  The voice authentication information for the call.  | 
|  voice\_id\_result\_fraud\_detection\_watch\_list\_id  |  string  |  Yes  |  The fraud detection information for the call for watch list.  | 
|  voice\_id\_result\_speaker\_id  |  string  |  Yes  |  The fraud detection result produced by Voice ID, processed against the current session state and streamed audio of the speaker.  | 
|  voice\_id\_result\_fraud\_detection\_result  |  string  |  Yes  |  The fraud detection result information for the call.  | 
|  voice\_id\_result\_fraud\_detection\_fraudster\_Id  |  string  |  Yes  |  The fraud detection information for the call detecting a fraudster.  | 
|  external\_third\_party\_interaction\_duration\_ms  |  bigint  |  Yes  |  The interaction duration for external third party in milliseconds.  | 
|  voice\_id\_result\_authentication\_minimum\_speech\_ms  |  bigint  |  Yes  |  The minimum authentication score required for a user to be authenticated. Values MIN 0 and MAX 100.  | 
|  voice\_id\_result\_authentication\_score  |  bigint  |  Yes  |  The minimum authentication score required for a user to be authenticated. Values MIN 0 and MAX 100.  | 
|  voice\_id\_result\_authentication\_score\_threshold  |  bigint  |  Yes  |  The minimum authentication score required for a user to be authenticated. Values MIN 0 and MAX 100.  | 
|  voice\_id\_result\_fraud\_detection\_risk\_score\_known\_fraudster  |  bigint  |  Yes  |  The detection of fraudsters in a watchlist score for Known Fraudster category.  | 
|  voice\_id\_result\_fraud\_detection\_risk\_score\_synthetic\_speech  |  bigint  |  Yes  |  This score is presented as a combined risk score for Voice Spoofing.  | 
|  voice\_id\_result\_fraud\_detection\_risk\_score\_voice\_spoofing  |  bigint  |  Yes  |  The fraud risk score based on Voice Spoofing, such as playback of audio from Text-to-Speech systems recorded audio.  | 
|  voice\_id\_result\_fraud\_detection\_score\_threshold  |  bigint  |  Yes  |  The threshold for detection of fraudsters in a watchlist that was set in the flow for the contact.  | 
|  agent\_pause\_duration\_ms  |  bigint  |  Yes  |  Agent pause duration for a contact in seconds.  | 
|  voice\_id\_result\_speaker\_enrolled  |  Boolean  |  Yes  |  Enrolled: The caller is enrolled in voice authentication.  | 
|  voice\_id\_result\_speaker\_opted\_out  |  Boolean  |  Yes  |  Opted out: The caller has opted out of voice authentication.  | 
|  media\_streams\_items  |  array(struct(type:string))  |  Yes  |  Information about the media stream used during the contact. Valid values: AUDIO, VIDEO, CHAT.  | 
|  voice\_id\_result\_fraud\_detection\_reasons\_items  |  array(string)  |  Yes  |  Contains fraud types: Known Fraudster and Voice Spoofing.  | 
|  tags\_references\_items  |  map(string,string)  |  Yes  |  Adds the specified tags to the specified resource.  | 
|  contact\_details  |  map(string,string)  |  Yes  |  The details for the contact between agent and caller.  | 
|  contact\_evaluations  |  map(string,struct(form\_id:string,evaluation\_arn:string,status:string, start\_timestamp:timestamp,end\_timestamp:timestamp,delete\_timestamp:timestamp, export\_location:string))  |  Yes  |  The list with the fields and data in the evaluation form.  | 
|  references  |  array(struct(name:string, type:string, value:string, status: string, arn: string))  |  Yes  |  Contains links to other documents that are related to a contact. Type: URL \| ATTACHMENT \| NUMBER \| STRING \| DATE \| EMAIL\_MESSAGE | 
|  email\_recipients  |  array(struct(to\_list: array(struct(display\_name: string, address: string)), cc\_list: array(struct(display\_name: string, address: string)), from\_recipient: struct(display\_name: string, address: string)))  |  Yes  |  The email addresses and display names associated with an email contact, including the To recipients, the CC recipients, and the sender address.  | 
|  additional\_email\_recipients  |  array(struct(to\_list: array(struct(display\_name: string, address: string)), cc\_list: array(struct(display\_name: string, address: string)), from\_recipient: struct(display\_name: string, address: string)))  |  Yes  |  Contains the entire list of email address and display names from the email contact. | 
|  agent\_state\_transitions  |  array(struct(state\_start\_timestamp:timestamp,state\_end\_timestamp:timestamp, state:string))  |  Yes  |  Information about the state transitions of the agent.  | 
|  recordings  |  array(struct(storage\_type:string,location:string,media\_stream\_type:string, participant\_type:string,fragment\_start\_number:string,fragment\_stop\_number:string, start\_timestamp:timestamp,stop\_timestamp:timestamp,status:string, deletion\_reason:string))  |  Yes  |  Information about a voice recording, chat transcript, or screen recording.  | 
|  agent\_device\_platform\_name  |  string  |  Yes  |  Name of the platform that the agent used for the call. | 
|  agent\_device\_platform\_version  |  string  |  Yes  |  Version of the platform that the agent used for the call.  | 
|  agent\_device\_operating\_system  |  string  |  Yes  |  Operating system that the agent used for the call.  | 
|  customer\_device\_platform\_name  |  string  |  Yes  |  Name of the platform that the customer used for the call.  | 
|  customer\_device\_platform\_version  |  string  |  Yes  |  Version of the platform that the customer used for the call.  | 
|  customer\_device\_operating\_system  |  string  |  Yes  |  Operating system that the agent customer for the call.  | 
|  disconnect\_details\_potential\_disconnect\_issue  |  string  |  Yes  |  Indicates the potential disconnection issues for a call. This field is not populated if the service does not detect potential issues.  | 
|  last\_resumed\_timestamp  |  Timestamp  |  Yes  |  The date and time this contact was last resumed, in UTC time.  | 
|  last\_paused\_timestamp  |  Timestamp  |  Yes  |  The date and time this contact was last paused, in UTC time.  | 
|  customer\_voice\_activity\_greeting\_start\_timestamp  |  Timestamp  |  Yes  |  The date and time that measures the beginning of the customer greeting from an outbound voice call, in UTC time.  | 
|  customer\_voice\_activity\_greeting\_end\_timestamp  |  Timestamp  |  Yes  |  The date and time that measures the end of the customer greeting from an outbound voice call, in UTC time.  | 
|  total\_pause\_duration\_ms  |  bigint  |  Yes  |  Total pause duration, including before and after the agent was connected.  | 
|  total\_pause\_count  |  bigint  |  Yes  |  Total number of pauses including when the contact was not connected.  | 
|  quality\_metrics\_agent\_audio |  struct  |  Yes  |  Information about the quality of the agent's media connection. This is a measure of how the agent sounded to the customer.  | 
| quality\_metrics\_customer\_audio  |  struct  |  Yes  |  Information about the quality of the customer's media connection. This is a measure of how the customer sounded to the agent.  | 
| segment\_attributes  |  map(string, string)  |  Yes  |  A set of system defined key-value pairs stored on individual contact segments using an attribute map. The attributes are standard Amazon Connect Customer attributes and can be accessed in flows. Attribute keys can include only alphanumeric, -, and \_ characters.  | 
|  data\_lake\_last\_processed\_timestamp  |  Timestamp  |  Yes  |  Timestamp, which shows the last time the data lake processed the record. This can include transformation and backfill. This field cannot reliably be used to determine data freshness.  | 
| chat\_contact\_metrics\_total\_messages | bigint |  Yes  | The number of chat messages on the contact | 
| chat\_contact\_metrics\_conversation\_close\_time\_ms | bigint |  Yes  | The time it took for a contact to end after the last customer message | 
| chat\_contact\_metrics\_conversation\_turn\_count | bigint |  Yes  | The number of conversation turns in a chat contact | 
| chat\_contact\_metrics\_agent\_first\_response\_timestamp | Timestamp |  Yes  | The agent first response timestamp for a chat contact. | 
| chat\_contact\_metrics\_agent\_first\_response\_time\_ms | bigint |  Yes  | The time for an agent to respond after obtaining a chat contact. | 
| chat\_contact\_metrics\_total\_bot\_messages | bigint |  Yes  | The total number of bot and automated messages on a chat contact. | 
| chat\_contact\_metrics\_total\_bot\_message\_length\_in\_chars | bigint |  Yes  | The total number of characters from bot and automated messages on a chat contact. | 
| chat\_contact\_metrics\_multi\_party | Boolean |  Yes  | A flag indicating whether multiparty chat or supervisor barge were enabled on this contact | 
| chat\_agent\_metrics\_participant\_id | string |  Yes  | The Agent's participant id. | 
| chat\_agent\_metrics\_participant\_type | string |  Yes  | The Agent's participant type. | 
| chat\_agent\_metrics\_conversation\_abandon | Boolean |  Yes  | A flag indicating whether the chat conversation was abandoned by an Agent. | 
| chat\_agent\_metrics\_messages\_sent | bigint |  Yes  | The number of chat messages sent by Agent. | 
| chat\_agent\_metrics\_num\_responses | bigint |  Yes  | The number of responses sent by Agent to Customer. | 
| chat\_agent\_metrics\_message\_length\_in\_chars | bigint |  Yes  | The number of chat characters sent by Agent. | 
| chat\_agent\_metrics\_total\_response\_time\_ms | bigint |  Yes  | The total chat response time by Agent. | 
| chat\_agent\_metrics\_max\_response\_time\_ms | bigint |  Yes  | The maximum chat response time by Agent. | 
| chat\_agent\_metrics\_last\_message\_timestamp | Timestamp |  Yes  | The Timestamp of last chat message by Agent. | 
| chat\_customer\_metrics\_participant\_id | string |  Yes  | The Customer's participant id. | 
| chat\_customer\_metrics\_participant\_type | string |  Yes  | The Customer's participant type. | 
| chat\_customer\_metrics\_conversation\_abandon | Boolean |  Yes  | A flag indicating whether the chat conversation was abandoned by an Customer | 
| chat\_customer\_metrics\_messages\_sent | bigint |  Yes  | The Number of chat messages sent by Customer. | 
| chat\_customer\_metrics\_num\_responses | bigint |  Yes  | The number of responses sent by Customer. | 
| chat\_customer\_metrics\_message\_length\_in\_chars | bigint |  Yes  | The number of chat characters sent by Customer. | 
| chat\_customer\_metrics\_total\_response\_time\_ms | bigint |  Yes  | The total chat response time by Customer. | 
| chat\_customer\_metrics\_max\_response\_time\_ms | bigint |  Yes  | The maximum chat response time by Customer. | 
| chat\_customer\_metrics\_last\_message\_timestamp | Timestamp |  Yes  | The Timestamp of last chat message by Customer. | 
| q\_in\_connect\_session\_arn | string |  Yes  | The ARN of agent assist session. | 
| ai\_agents | array(struct) |  Yes  | The AI Agent information of the contact. Each object includes ai\_use\_case (string), ai\_agent\_version\_id (string), and ai\_agent\_escalated (boolean). | 
| customer\_phone\_number\_prefix | string |  Yes  | The prefix of the customer phone number. | 
| agent\_capabilities\_video | string |  Yes  | Indicates whether the agent's endpoint can send video. A value of SEND means video is supported. | 
| customer\_capabilities\_video | string |  Yes  | Indicates whether the customer's endpoint can send video. A value of SEND means video is supported. | 
| contact\_association\_id | string |  Yes  | A contact identifier that is common across all contacts linked by related\_contact\_id. This is used for email contacts in a thread. | 
| contact\_routing\_queue\_priority | bigint |  Yes  | The queue priority applied to the contact. Lower values are routed preferentially, and the default is 5. | 
| contact\_routing\_queue\_time\_adjustment\_ms | bigint |  Yes  | The adjustment applied to the contact's routing age, in milliseconds, which changes the contact's position in the queue. | 
| customer\_endpoint\_display\_name | string |  Yes  | The display name of the customer endpoint. | 
| system\_endpoint\_display\_name | string |  Yes  | The display name of the system endpoint. | 
| transferred\_endpoint\_display\_name | string |  Yes  | The display name of the endpoint the contact was transferred to. | 
| disconnect\_details\_telemetry\_inferred\_reason | string |  Yes  | The disconnect reason inferred by Connect Customer from softphone telemetry and media data, rather than from an explicitly reported cause. | 
| quality\_metrics\_agent\_reported\_issue | string |  Yes  | The call-quality issue self-reported by the agent, such as AUDIO\_DROPPED or NO\_AUDIO. | 
| task\_template\_arn | string |  Yes  | The Amazon Resource Name (ARN) of the task template used to create the contact. | 
| task\_template\_name | string |  Yes  | The name of the task template used to create the contact. | 

## Contact statistic record
<a name="data-lake-contact-statistic-record"></a>

**Table name:** `contact_statistic_record`

**Description:** Contains pre-computed contact statistics and boolean flags for KPI calculation, including timing metrics and classification flags for contact handling, transfers, and abandonment.

**Primary key:** `instance_id, contact_id`

**Join keys:**
+ `instance_id` — Joins to all tables
+ `contact_id` — Joins to Contact Record, Contact Lens, Contact Evaluation Record, Contact Flow Events
+ `queue_id` — Joins to Contact Record, Agent Queue Statistic Record
+ `agent_id` — Joins to Contact Record (as `agent_id`), Agent Statistic Record (as `user_id`), Agent Queue Statistic Record (as `user_id`), users (as `user_id`)


|  **Column**  |  **Type**  |  **Nullable**  |  **Description**  | 
| --- | --- | --- | --- | 
|  instance\_id  |  string  |  No  |  The ID of the Connect Customer instance.  | 
|  aws\_account\_id  |  string  |  Yes  |  The ID of the AWS account that owns the contact.  | 
|  contact\_id  |  string  |  No  |  The ID of the contact.  | 
|  channel  |  string  |  Yes  |  The method used to contact your contact center: VOICE, CHAT, TASK, EMAIL.  | 
|  queue\_id  |  string  |  Yes  |  ID of the queue.  | 
|  agent\_id  |  string  |  Yes  |  ID of the agent.  | 
|  initiation\_method  |  string  |  Yes  |  Values for INITIATION\_METHOD: INBOUND \| OUTBOUND \| TRANSFER \| QUEUE\_TRANSFER \| CALLBACK \| API  | 
|  initiation\_timestamp  |  Timestamp  |  Yes  |  The date and time when the contact was initiated.  | 
|  disconnect\_timestamp  |  Timestamp  |  Yes  |  The contact disconnect Timestamp.  | 
|  enqueue\_timestamp  |  Timestamp  |  Yes  |  The Timestamp of contacts transferred into the queue from another queue during a Customer queue flow.  | 
|  contact\_flow\_time\_ms  |  bigint  |  Yes  |  The time a contact spent in a contact flow.  | 
|  abandon\_time\_ms  |  bigint  |  Yes  |  The time that contacts waited in the queue before being abandoned.  | 
|  queue\_time\_ms  |  bigint  |  Yes  |  The time that a contact spent waiting in the queue.  | 
|  queue\_answer\_time\_ms  |  bigint  |  Yes  |  The time that contacts waited in the queue before being answered by an agent.  | 
|  handle\_time\_ms  |  bigint  |  Yes  |  The time that an agent spent on contacts. Agent interaction \+ Customer Hold \+ ACW  | 
|  customer\_hold\_time\_ms  |  bigint  |  Yes  |  The time that customers spent on hold after being connected to an agent.  | 
|  agent\_interaction\_time\_ms  |  bigint  |  Yes  |  The time that customer spent to interact with agent.  | 
|  agent\_interaction\_outbound\_time\_ms  |  bigint  |  Yes  |  The time that agents spent interacting with a customer during an outbound contact.  | 
|  agent\_interaction\_and\_hold\_time\_ms  |  bigint  |  Yes  |  The time that customer spent to interact with agent and put on hold.  | 
|  after\_contact\_work\_time\_ms  |  bigint  |  Yes  |  The time that an agent spent doing ACW for a contact.  | 
|  after\_contact\_work\_outbound\_time\_ms  |  bigint  |  Yes  |  The time that agents spent doing After Contact Work (ACW) for an outbound contact.  | 
|  is\_connected  |  bigint  |  Yes  | A flag indicating whether `connected_to_system_timestamp` is not null.<br />`is_connected` is populated when `connected_to_system_timestamp` is not null and is set to the date and time the customer endpoint connected to Connect Customer, in UTC time. For INBOUND, this matches InitiationTimestamp. For OUTBOUND, CALLBACK, and API, this is when the customer endpoint answers.<br />Note that `is_handled` indicates whether the call was connected to an agent. | 
|  is\_abandoned  |  bigint  |  Yes  |  A flag indicating whether a contact is abandoned. (Determined by not having been handled by an agent, not being transferred by a flow and not having a next contact.)  | 
|  is\_agent\_hung\_up\_first  |  bigint  |  Yes  |  A flag indicating whether a contact is disconnected where the agent disconnected before the customer.  | 
|  is\_handled  |  bigint  |  Yes  |  A flag indicating whether the call was connected to an agent.  | 
|  is\_handled\_incoming  |  bigint  |  Yes  |  A flag indicating whether a contact is an incoming contact that was handled by an agent, including inbound contacts and transferred contacts.  | 
|  is\_handled\_outbound  |  bigint  |  Yes  |  A flag indicating whether a contact is an outbound contact that was handled by an agent.  | 
|  is\_callback\_handled  |  bigint  |  Yes  |  A flag indicating whether a contact is a callback and handled by an agent.  | 
|  is\_api\_handled  |  bigint  |  Yes  |  A flag indicating whether a contact is initiated using a Connect Customer API operation and handled by an agent.  | 
|  is\_put\_on\_hold  |  bigint  |  Yes  |  A flag indicating whether a contact is put on hold.  | 
|  is\_hold\_disconnect  |  bigint  |  Yes  |  A flag indicating whether a contact is disconnected while the customer was on hold.  | 
|  is\_hold\_agent\_disconnect  |  bigint  |  Yes  |  A flag indicating whether a contact is disconnected by the agent while the customer was on hold.  | 
|  is\_hold\_customer\_disconnect  |  bigint  |  Yes  |  A flag indicating whether a contact is disconnected by the customer while the customer was on hold.  | 
|  is\_incoming  |  bigint  |  Yes  |  A flag indicating whether a contact is an incoming contacts, including inbound contacts and transferred contacts.  | 
|  is\_callback\_contact  |  bigint  |  Yes  |  A flag indicating whether a contact is callback.  | 
|  is\_api\_contact  |  bigint  |  Yes  |  A flag indicating whether a contact is initiated using a Connect Customer API operation.  | 
|  is\_queued  |  bigint  |  Yes  |  A flag indicating whether a contact is put in queue.  | 
|  is\_queued\_and\_handled  |  bigint  |  Yes  |  A flag indicating whether a contact is put in queue and handled by agent.  | 
|  is\_transferred\_in  |  bigint  |  Yes  |  A flag indicating whether a contact is transferred in.  | 
|  is\_transferred\_in\_from\_handled  |  bigint  |  Yes  |  A flag indicating whether a contact is transferred in from a contact handled by agent.  | 
|  is\_transferred\_in\_from\_queued  |  bigint  |  Yes  |  A flag indicating whether a contact is transferred to the queue from another in a Transfer to queue contact flow.  | 
|  is\_transferred\_out  |  bigint  |  Yes  |  A flag indicating whether a contact is transferred out.  | 
|  is\_transferred\_out\_from\_handled  |  bigint  |  Yes  |  A flag indicating whether a contact is transferred in from a contact handled by agent.  | 
|  is\_transferred\_out\_from\_queued  |  bigint  |  Yes  |  A flag indicating whether a contact is transferred from the queue to another queue in a Transfer to queue contact flow.  | 
|  is\_transferred\_out\_internal  |  bigint  |  Yes  |  A flag indicating whether a contact is transferred to an internal source.  | 
|  is\_transferred\_out\_external  |  bigint  |  Yes  |  A flag indicating whether a contact is transferred from the queue to an external source.  | 
|  is\_transferred\_out\_external\_from\_contact\_flow  |  bigint  |  Yes  |  A flag indicating whether a contact is transferred to an external destination by contact flow.  | 
|  data\_lake\_last\_processed\_timestamp  |  Timestamp  |  Yes  |  Timestamp, which shows the last time the data lake processed the record. This can include transformation and backfill. This field cannot reliably be used to determine data freshness.  | 