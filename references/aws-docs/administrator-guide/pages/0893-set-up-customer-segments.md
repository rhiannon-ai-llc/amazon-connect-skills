

# Set up customer segments in Connect Customer Customer Profiles
<a name="segmentation-admin-website"></a>

 A *customer segment* is a group of customer profiles that share certain attributes. For example, a customer segment might contain all of your customers who live in a particular city, or all customers who are frequent callers and whose average spend is more than 500 dollars. With Connect Customer Outbound campaigns, you can send campaigns to a customer segment. 

 Customer segments are dynamically evaluated based on attributes that you define, and can change over time when the value of the attributes change. For example, if you add new profiles to Customer Profiles domain, or if you modify or delete existing profiles, the number of profiles in that customer segment might increase or decrease. For more information about creating a customer segment, see [Build customer segments in Connect Customer](customer-segments-building-segments.md). 

As a prerequisite to building segments in Connect Customer, your administrator must setup your domain in the AWS Management Console and configure integrations to bring profile, order, asset, or case data into Customer Profiles. For more information, see [Enable Customer Profiles for your Connect Customer instance](enable-customer-profiles.md). Enabling data integrations will let continue to generate your dynamic segments based on new data coming to your domain

Customer segments only contain customer profiles in your Connect Customer Customer Profiles domain. Customer Profiles can be ingested from S3 or external applications, or created through Agent App, Contact Flows, or API. For more information about customer profiles, see [What is a customer profile in Connect Customer?](customer-profiles-what-data.md).

**Topics**
+ [Build customer segments](customer-segments-building-segments.md)
+ [Manage segments](customer-segments-managing-segments.md)
+ [Create segments from imported files](customer-segments-imported-files.md)
+ [Export segments to a CSV file](customer-segments-exporting-segments.md)
+ [Use the segment AI assistant](customer-segments-ai-assistant.md)
+ [Troubleshooting](customer-segments-troubleshooting.md)