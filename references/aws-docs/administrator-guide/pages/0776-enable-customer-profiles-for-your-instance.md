

# Enable Customer Profiles for your Connect Customer instance
<a name="enable-customer-profiles"></a>

Connect Customer provides pre-built integrations so you can quickly combine customer information from multiple external applications, with contact history from Connect Customer. This allows you to create a customer profile that has all the information agents need during customer interactions in a single place.

## Before you begin
<a name="enable-customer-profiles-requirements"></a>

Following is an overview of key concepts and the information that you'll be prompted for during the setup process. 

### About the customer profiles domain
<a name="customer-profiles-domain"></a>

When you enable Connect Customer Customer Profiles, you create a customer profiles domain: a container for all data, such as customer profiles, object types, profile keys, and encryption keys. Following are guidelines for creating Customer Profile domains: 
+ Each Connect Customer instance can only be associated with one domain. 
+ You can create multiple domains, but they don't share external application integrations or customer data between each other. 
+ All the external application integrations you create are at a domain level. All of the Connect Customer instances associated with a domain inherit the domain's integrations. 
+ You can change the association of your Connect Customer instance from your current domain to a new domain at any time, by choosing a different domain. This isn't recommended, however, because the customer profiles from the earlier domain won't be moved to the new domain.

### How do you want to name your customer profiles domain?
<a name="enable-customer-profiles-domains"></a>

When you enable customer profiles, you are prompted to provide a friendly domain name that's meaningful to you such as your organization name, for example, *CustomerProfiles-ExampleCorp*. You can change the friendly name using the API at any time.

### Data store
<a name="enable-customer-profiles-data-store"></a>

Data store is a long-term, service-managed data store of Customer Profiles data. It retains Customer Profiles data updated over the past 10 years. You must enable it to use segmentation powered by Spark SQL and predictive insights. Data store does not compute calculated attributes or populate Agent Workspace.

After you enable Data store, it automatically stores the data you ingest into Customer Profiles. You cannot disable Data store after you enable it. To delete data from Data store, use the DeleteProfile API, or delete the object types or the Customer Profiles domain.

### Do you want to use a dead-letter queue?
<a name="enable-customer-profiles-deadletterqueue"></a>

A dead-letter queue is used for reporting errors associated with processing data from external applications. 

Amazon AppFlow handles connecting to the external application and moving data from it to Connect Customer Customer Profiles. Connect Customer then processes the file.
+ If an error occurs during the connection or while transporting the data to Connect Customer, Amazon AppFlow surfaces the error but it doesn't write the error to the dead-letter queue.

  For example, a processing error could be that the external data didn’t match the specified schema or that the format of the external data format isn't correct (currently only JSON is supported).
+ If Connect Customer encounters an error while processing the file, it writes the error to your dead-letter queue. You can look at the queue later and try to reprocess the error.
+ You might find SQS messages in the dead-letter queue defined with your domain that includes the error message, along with the object.


|  **Error Message**  |  **Recommendation**  | 
| --- | --- | 
| The UNIQUE key or PROFILE key does not exist in the profile object | Modify the data mapping or object, make sure keys marked as UNIQUE and PROFILE in data mapping exist in object. See [**data mapping page**](customer-profiles-object-type-mapping.md) on how to set it up.  | 
| Too many objects ingested on profile per second | Too many objects assigned to same profile within short time. You can re-ingest the object or add wait time between calling the PutProfileObject API. | 
| Customer Profiles cannot ingest the object due to the EncryptionKey does not exist in the Region, the EncryptionKey does not have a grant for Customer Profiles to use, or the EncryptionKey does not have the GenerateDataKey permission | Check your KMS permission, make sure Customer Profiles has the required access. Follow [**Enable Customer Profiles, and specify a dead-letter queue and KMS key**](#enable-customer-profiles-step1) section.  | 
| KMS key is invalid | Check your KMS permission, make sure Customer Profiles has the required access. Follow [**Enable Customer Profiles, and specify a dead-letter queue and KMS key**](#enable-customer-profiles-step1) section.  | 
| Customer Profiles cannot ingest the object due to invalid KMS key | Check your KMS permission, make sure Customer Profiles has the required access. Follow [**Enable Customer Profiles, and specify a dead-letter queue and KMS key**](#enable-customer-profiles-step1) section.  | 
| Your data contains profile object larger than \# bytes | Remove any unnecessary fields and reduce data size until it falls below the specified limit mentioned in the error message.  | 
| All keys of this object are binding to more than one profiles | Modify the data mapping or object, make sure at least 1 PROFILE key in the object binds to less than or equal to 1 existing profile. | 

When you enable Customer Profiles, you have the option of specifying an Amazon SQS queue as your dead-letter queue. If you select this option, add the following resource policy to Amazon SQS so Customer Profiles has permissions to send messages to that queue:

```
{
      "Sid": "Customer Profiles SQS policy",
      "Effect": "Allow",
      "Principal": {
        "Service": "profile.amazonaws.com"
      },
      "Action": "SQS:SendMessage",
      "Resource": "arn:aws:sqs:{{region}}:{{accountID}}:{{YourQueueName}}"
}
```

To prevent a confused deputy security issue, see [Connect Customer Customer Profiles cross-service confused deputy prevention](cross-service-confused-deputy-prevention.md#customer-profiles-cross-service) for an example policy to apply.

Step-by-step instructions for creating a dead-letter queue are provided later in this topic, in [Enable Customer Profiles, and specify a dead-letter queue and KMS key](#enable-customer-profiles-step1).

### Create a KMS key to be used by Customer Profiles to encrypt data (required)
<a name="enable-customer-profiles-awsmanagedkey"></a>

**Note**  
To maintain access to Customer Profiles APIs, entities using the Customer Profiles `profile` APIs must have explicit `kms:Decrypt` and `kms:GenerateDataKey` permissions in their IAM policies. This enables them to use `kms:Decrypt` and `kms:GenerateDataKey` for the KMS key associated with resources retrieved from the API related to Customer Profiles.

When you enable Customer Profiles, you are prompted to create or provide a AWS Key Management Service [KMS key](https://docs.aws.amazon.com/kms/latest/developerguide/concepts.html#kms_keys). Step-by-step instructions for creating a KMS key are provided later in this topic, in [Enable Customer Profiles, and specify a dead-letter queue and KMS key](#enable-customer-profiles-step1).

All data at rest for Customer Profiles is encrypted under the KMS key you choose. Your customer managed key is created, owned, and managed by you. You have full control over the KMS key (AWS KMS charges apply).

If you choose to set up a KMS key where someone else is the administrator, it must have a policy that allows `kms:GenerateDataKey`, `kms:CreateGrant`, and `kms:Decrypt` permissions to the Customer Profiles service principal. For information about how to change a key policy, see [Changing a key policy](https://docs.aws.amazon.com/kms/latest/developerguide/key-policy-modifying.html) in the AWS Key Management Service Developer Guide. In addition, to prevent cross-service impersonation, see [Cross-service confused deputy prevention in AWS](cross-service-confused-deputy-prevention.md) for sample policies that you should apply.

## Enable Customer Profiles, and specify a dead-letter queue and KMS key
<a name="enable-customer-profiles-step1"></a>

**Data store**

Choose whether to enable Data store. It is required to use segmentation powered by Spark SQL and predictive insights. If you choose not to enable Data store when creating a domain, you can enable it after the domain is created and being used. You cannot turn off Data store after it has been enabled. 

You can enable Data store by choosing on the enable button in the blue banner on the Customer Profiles page (left hand panel > **Customer Profiles**). You will see this blue banner after you have created your domain. 

Data store requires a Customer managed key (CMK) and will prompt you to create a Customer managed key (CMK) if you have not already enabled one for your domain. 

**Important**  
When using Data Vault, Customer Profiles stores your data by object type and encrypts it using your AWS KMS key. Customer Profiles normalizes your object type names by:  
Converting the name to lowercase
Converting hyphens - to underscores \_
Appending "standard" to any Customer Profiles standard object type
Appending “domain” to any Customer Profiles domain object type
Appending “domain\_standard” to any Customer Profiles standard domain object type
You can't enable Data Store if Customer Profiles detects naming conflicts. After you enable Data Store, you can't create object types that conflict with existing object type names under these normalization rules.

1. Open the Connect Customer console at [https://console.aws.amazon.com/connect/](https://console.aws.amazon.com/connect/).

1. On the instances page, choose the instance alias. The instance alias is also your **instance name**, which appears in your Connect Customer URL. The following image shows the **Connect Customer virtual contact center instances** page, with a box around the instance alias.  
![The Connect Customer virtual contact center instances page, the instance alias.](http://docs.aws.amazon.com/connect/latest/adminguide/images/instance.png)

1. In the navigation pane, choose **Customer profiles**.

   The **Customer profiles domain** page lists the applications that are available for integration. In the following image, the page shows no customer profile domains have been enabled.  
![The customer profile page, the Enable customer profiles button.](http://docs.aws.amazon.com/connect/latest/adminguide/images/customer-profiles-domains-page.png)

1. Choose **Enable customer profiles** to get started.

1. At the **Customer profiles enable** page, choose **Create new domain**. Under **Specify a domain**, enter a friendly name that's meaningful to you, such as your organization name, for example, *CustomerProfiles-ExampleCorp*.   
![The customer profiles enable page.](http://docs.aws.amazon.com/connect/latest/adminguide/images/customer-profiles-enable-domain.png)

1. Under **Specify dead-letter queue**, choose whether to send failed events to a dead-letter queue. This is helpful if you want to get visibility into data that failed to be ingested. It also gives you the option to retry these failed data ingestions in the future. 

   Following are the steps to create a dead-letter queue:
   + On the **Customer profiles enable** page, choose **Create new or select existing SQS queue** and then choose **Create a new Dead Letter Queue**.  
![The option for Create new or select existing SQS queue.](http://docs.aws.amazon.com/connect/latest/adminguide/images/customer-profiles-create-dlq-choose.png)
   + A new tab in your browser opens for the Amazon SQS console. Choose **Create queue**.
   + On the **Create queue** page, choose **Standard**, then assign a name to your queue.  
![The Create queue page.](http://docs.aws.amazon.com/connect/latest/adminguide/images/customer-profiles-create-dlq-name.png)
   + In the **Access policy** section, choose **Advanced**.

     The Version name, policy ID, and Statement appear. If needed, update this section to give access to only the appropriate roles.
   + At the end of the Statement section (line 15 in the following image) add a comma after }, and press `Enter`.   
![The Access policy section.](http://docs.aws.amazon.com/connect/latest/adminguide/images/customer-profiles-create-dlq-statement.png)
   +  Then copy and paste the following code:

     ```
     {
           "Sid": "Customer Profiles SQS policy",
           "Effect": "Allow",
           "Principal": {
             "Service": "profile.amazonaws.com"
           },
           "Action": "SQS:SendMessage",
           "Resource": "arn:aws:sqs:{{region}}:{{accountID}}:{{YourQueueName}}"
     }
     ```
   + To replace {{region}}, {{accountID}}, and {{YourQueueName}} with your information, copy and paste the `Resource` information from line 14.  
![The Access policy section, the Resource information.](http://docs.aws.amazon.com/connect/latest/adminguide/images/customer-profiles-create-dlq-copyandpaste.png)
   + Choose **Create queue**.
   + Return to the tab in your browser for the Connect Customer console, **Customer profiles enable** page. Choose or tap in the **Choose existing SQS queue** box to select the queue you just created from the dropdown list.   
![The SQS queue from the dropdown list.](http://docs.aws.amazon.com/connect/latest/adminguide/images/customer-profiles-create-dlq-final.png)

1. Under **Specify KMS key**, create or enter your own AWS KMS key for encryption. Following are the steps to create your AWS KMS key:
   + On the **Customer profiles enable** page, choose **Create an AWS KMS key**.  
![The Customer profiles enable page, the Create an AWS KMS key button.](http://docs.aws.amazon.com/connect/latest/adminguide/images/customer-profiles-create-kms-key.png)
   + A new tab in your browser opens for the Key Management Service (KMS) console. On the **Configure key** page, choose **Symmetric**, and then choose **Next**.  
![The configure key page, the Symmetric option.](http://docs.aws.amazon.com/connect/latest/adminguide/images/customer-profiles-create-kms-key-configure-key.png)
   + On the **Add labels** page, add a name and description for the key, and then choose **Next**.  
![The Add labels page.](http://docs.aws.amazon.com/connect/latest/adminguide/images/customer-profiles-create-kms-key-add-labels.png)
   + On the **Define key administrative permissions** page, choose **Next**.
   + On the **Define key usage permissions** page, choose **Next**.
   + On the **Review and edit key policy** page, choose **Finish**.

     In the following example, the key ID starts with **bcb6fdd**:  
![The customer managed keys page.](http://docs.aws.amazon.com/connect/latest/adminguide/images/customer-profiles-create-kms-key-note-key.png)
   + Return to the tab in your browser for the Connect Customer console, **Customer profiles enable** page. Choose or tap in the **Specify KMS key box** for the key you created to appear in a dropdown list. Choose the key you created.  
![The Specify KMS key section.](http://docs.aws.amazon.com/connect/latest/adminguide/images/customer-profiles-create-kms-key-choose-key.png)

1. Under **Data store**, choose whether to enable Data store. It is required to use segmentation powered by Spark SQL and predictive insights. If you choose not to enable Data store when creating a domain, you can enable it after the domain is created and being used. You cannot turn off Data store after it has been enabled.

   If you have an existing domain without Data store, you can enable it by choosing on the enable button in the blue banner on the Customer Profiles page (left hand panel > Customer Profiles)

   Data store requires a Customer Managed Key (CMK) and will prompt you to create a Customer Managed Key (CMK) if you have not already enabled one for your domain.

1. Choose **Submit**. The completed page looks similar to the following image. It shows the name of the customer profiles domain, the dead-letter queue, and the KMS key.  
![The completed customer profiles domain page.](http://docs.aws.amazon.com/connect/latest/adminguide/images/customer-profiles-enable-final.png)

You're done\! Connect Customer Customer Profiles is enabled. Now with every new contact that comes in, Connect Customer creates a customer profile record. It then tracks the contact history for that phone number (voice) or email address (chat).

Your agents can [create new customer profiles](ag-cp-create.md) and view contact records for your customers. 

## Next steps
<a name="cp-setup-nextsteps"></a>

1.  [Make Customer Profiles available through the agent application](customer-profile-access.md). 

1.  [Assign agents permissions to access Customer Profiles in the agent application](assign-security-profile-customer-profile.md). 

1. [Integrate with external applications that profile customer profile data (optional)](integrate-external-apps-customer-profiles.md). 

1. [Enable Identity Resolution to identify two or more similar profiles, and consolidate them](use-identity-resolution.md). 