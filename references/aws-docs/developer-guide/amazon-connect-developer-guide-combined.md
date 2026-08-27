# Amazon Connect Developer Guide — complete left-navigation corpus

- Start page: https://docs.aws.amazon.com/connect/latest/devguide/what-is-connect-dev.html
- Left-navigation source: https://docs.aws.amazon.com/connect/latest/devguide/toc-contents.json
- Crawled at: 2026-08-27T03:45:35+00:00
- Included authoritative Markdown pages: 137
- Extraction method: first-party HTML `text/markdown` alternate links; no HTML conversion

Each source response is copied byte-for-byte immediately after its generated BEGIN header. AWS's responses omit terminal newlines, so one generated separator newline precedes each END boundary. Exact unwrapped response bytes live in `pages/`.


<!-- BEGIN AWS SOURCE PAGE 0001 -->
<!-- Navigation title: What is the Amazon Connect Customer Developer Guide? -->
<!-- Navigation path: 1 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/what-is-connect-dev.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/what-is-connect-dev.md -->
<!-- Raw bytes: 2567 -->
<!-- Raw SHA-256: d965b98852650c65c305d706f073b6f9d48c27c981dbf7eed6960afed21ec897 -->



# What is the Amazon Connect Customer Developer Guide?
<a name="what-is-connect-dev"></a>

**Note**  
Amazon Connect now refers to a portfolio of agentic solutions for business functions. The legacy product is now called Amazon Connect Customer, or simply Customer. The legacy name is used interchangeably in this documentation.

The Amazon Connect Developer Guide is for software developers who build applications that integrate with Amazon Connect using its APIs, flow language, and event-driven architecture.

## Who this guide is for
<a name="who-is-this-guide-for"></a>

This guide is for developers who:
+ Build custom contact center solutions using the Amazon Connect APIs
+ Create and manage contact flows programmatically using the Connect flow language
+ Automate rules and business logic using the rules function language
+ Test contact flows using the testing language
+ Integrate Amazon Connect with other AWS services and third-party applications

If you are an administrator setting up and managing Amazon Connect through the console, see the [Amazon Connect Administrator Guide](https://docs.aws.amazon.com/connect/latest/adminguide/).

## What's in this guide
<a name="whats-in-this-guide"></a>

Programming with the Amazon Connect Customer APIs  
Best practices for calling the APIs, including throttling guidance, SDK support, and eventual consistency behavior.

Actions by resource  
A navigation reference that organizes API operations by the resource they act on.

Connect flow language  
The JSON-based language for defining contact flows programmatically, including action types, parameters, transitions, and conditions.

Rules function language  
The syntax for defining rule conditions and event triggers that automate actions in your contact center.

Testing language  
The schema for writing automated tests against your contact flows, including assertions, overrides, and simulated events.

## How to use this guide
<a name="how-to-use-this-guide"></a>

To understand best practices for integrating with the APIs, start with [Programming with the Connect Customer APIs](connect-service-api.md). To build or modify flows programmatically, refer to [Connect Customer Flow language](flow-language.md) for the JSON schema and action reference. To validate your flows before deploying them to production, use [Connect Customer testing language](testing-language.md).

For the complete API reference with request/response syntax and data types, see the [Amazon Connect API Reference](https://docs.aws.amazon.com/connect/latest/APIReference/).

<!-- END AWS SOURCE PAGE 0001 -->

<!-- BEGIN AWS SOURCE PAGE 0002 -->
<!-- Navigation title: Programming with the Connect Customer APIs -->
<!-- Navigation path: 2 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/connect-service-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/connect-service-api.md -->
<!-- Raw bytes: 484 -->
<!-- Raw SHA-256: 7e17090fcb8babca2807c3674bc4f01356a41bde4a3b24cbd34d59517eac5a27 -->



# Programming with the Connect Customer APIs
<a name="connect-service-api"></a>

The following sections provide additional information about using the Connect Customer service APIs.

**Topics**
+ [Best practices](best-practices-connect-apis.md)
+ [Working with Attachments](working-with-acps-api.md)
+ [Best practices for using PutDialRequestBatch](api-outbound-campaign-calls.md)
+ [Eventual consistency](eventual-consistency.md)
+ [Resource integrations](resource-integrations.md)

<!-- END AWS SOURCE PAGE 0002 -->

<!-- BEGIN AWS SOURCE PAGE 0003 -->
<!-- Navigation title: Best practices -->
<!-- Navigation path: 2.1 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/best-practices-connect-apis.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/best-practices-connect-apis.md -->
<!-- Raw bytes: 11990 -->
<!-- Raw SHA-256: 9060fe6811d9ed9ef223b3ad9e7c51afa21e80a4e0d3ce3116a076045d93b2ef -->



# Best practices for using Connect Customer APIs
<a name="best-practices-connect-apis"></a>

This topic provides guidance for using Connect Customer Describe and List APIs so you don't get unexpected 4xx errors for the response. It also explains how to configure your client Read APIs.

**Topics**
+ [Types of errors](#failure-types)
+ [Throttling in Connect Customer APIs](#throttling)
+ [How to configure your client Read API(s)](#configure-client-read-apis)
+ [How to make 2 TPS work for List APIs](#configure-client-list-apis)
+ [How to make 2 TPS work for Create/Update APIs](#configure-client-create-apis)
+ [Hitting a resource quota? Delete resources](#delete-unused-resources)
+ [How to request an increase to an API throttling quota](#request-quota-increase)
+ [Supported SDKs](#supported-sdks)

## Types of errors
<a name="failure-types"></a>

The Connect Customer APIs provide an HTTP interface. HTTP defines ranges of HTTP Status Codes for different types of error responses. 
+ Client errors are indicated by HTTP Status Code class of 4xx
+ Service errors are indicated by HTTP Status Code class of 5xx

In this reference guide, the documentation for each API has an **Errors** section that includes a brief discussion about HTTP status codes. We recommend looking there as part of your investigation when you get an error.

For information about the common errors returned by Connect Customer public APIs, see [Common Errors](https://docs.aws.amazon.com/connect/latest/APIReference/CommonErrors.html).

## Throttling in Connect Customer APIs
<a name="throttling"></a>

Throttling errors in Connect Customer public API(s) are defined by HTTP status code 429. This HTTP status code can be retried by the client based on their requirement. 

**Important**  
The throttling limits are defined for each API separately at the AWS account level, not for the individual Connect Customer instance.

To use any API for Connect Customer resources (such as users, queues, and routing profiles), you need the [ID/ARN for the Connect Customer instance](https://docs.aws.amazon.com/connect/latest/adminguide/find-instance-arn.html). 

 By default, Connect Customer limits the steady-state requests per second (RPS) across all APIs within an AWS account, per Region. It also limits the burst (that is, the maximum bucket size) across all APIs within an AWS account, per Region. 

In Connect Customer the burst limit represents the target maximum number of concurrent request submissions that APIs will fulfill before returning *429 Too Many Requests* error responses. 

For more information about throttling quotas, see [Connect Customer throttling quotas](https://docs.aws.amazon.com/connect/latest/adminguide/amazon-connect-service-limits.html#api-throttling-quotas). 

## How to configure your client Read API(s)
<a name="configure-client-read-apis"></a>

Your client configuration will vary based on number of resources that your API tries to describe/list per second.

In the following Java example, the number of retries is set to 3. This means after your Connect Customer client implementation experiences throttling, it retries for maximum of 3 times. Instead of retrying immediately and aggressively, the following snippet waits a specified amount of time (between 0 to max of 5 seconds as defined by maxBackoffTime parameter) between tries and uses [EqualJitterBackoffStrategy](https://sdk.amazonaws.com/java/api/latest/software/amazon/awssdk/core/retry/backoff/EqualJitterBackoffStrategy.html). 

```
final class ClientBuilder {

    private static final int NUMBER_OF_RETRIES = 3;

    private static final RetryPolicy RETRY_POLICY =
            RetryPolicy.builder()
                    .numRetries(NUMBER_OF_RETRIES)
                    .retryCondition(RetryCondition.defaultRetryCondition())
                    .backoffStrategy(EqualJitterBackoffStrategy.builder()
                            .baseDelay(Duration.ofSeconds(1))
                            .maxBackoffTime(Duration.ofSeconds(5))
                            .build())
                    .build();

    public static ConnectClient getClient() {
        return ConnectClient.builder()
                .httpClient(LambdaWrapper.HTTP_CLIENT)
                .overrideConfiguration(ClientOverrideConfiguration.builder().retryPolicy(RETRY_POLICY).build())
                .build();
    }
}
```

When failures are caused by overload or contention, backing off often doesn't help as much as it seems like it should. This is because there's a correlation between failures and backing off/contention:
+ If all the failed calls back off to the same time, they cause contention or overload again when they are retried.

To address this, we recommend adding jitter. Jitter adds some amount of randomness to the backoff which spreads the retries around in time. For more information about how much jitter to add and the best ways to add it, see this AWS blog post: [Exponential Backoff and Jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/). 

For information about types of backoff strategies, see [Interface BackoffStrategy](https://sdk.amazonaws.com/java/api/latest/software/amazon/awssdk/core/retry/backoff/BackoffStrategy.html). 

## How to make 2 TPS work for List APIs when you have a large number of resources
<a name="configure-client-list-apis"></a>

There are two options: use List APIs with `maxResults` = 1,000, or use Search APIs as an alternative to List/Describe round trips. Both options are discussed here.

The List API of a particular Connect Customer resource supports a `maxResults` parameter as part of request body. List API(s) support a maximum of 1,000 results in single API call unless specified otherwise in the documentation.

The following example shows the `maxResults` of the [ListUsers](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListUsers.html) API.

```
String nextToken = null;
do {
    ListUsersRequest listUsersRequest = ListUsersRequest.builder()
            .instanceId({{your Connect Customer instanceId}})
            .maxResults(1000)
            .nextToken(nextToken)
            .build();
    ListUsersResponse response = client.listUsers(listUsersRequest);
    nextToken = response.nextToken();
    System.out.println(response.sdkHttpResponse().statusCode());
} while (nextToken != null);
```

If `nextToken` is returned, then more results are available. The value of `nextToken` is a unique pagination token for each page. Make the call again using the returned token to retrieve the next page. Keep all other arguments unchanged. Each pagination token expires after 24 hours. Using an expired pagination token will return an HTTP 400 `InvalidToken` error.

### When to use Search APIs instead of List APIs
<a name="search-apis"></a>

We recommend you assess the speed of pulling details for 100 records at a time (the Search API limit) instead of pulling 1,000 IDs and doing Describe round trips. It's better to try using Search APIs instead of combination of List and Describe API for a specific resource.

Let's say you have a situation where you're listing specific resources in your Connect Customer instance and then call a Describe API on an individual resource. Instead, we recommend leveraging the Search API for that corresponding resource. Search APIs support several filters that can help to reduce response set as per requirement. 

## How to make 2 TPS work for Create/Update APIs when you have a large number of resources
<a name="configure-client-create-apis"></a>

There is a performance impact behind creating/updating resources at a default 2 TPS. For example, 100 resources can be created/updated with 2 TPS within 50 seconds. A 1,000 resources with this TPS would need nearly 8 minutes. Based on your use case, if the operation is impacting performance, contact Support and provide a business justification for your request to increase your throttling quota. See [How to request an increase to an API throttling quota](#request-quota-increase).

It is your responsibility to always implement the following best practices:
+ Check your logic and implement best practices to make your requests as efficient as possible. Check out [AWS Well-Architected Tool](https://docs.aws.amazon.com/wellarchitected/latest/userguide/intro.html) (AWS WA Tool) for processes that help measure your architecture using AWS best practices.
+ Test your requests and any custom processes *before adding them to production operations*.

## Hitting a resource quota? Delete unused / stale resources
<a name="delete-unused-resources"></a>

If you keep hitting the quota limit for a specific resource, we recommend deleting any unused or stale resources. You can find the Delete API for a resource on the resource-specific [Action pages](https://docs.aws.amazon.com/connect/latest/APIReference/actions-by-resource.html). These pages list all the APIs for a given resource.

## How to request an increase to an API throttling quota
<a name="request-quota-increase"></a>

**Important**  
We analyze all requests for quota increases and provide guidance for all queries.
We rarely approve requests if they apply to situations other than those listed below. 
For smaller increase requests, we can approve in hours. Larger increase requests take time to review, process, approve, and deploy. Depending on your specific implementation, your resource, and the size of quota that you want, a request can take up to 3 weeks. An extra-large worldwide increase can potentially take months. If you're increasing your quotas as part of a larger project, keep this information in mind and plan accordingly.

For instructions about how to use the [Service Quotas console](https://console.aws.amazon.com/servicequotas/home), see [Using the AWS Management Console to request an increase](https://docs.aws.amazon.com/servicequotas/latest/userguide/request-quota-increase.html#quota-console-increase).

In the Services Quotas console, open an Support case and provide the following information:

1. Have you implemented the best practices explained in the [ Retry behavior](https://docs.aws.amazon.com/sdkref/latest/guide/feature-retry-behavior.html) topic of the *AWS SDKs and Tools Reference Guide*?

1. What is the performance impact without the requested limit increase? Provide some calculations.

1. What is the expected number of resources customer is trying to create/update/describe every second with the APIs? 

1. What is the new quota for the API that you want?

Include in your case if the following situation(s) apply:
+ It is a migration request and you need high TPS for a specific time range to configure your instance(s).
+ There are performance or business impacting usecases, such as handling huge call volume for peak season.
+ You have thousands of resources with multiple concurrent agents working at the same time which might increase the overall traffic from your contact center.

## Supported SDKs for all Connect Customer APIs
<a name="supported-sdks"></a>
+ [AWS Command Line Interface](https://docs.aws.amazon.com/cli/latest/reference/connect/#cli-aws-connect) 
+ [AWS SDK for .NET](https://docs.aws.amazon.com/sdkfornet/v3/apidocs/items/Connect/NConnect.html) 
+ [AWS SDK for C\+\+](https://sdk.amazonaws.com/cpp/api/LATEST/aws-cpp-sdk-connect/html/namespace_aws_1_1_connect.html) 
+  [AWS SDK for Go](https://docs.aws.amazon.com/sdk-for-go/api/service/connect/) 
+  [AWS SDK for Java V2](https://sdk.amazonaws.com/java/api/latest/software/amazon/awssdk/services/connect/ConnectClient.html) 
+  [AWS SDK for JavaScript](https://docs.aws.amazon.com/AWSJavaScriptSDK/v3/latest/Package/-aws-sdk-client-connect/) 
+ [AWS SDK for PHP V3](https://docs.aws.amazon.com/aws-sdk-php/v3/api/api-connect-2017-08-08.html) 
+  [AWS SDK for Python](https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/connect.html) 
+  [AWS SDK for Ruby V3](https://docs.aws.amazon.com/sdk-for-ruby/v3/api/Aws/Connect/Client.html) 

<!-- END AWS SOURCE PAGE 0003 -->

<!-- BEGIN AWS SOURCE PAGE 0004 -->
<!-- Navigation title: Working with Attachments -->
<!-- Navigation path: 2.2 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/working-with-acps-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/working-with-acps-api.md -->
<!-- Raw bytes: 4181 -->
<!-- Raw SHA-256: 45719a5b0feb9a761e4ec60637170a2a2d74150e3a8782c8f1b1067483568982 -->



# Working with Attachments
<a name="working-with-acps-api"></a>

This topic explains how to work with attachments for Chat and Cases in Connect Customer. For Chat Attachments, refer to the first section on the Connect Customer Participant Service API. For Case Attachments, refer to the second section on the Connect Customer service’s Attached Files APIs.

## Uploading Attachments with the Participant Service
<a name="uploading-attachments"></a>

There are three basic steps for uploading a file using the Connect Customer Participant Service API. 

1. HTTP POST file metadata to `StartAttachmentUpload` API, which will provide a signed Amazon S3 URL and attachment ID for uploading the file directly to Amazon S3.

1. HTTP PUT file data to the signed Amazon S3 URL.

1. HTTP POST attachment ID to `CompleteAttachmentUpload` to finalize the upload to Amazon S3.

Below is a basic JavaScript implementation for reference purposes.

```
//Define the html element for file using input tag

<input type="file" id="fileUpload">
<input type="button" id="btnUploadFile" onclick="uploadFile()" value="Upload file">


async function uploadFile() {
    //Initiate the file upload by calling StartAttachmentUpload, providing the name, size, and content type of the file you want to upload.
    //The response will include a pre-signed URL and headers to use when building the file upload request, as well as an AttachmentId.
    const files = document.getElementById('fileUpload').files;
    const file = files[0];

    const startUploadRequest = {
        AttachmentName: file.name,
        AttachmentSizeInBytes: file.size,
        ContentType: file.type
    };
    const { AttachmentId, UploadMetadata } = await startAttachmentUpload(startUploadRequest);

    //Send the file data to the pre-signed S3 URL.
    //The file is stored in a temporary location in the S3 bucket.

    await uploadFileToS3(file, UploadMetadata.Url, UploadMetadata.HeadersToInclude);

    //Finalize the file upload by calling CompleteAttachmentUpload, providing the AttachmentId.
    //This moves the file to the final Attachments S3 path configured for the connect instance.
    const completeUploadRequest = {
        AttachmentIds: [ AttachmentId ]
    };
    await completeAttachmentUpload(completeUploadRequest);
}

async function startAttachmentUpload(requestData){
    const response = await fetch(StartAttachmentUploadEndpoint, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-Amz-Bearer': ConnectionToken,
        },
        body: JSON.stringify(requestData)
    });

    return await response.json();
}

async function uploadFileToS3(file, signedUrl, headersToInclude) {
    return fetch(signedUrl, {
      method: 'PUT',
      headers: headersToInclude,
      body: file
    });
}

async function completeAttachmentUpload(requestData){
    return fetch(CompleteAttachmentUploadEndpoint, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-Amz-Bearer': ConnectionToken,
        },
        body: JSON.stringify(requestData)
    });
}
```

For an example of a real world implementation, view the [Connect Customer ChatJS JavaScript client](https://github.com/amazon-connect/amazon-connect-chatjs/blob/master/src/client/client.js#L164-L219) on GitHub.

## Uploading Attached Files with the Connect Service
<a name="uploading-attachments-connect-service"></a>

The same basic steps follow from the Participant service instructions, for usage with the Connect Customer service’s attached file APIs.

1. Call the `StartAttachedFileUpload` API with the required attached file information, which will provide a signed Amazon S3 URL, headers, and file ID for uploading the file directly to Amazon S3.

   1. If you are attaching a file to a Case, the calling identity must also have the `cases:CreateRelatedItem` permission on the target Case resource.

1. Using your http client of choice, PUT file data to the signed Amazon S3 URL, ensuring that you add the headers as required from the response of Step 1.

1. Call the `CompleteAttachedFileUpload` to finalize the upload to Amazon S3.

<!-- END AWS SOURCE PAGE 0004 -->

<!-- BEGIN AWS SOURCE PAGE 0005 -->
<!-- Navigation title: Best practices for using PutDialRequestBatch -->
<!-- Navigation path: 2.3 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/api-outbound-campaign-calls.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/api-outbound-campaign-calls.md -->
<!-- Raw bytes: 5751 -->
<!-- Raw SHA-256: 6421beb0dcd302e02793a29f845f82b67b043e519c8dcc3b9ab1e60e3e259373 -->



# Best practices for using PutDialRequestBatch for outbound campaign calling
<a name="api-outbound-campaign-calls"></a>

This topic provides guidance and best practices for using the [PutDialRequestBatch](https://docs.aws.amazon.com/connect-outbound/latest/APIReference/API_PutDialRequestBatch.html) API for outbound campaign calling. PutDialRequestBatch takes in a list of [DialRequest](https://docs.aws.amazon.com/connect-outbound/latest/APIReference/API_DialRequest.html) to be dialed as part of an outbound campaign.
+ Before using [PutDialRequestBatch](https://docs.aws.amazon.com/connect-outbound/latest/APIReference/API_PutDialRequestBatch.html), always use the [StartCampaign](https://docs.aws.amazon.com/connect-outbound/latest/APIReference/API_StartCampaign.html) API to start the outbound campaign. 
+ In [DialRequest](https://docs.aws.amazon.com/connect-outbound/latest/APIReference/API_DialRequest.html), set `expirationTime`—the timestamp when a dial request expires—to a future time, preferably a few minutes in the future to allow the outbound campaigns dialer algorithm to attempt to dial.

  Note the following failure codes:
  + `InvalidInput`: There's a request input mismatch with the parameters defined in [DialRequest](https://docs.aws.amazon.com/connect-outbound/latest/APIReference/API_DialRequest.html). Fix the request input and try again.
  + `RequestThrottled`: There aren't enough agents or telecom capacity available. The service maintains an upper limit on the number of records it can accept. When this limit is reached, the service returns a `RequestThrottled` message. This is a signal for you to stop sending more records and instead wait before attempting to retry, allowing the service to process and clear some records so it has room to accept more.
  + `UnknownError`: There is an internal failure in outbound campaigns. Please try again.

## Recommendations for tracking contact dispositions
<a name="track-contact-dispositions"></a>

A contact disposition is a type of state for a contact. It is either assigned by an agent from a pre-defined list that you provide (for example, **Sold**, **Wrong person**, **Right person, didn't sell**) or assigned by Connect Customer for a contact (for example, `EXPIRED`, `CONTACT_FLOW_DISCONNECT`, or `TELECOM_PROBLEM`). For outbound campaigns, the contact disposition is assigned by Connect Customer. 

You can use Connect Customer contact records or contact events to track the contact dispositions for outbound campaigns. The key attribute to track contact disposition is DisconnectReason, which indicates how the voice contact was terminated. 

 Disconnect reasons can be grouped into the following 3 categories: 
+ **Success**: A contact is successfully dialed out. Values: `CUSTOMER_DISCONNECT | AGENT_DISCONNECT | THIRD_PARTY_DISCONNECT | BARGED | CONTACT_FLOW_DISCONNECT | OTHER`
+ **Expired**: This is expected behavior of the dialing algorithm. When the dialing algorithm determines insufficient dialing capacity (for example, because all agents are occupied or all telecom capacity is being used) during the duration set by the `expirationTime` parameter, Connect Customer does not attempt to call such endpoints. In other words, those endpoints are expired. If you need higher throughput, you can submit a request for higher dialing capacity. Values: `EXPIRED`
+ **Failed**: Outbound campaigns failed a dial attempt because there are specific systematic errors. Values: `OUTBOUND_DESTINATION_ENDPOINT_ERROR | OUTBOUND_RESOURCE_ERROR | OUTBOUND_ATTEMPT_FAILED | TELECOM_PROBLEM`

For a description of each of these values, see DisconnectReason in the [Contact records data model](https://docs.aws.amazon.com/connect/latest/adminguide/ctr-data-model.html) topic in the *Connect Customer Administrator Guide*.

If the disconnect reason is expired or failed type, take one of the following next steps:


| Disconnect reason value | Recommendation | 
| --- | --- | 
| `EXPIRED` | We recommend that you use [PutDialRequestBatch](https://docs.aws.amazon.com/connect-outbound/latest/APIReference/API_PutDialRequestBatch.html) to create a new contact for this destination with a different client token. | 
| `OUTBOUND_DESTINATION_ENDPOINT_ERROR` | Check whether the current configuration of your Connect Customer instance allows this destination to be dialed. For more information, see [Countries you can call by default](https://docs.aws.amazon.com/connect/latest/adminguide/country-code-allow-list.html). | 
| `OUTBOUND_RESOURCE_ERROR` |  +  Check whether your Connect Customer instance allows outbound calls. For more information, see [Enable outbound calls](https://docs.aws.amazon.com/connect/latest/adminguide/enable-outbound-calls.html). <br />+  Check that the following resources exist: queue, flow, Connect Customer source phone number, and campaign.  <br />+  After fixing the configuration of the instance, use [PutDialRequestBatch](https://docs.aws.amazon.com/connect-outbound/latest/APIReference/API_PutDialRequestBatch.html) to create a new contact for this destination with a different client token.    | 
| `OUTBOUND_ATTEMPT_FAILED` | There is an unidentified error. We recommend that you use [PutDialRequestBatch](https://docs.aws.amazon.com/connect-outbound/latest/APIReference/API_PutDialRequestBatch.html) to create a new contact for this destination with a different client token.  | 
| `TELECOM_PROBLEM` | Disconnected due to an issue with connecting the call from the carrier, network congestion, network error, etc. We recommend that you use [PutDialRequestBatch](https://docs.aws.amazon.com/connect-outbound/latest/APIReference/API_PutDialRequestBatch.html) to create a new contact for this destination with a different client token. | 

<!-- END AWS SOURCE PAGE 0005 -->

<!-- BEGIN AWS SOURCE PAGE 0006 -->
<!-- Navigation title: Eventual consistency -->
<!-- Navigation path: 2.4 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/eventual-consistency.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/eventual-consistency.md -->
<!-- Raw bytes: 1368 -->
<!-- Raw SHA-256: 9e74696e2caa6f9a67ecabd2f5c54b3ed7bcfdaf293cf6a283a39fb97755ae32 -->



# Connect Customer eventual consistency
<a name="eventual-consistency"></a>

The Connect Customer API follows an [eventual consistency](https://en.wikipedia.org/wiki/Eventual_consistency) model due to the distributed nature of the system. As a result, changes to Connect Customer resources might not be immediately visible to the subsequent commands you run. 

When you perform Connect Customer API calls, there might be a brief delay before the change is available throughout Connect Customer. It typically takes less than a few seconds for the change to propagate throughout the system, but in some cases it can take several minutes. You might get unexpected errors, such as a `ResourceNotFoundException` or an `InvalidRequestException`, during this time. For example, Connect Customer might return a `ResourceNotFoundException` if you call [DescribeUser](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeUser.html) immediately after calling [CreateUser](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateUser.html). 

We recommend that you configure a retry strategy on your Connect Customer clients to automatically retry operations after a brief waiting period. For more information, see [Retry behavior](https://docs.aws.amazon.com/sdkref/latest/guide/feature-retry-behavior.html) in the *AWS SDKs and Tools Reference Guide*.

<!-- END AWS SOURCE PAGE 0006 -->

<!-- BEGIN AWS SOURCE PAGE 0007 -->
<!-- Navigation title: Resource integrations -->
<!-- Navigation path: 2.5 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/resource-integrations.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/resource-integrations.md -->
<!-- Raw bytes: 4383 -->
<!-- Raw SHA-256: 9267d684a7f74ae3829528add53b9e4272ded08e857e5357195e857161857126 -->



# Resource integrations
<a name="resource-integrations"></a>

## CloudFormation
<a name="cloudformation-integration"></a>

Connect Customer is integrated with [CloudFormation](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/AWS_Connect.html), a service that allows you to treat infrastructure as code. Use CloudFormation to model, provision, and manage AWS and third-party resources. 

The following Connect Customer resource APIs support CloudFormation templates:
+ [AWS::Connect::ApprovedOrigin](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-approvedorigin.html)
+ [AWS::Connect::ContactFlow](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-contactflow.html)
+ [AWS::Connect::ContactFlowModule](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-contactflowmodule.html)
+ [AWS::Connect::EvaluationForm](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-evaluationform.html)
+ [AWS::Connect::HoursOfOperation](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-hoursofoperation.html)
+ [AWS::Connect::Instance](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-instance.html)
+ [AWS::Connect::InstanceStorageConfig](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-instancestorageconfig.html)
+ [AWS::Connect::IntegrationAssociation](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-integrationassociation.html)
+ [AWS::Connect::PhoneNumber](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-phonenumber.html)
+ [AWS::Connect::Prompt](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-prompt.html)
+ [AWS::Connect::Queue](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-queue.html)
+ [AWS::Connect::QuickConnect](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-quickconnect.html)
+ [AWS::Connect::RoutingProfile](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-routingprofile.html)
+ [AWS::Connect::Rule](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-rule.html)
+ [AWS::Connect::SecurityKey](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-securitykey.html)
+ [AWS::Connect::TaskTemplate](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-tasktemplate.html)
+ [AWS::Connect::TrafficDistributionGroup](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-trafficdistributiongroup.html)
+ [AWS::Connect::User](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-user.html)
+ [AWS::Connect::UserHierarchyGroup](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-userhierarchygroup.html)
+ [AWS::Connect::View](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-view.html)
+ [AWS::Connect::ViewVersion](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-viewversion.html)

## CloudTrail
<a name="cloudtrail-integration"></a>

Connect Customer is integrated with AWS CloudTrail, a service that provides a record of the Connect Customer API calls that a user, role, or AWS service makes. CloudTrail captures Connect Customer API calls as events. All public Connect Customer APIs support CloudTrail. 

For more information, see [Logging Connect Customer API calls with AWS CloudTrail.](https://docs.aws.amazon.com/connect/latest/adminguide/logging-using-cloudtrail.html) 

## EventBridge
<a name="eventbridge-integration"></a>

Connect Customer is integrated with Amazon EventBridge, a service that provides a record of the Connect Customer API calls that a user, role, or AWS service makes. All public Connect Customer APIs support EventBridge, with events published to CloudTrail consumable in EventBridge. 

Some Connect Customer resources are integrated directly into EventBridge. For more information, see [EventBridge events emitted by Connect Customer.](https://docs.aws.amazon.com/connect/latest/adminguide/connect-eventbridge-events.html) 

<!-- END AWS SOURCE PAGE 0007 -->

<!-- BEGIN AWS SOURCE PAGE 0008 -->
<!-- Navigation title: Connect Customer actions by resource -->
<!-- Navigation path: 3 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/actions-by-resource.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/actions-by-resource.md -->
<!-- Raw bytes: 1548 -->
<!-- Raw SHA-256: accd07d1792d8e2a973cb7a081594823865641dc9673e4885169b16201f8bde0 -->



# Connect Customer actions by resource
<a name="actions-by-resource"></a>

The following section lists the Connect Customer API actions by resource.
+ [Agent status actions](agent-status-api.md)
+ [Analytics data lake actions](analyticsdataset-api.md)
+ [Chat actions](chat-api.md)
+ [Contacts actions](contacts-api.md)
+ [Data table actions](data-tables-api.md)
+ [Email actions](email-api.md)
+ [Evaluation actions](evaluation-api.md)
+ [Files actions](files-api.md)
+ [Flows / Flow module actions](flows-api.md)
+ [Hierarchy group actions](hierarchy-groups-api.md)
+ [Hours of operation actions](hours-of-operation-api.md)
+ [Instance actions](instances-api.md)
+ [Integration association actions](integration-association-api.md)
+ [Metrics actions](metrics-api.md)
+ [Notifications actions](notifications-api.md)
+ [Phone number actions](phone-numbers-api.md)
+ [Predefined attributes actions](predefined-attributes-api.md)
+ [Prompt actions](prompts-api.md)
+ [Queue actions](queues-api.md)
+ [Quick connect actions](quick-connects-api.md)
+ [Routing profile actions](routing-profiles-api.md)
+ [Rules actions](rules-api.md)
+ [Security profile actions](security-profiles-api.md)
+ [Tag actions](tags-api.md)
+ [Task actions](tasks-api.md)
+ [Traffic distribution group actions](trafficdistributiongroups-api.md)
+ [Use cases actions](use-cases-api.md)
+ [User management actions](users-api.md)
+ [View actions](view-api.md)
+ [Vocabulary actions](vocabularies-api.md)
+ [Voice actions](voice-api.md)
+ [Workspace actions](workspaces-api.md)

<!-- END AWS SOURCE PAGE 0008 -->

<!-- BEGIN AWS SOURCE PAGE 0009 -->
<!-- Navigation title: Analytics data lake actions -->
<!-- Navigation path: 3.1 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/analyticsdataset-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/analyticsdataset-api.md -->
<!-- Raw bytes: 866 -->
<!-- Raw SHA-256: 3499e7f05bda3ccc7ff574b394be046f979cc23605657939e086b2f13c5e6de1 -->



# Analytics data lake actions
<a name="analyticsdataset-api"></a>

These APIs are in preview release for Connect Customer and are subject to change.

 The following API actions are available for analytics datasets:
+ [AssociateAnalyticsDataSet](https://docs.aws.amazon.com/connect/latest/APIReference/API_AssociateAnalyticsDataSet.html)
+ [BatchAssociateAnalyticsDataSet](https://docs.aws.amazon.com/connect/latest/APIReference/API_BatchAssociateAnalyticsDataSet.html)
+ [BatchDisassociateAnalyticsDataSet](https://docs.aws.amazon.com/connect/latest/APIReference/API_BatchDisassociateAnalyticsDataSet.html)
+ [DisassociateAnalyticsDataSet](https://docs.aws.amazon.com/connect/latest/APIReference/API_DisassociateAnalyticsDataSet.html)
+ [ListAnalyticsDataAssociations](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListAnalyticsDataAssociations.html)

<!-- END AWS SOURCE PAGE 0009 -->

<!-- BEGIN AWS SOURCE PAGE 0010 -->
<!-- Navigation title: Agent status actions -->
<!-- Navigation path: 3.2 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/agent-status-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/agent-status-api.md -->
<!-- Raw bytes: 1038 -->
<!-- Raw SHA-256: ee5ed2512dd2664996f6a05de17763f3164fc22c417ab84e93acd0f5ede05037 -->



# Agent status actions
<a name="agent-status-api"></a>

 The following API actions are available for agent status:
+ [CreateAgentStatus](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateAgentStatus.html)
+ [DescribeAgentStatus](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeAgentStatus.html)
+ [ListAgentStatuses](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListAgentStatuses.html)
+ [PutUserStatus](https://docs.aws.amazon.com/connect/latest/APIReference/API_PutUserStatus.html)
+ [SearchAgentStatuses](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchAgentStatuses.html)
+ [UpdateAgentStatus](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateAgentStatus.html)

**Note**  
Agent status ARNs cannot be deleted but can be renamed or disabled if needed.

For more information about agent status, see [About agent status](https://docs.aws.amazon.com/connect/latest/adminguide/metrics-agent-status.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0010 -->

<!-- BEGIN AWS SOURCE PAGE 0011 -->
<!-- Navigation title: Chat actions -->
<!-- Navigation path: 3.3 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/chat-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/chat-api.md -->
<!-- Raw bytes: 673 -->
<!-- Raw SHA-256: 1670aca8683c4e5cca305a50691f390b0aa80abfe47f1caad1899b354abfba53 -->



# Chat actions
<a name="chat-api"></a>

 The following API actions are available for chats:
+ [CreatePersistentContactAssociation](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreatePersistentContactAssociation.html)
+ [SendChatIntegrationEvent](https://docs.aws.amazon.com/connect/latest/APIReference/API_SendChatIntegrationEvent.html)
+ [StartChatContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_StartChatContact.html)

For more information about chat, see [Concepts: Web and mobile chat capabilities in Connect Customer](https://docs.aws.amazon.com/connect/latest/adminguide/chat.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0011 -->

<!-- BEGIN AWS SOURCE PAGE 0012 -->
<!-- Navigation title: Contacts actions -->
<!-- Navigation path: 3.4 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contacts-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contacts-api.md -->
<!-- Raw bytes: 4091 -->
<!-- Raw SHA-256: 1c0621eb1abb18f1a5ba23d429ea9caba8bd15de7038cb09c230b880abcde95b -->



# Contacts actions
<a name="contacts-api"></a>

 The following API actions are available for contacts:
+ [AssociateContactWithUser](https://docs.aws.amazon.com/connect/latest/APIReference/API_AssociateContactWithUser.html)
+ [BatchPutContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_BatchPutContact.html)
+ [CreateContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateContact.html) 
+ [CreateParticipant](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateParticipant.html)
+ [CreatePushNotificationRegistration](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreatePushNotificationRegistration.html)
+ [DeletePushNotificationRegistration](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeletePushNotificationRegistration.html)
+ [DescribeContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeContact.html)
+ [DismissUserContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_DismissUserContact.html)
+ [GetContactAttributes](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetContactAttributes.html)
+ [ListAssociatedContacts](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListAssociatedContacts.html)
+ [ListContactReferences](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListContactReferences.html)
+ [ListRealtimeContactAnalysisSegments](https://docs.aws.amazon.com/contact-lens/latest/APIReference/API_ListRealtimeContactAnalysisSegments.html) 
+ [ListRealtimeContactAnalysisSegmentsV2](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListRealtimeContactAnalysisSegmentsV2.html)
+ [MonitorContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_MonitorContact.html)
+ [SearchContacts](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchContacts.html)
+ [StartContactStreaming](https://docs.aws.amazon.com/connect/latest/APIReference/API_StartContactStreaming.html)
+ [StartOutboundChatContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_StartOutboundChatContact.html)
+ [StartOutboundVoiceContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_StartOutboundVoiceContact.html)
+ [StartScreenSharing](https://docs.aws.amazon.com/connect/latest/APIReference/API_StartScreenSharing.html)
+ [StartTaskContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_StartTaskContact.html)
+ [StartWebRTCContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_StartWebRTCContact.html)
+ [StopContactStreaming](https://docs.aws.amazon.com/connect/latest/APIReference/API_StopContactStreaming.html)
+ [StopContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_StopContact.html)
+ [TagContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_TagContact.html)
+ [TransferContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_TransferContact.html)
+ [UntagContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_UntagContact.html)
+ [UpdateContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateContact.html)
+ [UpdateContactAttributes](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateContactAttributes.html)
+ [UpdateContactRoutingData](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateContactRoutingData.html)
+ [UpdateContactSchedule](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateContactSchedule.html)

For more information about contacts, see the following topics in the *Connect Customer Administrator Guide*: 
+ [Connect Customer contact events](https://docs.aws.amazon.com/connect/latest/adminguide/contact-events.html)
+ [Contact records data model](https://docs.aws.amazon.com/connect/latest/adminguide/ctr-data-model.html)
+ [Capture customer audio: live media streaming](https://docs.aws.amazon.com/connect/latest/adminguide/customer-voice-streams.html) 
+ [Customize chat flow experiences by integrating custom participants](https://docs.aws.amazon.com/connect/latest/adminguide/chat-customize-flow.html)

<!-- END AWS SOURCE PAGE 0012 -->

<!-- BEGIN AWS SOURCE PAGE 0013 -->
<!-- Navigation title: Data table actions -->
<!-- Navigation path: 3.5 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/data-tables-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/data-tables-api.md -->
<!-- Raw bytes: 2495 -->
<!-- Raw SHA-256: cc2000d43446f46f73aa078f7288195ad4c545f704f07d7736d4a39d4085cc46 -->



# Data table actions
<a name="data-tables-api"></a>

The following API actions are available for data tables:
+ [BatchCreateDataTableValue](https://docs.aws.amazon.com/connect/latest/APIReference/API_BatchCreateDataTableValue.html)
+ [BatchDeleteDataTableValue](https://docs.aws.amazon.com/connect/latest/APIReference/API_BatchDeleteDataTableValue.html)
+ [BatchDescribeDataTableValue](https://docs.aws.amazon.com/connect/latest/APIReference/API_BatchDescribeDataTableValue.html)
+ [BatchUpdateDataTableValue](https://docs.aws.amazon.com/connect/latest/APIReference/API_BatchUpdateDataTableValue.html)
+ [CreateDataTable](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateDataTable.html)
+ [CreateDataTableAttribute](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateDataTableAttribute.html)
+ [DeleteDataTable](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteDataTable.html)
+ [DeleteDataTableAttribute](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteDataTableAttribute.html)
+ [DescribeDataTable](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeDataTable.html)
+ [DescribeDataTableAttribute](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeDataTableAttribute.html)
+ [EvaluateDataTableValues](https://docs.aws.amazon.com/connect/latest/APIReference/API_EvaluateDataTableValues.html)
+ [ListDataTableAttributes](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListDataTableAttributes.html)
+ [ListDataTablePrimaryValues](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListDataTablePrimaryValues.html)
+ [ListDataTables](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListDataTables.html)
+ [ListDataTableValues](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListDataTableValues.html)
+ [SearchDataTables](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchDataTables.html)
+ [UpdateDataTableAttribute](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateDataTableAttribute.html)
+ [UpdateDataTableMetadata](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateDataTableMetadata.html)
+ [UpdateDataTablePrimaryValues](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateDataTablePrimaryValues.html)

For more information about data tables, see [Data tables](https://docs.aws.amazon.com/connect/latest/adminguide/data-tables.html) in the *Connect Customer Administrator Guide*.

<!-- END AWS SOURCE PAGE 0013 -->

<!-- BEGIN AWS SOURCE PAGE 0014 -->
<!-- Navigation title: Email actions -->
<!-- Navigation path: 3.6 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/email-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/email-api.md -->
<!-- Raw bytes: 1581 -->
<!-- Raw SHA-256: 4685197222d8a2b4cbe6f0b0ae4fab7a9c135bd55e3ad41a18722e0d82655408 -->



# Email actions
<a name="email-api"></a>

 The following API actions are available for email:
+ [AssociateEmailAddressAlias](https://docs.aws.amazon.com/connect/latest/APIReference/API_AssociateEmailAddressAlias.html)
+ [CreateEmailAddress](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateEmailAddress.html)
+ [DeleteEmailAddress](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteEmailAddress.html)
+ [DescribeEmailAddress](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeEmailAddress.html)
+ [DisassociateEmailAddressAlias](https://docs.aws.amazon.com/connect/latest/APIReference/API_DisassociateEmailAddressAlias.html)
+ [SearchEmailAddresses](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchEmailAddresses.html)
+ [SendOutboundEmail](https://docs.aws.amazon.com/connect/latest/APIReference/API_SendOutboundEmail.html)
+ [StartEmailContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_StartEmailContact.html)
+ [StartOutboundEmailContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_StartOutboundEmailContact.html)
+ [UpdateEmailAddressMetadata](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateEmailAddressMetadata.html)
+ [UpdateQueueOutboundEmailConfig](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateQueueOutboundEmailConfig.html)

For more information about email, see [Set up email in Connect Customer](https://docs.aws.amazon.com/connect/latest/adminguide/setup-email-channel.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0014 -->

<!-- BEGIN AWS SOURCE PAGE 0015 -->
<!-- Navigation title: Evaluation actions -->
<!-- Navigation path: 3.7 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/evaluation-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/evaluation-api.md -->
<!-- Raw bytes: 2202 -->
<!-- Raw SHA-256: eb5a8b543711d1b374dc70fd914e71d48fbc87efaf19a28d1d61c7f0c76ae3a1 -->



# Evaluation actions
<a name="evaluation-api"></a>

 The following API actions are available for evaluations:
+ [ActivateEvaluationForm](https://docs.aws.amazon.com/connect/latest/APIReference/API_ActivateEvaluationForm.html)
+ [CreateEvaluationForm](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateEvaluationForm.html)
+ [DeactivateEvaluationForm](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeactivateEvaluationForm.html)
+ [DeleteContactEvaluation](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteContactEvaluation.html)
+ [DescribeContactEvaluation](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeContactEvaluation.html)
+ [DeleteEvaluationForm](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteEvaluationForm.html)
+ [DescribeEvaluationForm](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeEvaluationForm.html)
+ [ListContactEvaluations](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListContactEvaluations.html)
+ [ListEvaluationForms](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListEvaluationForms.html)
+ [ListEvaluationFormVersions](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListEvaluationFormVersions.html)
+ [StartContactEvaluation](https://docs.aws.amazon.com/connect/latest/APIReference/API_StartContactEvaluation.html)
+ [SubmitContactEvaluation](https://docs.aws.amazon.com/connect/latest/APIReference/API_SubmitContactEvaluation.html)
+ [UpdateContactEvaluation](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateContactEvaluation.html)
+ [UpdateEvaluationForm](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateEvaluationForm.html)

To create a CloudFormation template for evaluation forms, see the following topic:
+  [AWS::Connect::EvaluationForm](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-evaluationform.html) resource in the *CloudFormation User Guide*

For more information about evaluations, see [Evaluate agent performance](https://docs.aws.amazon.com/connect/latest/adminguide/evaluations.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0015 -->

<!-- BEGIN AWS SOURCE PAGE 0016 -->
<!-- Navigation title: Files actions -->
<!-- Navigation path: 3.8 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/files-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/files-api.md -->
<!-- Raw bytes: 924 -->
<!-- Raw SHA-256: c7673c5fa6afa735df3fff49fac394e9b371273aa215c80cfbbc461b18dec73a -->



# Files actions
<a name="files-api"></a>

 The following API actions are available for Files:
+ [StartAttachedFileUpload](https://docs.aws.amazon.com/connect/latest/APIReference/API_StartAttachedFileUpload.html)
+ [CompleteAttachedFileUpload](https://docs.aws.amazon.com/connect/latest/APIReference/API_CompleteAttachedFileUpload.html)
+ [GetAttachedFile](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetAttachedFile.html)
+ [BatchGetAttachedFileMetadata](https://docs.aws.amazon.com/connect/latest/APIReference/API_BatchGetAttachedFileMetadata.html)
+ [DeleteAttachedFile](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteAttachedFile.html)

For more information about attached files, see [Enable attachments to share files using chat and upload files to cases ](https://docs.aws.amazon.com/connect/latest/adminguide/enable-attachments.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0016 -->

<!-- BEGIN AWS SOURCE PAGE 0017 -->
<!-- Navigation title: Flows / Flow module actions -->
<!-- Navigation path: 3.9 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flows-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flows-api.md -->
<!-- Raw bytes: 3386 -->
<!-- Raw SHA-256: 92bd519744573c906a223aacf97bbb297d9db493137dfb304e25645e7641fd5e -->



# Flows / Flow module actions
<a name="flows-api"></a>

 The following API actions are available for flows and flow modules:
+ [AssociateFlow](https://docs.aws.amazon.com/connect/latest/APIReference/API_AssociateFlow.html)
+ [BatchGetFlowAssociation](https://docs.aws.amazon.com/connect/latest/APIReference/API_BatchGetFlowAssociation.html)
+ [CreateContactFlow](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateContactFlow.html)
+ [CreateContactFlowModule](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateContactFlowModule.html)
+ [CreateContactFlowVersion](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateContactFlowVersion.html)
+ [DeleteContactFlow](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteContactFlow.html)
+ [DeleteContactFlowModule](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteContactFlowModule.html)
+ [DescribeContactFlow](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeContactFlow.html)
+ [DescribeContactFlowModule](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeContactFlowModule.html)
+ [DisassociateFlow](https://docs.aws.amazon.com/connect/latest/APIReference/API_DisassociateFlow.html)
+ [GetFlowAssociation](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetFlowAssociation.html)
+ [ListContactFlows](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListContactFlows.html)
+ [ListContactFlowModules](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListContactFlowModules.html)
+ [ListContactFlowVersions](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListContactFlowVersions.html)
+ [ListFlowAssociations](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListFlowAssociations.html)
+ [SearchContactFlows](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchContactFlows.html)
+ [SearchContactFlowModules](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchContactFlowModules.html)
+ [UpdateContactFlowContent](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateContactFlowContent.html)
+ [UpdateContactFlowMetadata](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateContactFlowMetadata.html)
+ [UpdateContactFlowModuleContent](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateContactFlowModuleContent.html)
+ [UpdateContactFlowModuleMetadata](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateContactFlowModuleMetadata.html)
+ [UpdateContactFlowName](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateContactFlowName.html)

To create a CloudFormation template for flows, see the following topics:
+ [AWS::Connect::ContactFlow](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-contactflow.html)
+ [AWS::Connect::ContactFlowModule](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-contactflowmodule.html)

Use the [Flow language](https://docs.aws.amazon.com/connect/latest/APIReference/flow-language.html) to programmatically write flows rather than drag blocks onto the flow designer.

For more information about flows, see [Create Connect Customer flows](https://docs.aws.amazon.com/connect/latest/adminguide/connect-contact-flows.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0017 -->

<!-- BEGIN AWS SOURCE PAGE 0018 -->
<!-- Navigation title: Hierarchy group actions -->
<!-- Navigation path: 3.10 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/hierarchy-groups-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/hierarchy-groups-api.md -->
<!-- Raw bytes: 1865 -->
<!-- Raw SHA-256: 96d6bb3f62312f195a8d34cec2acf6ff429ba67a3cd17d3b7c7de72d21b30aa1 -->



# Hierarchy group actions
<a name="hierarchy-groups-api"></a>

 The following API actions are available for hierarchy groups:
+ [CreateUserHierarchyGroup](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateUserHierarchyGroup.html)
+ [DeleteUserHierarchyGroup](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteUserHierarchyGroup.html)
+ [DescribeUserHierarchyGroup](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeUserHierarchyGroup.html)
+ [DescribeUserHierarchyStructure](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeUserHierarchyStructure.html)
+ [ListUserHierarchyGroups](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListUserHierarchyGroups.html)
+ [SearchUserHierarchyGroups](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchUserHierarchyGroups.html)
+ [UpdateUserHierarchy](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateUserHierarchy.html)
+ [UpdateUserHierarchyGroupName](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateUserHierarchyGroupName.html)
+ [UpdateUserHierarchyStructure](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateUserHierarchyStructure.html)

To create a CloudFormation template for hierarchy groups, see the following topic:
+ [AWS::Connect::UserHierarchyGroup](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-userhierarchygroup.html)

For more information about managing users, see [Manage users in Connect Customer](https://docs.aws.amazon.com/connect/latest/adminguide/manage-users.html) in the *Connect Customer Administrator Guide*. 

For more information about agent hierarchies, see [Set up agent hierarchies](https://docs.aws.amazon.com/connect/latest/adminguide/agent-hierarchy.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0018 -->

<!-- BEGIN AWS SOURCE PAGE 0019 -->
<!-- Navigation title: Hours of operation actions -->
<!-- Navigation path: 3.11 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/hours-of-operation-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/hours-of-operation-api.md -->
<!-- Raw bytes: 2708 -->
<!-- Raw SHA-256: a5e9ab0b3c6652c97cbd5f180563f7e1a5897db5d9ee1928fc4d884bea3e09db -->



# Hours of operation actions
<a name="hours-of-operation-api"></a>

 The following API actions are available for managing hours of operation:
+ [CreateHoursOfOperation](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateHoursOfOperation.html)
+ [DescribeHoursOfOperation](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeHoursOfOperation.html)
+ [DeleteHoursOfOperation](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteHoursOfOperation.html)
+ [ListHoursOfOperations](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListHoursOfOperations.html)
+ [SearchHoursOfOperations](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchHoursOfOperations.html)
+ [UpdateHoursOfOperation](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateHoursOfOperation.html)
+ [ListChildHoursOfOperations](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListChildHoursOfOperations.html)
+ [AssociateHoursOfOperations](https://docs.aws.amazon.com/connect/latest/APIReference/API_AssociateHoursOfOperations.html)
+ [DisassociateHoursOfOperations](https://docs.aws.amazon.com/connect/latest/APIReference/API_DisassociateHoursOfOperations.html)

 The following API actions are available for managing hours of operation overrides:
+ [CreateHoursOfOperationOverride](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateHoursOfOperationOverride.html)
+ [DeleteHoursOfOperationOverride](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteHoursOfOperationOverride.html)
+ [DescribeHoursOfOperationOverride](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeHoursOfOperationOverride.html)
+ [GetEffectiveHoursOfOperations](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetEffectiveHoursOfOperations.html)
+ [ListHoursOfOperationOverrides](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListHoursOfOperationOverrides.html)
+ [SearchHoursOfOperationOverrides](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchHoursOfOperationOverrides.html)
+ [UpdateHoursOfOperationOverride](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateHoursOfOperationOverride.html)

To create a CloudFormation template for hours of operation, see the following topic:
+ [AWS::Connect::HoursOfOperation](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-hoursofoperation.html)

For more information about hours of operation and overrides, see [Set the hours of operation and timezone for a queue](https://docs.aws.amazon.com/connect/latest/adminguide/set-hours-operation.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0019 -->

<!-- BEGIN AWS SOURCE PAGE 0020 -->
<!-- Navigation title: Instance actions -->
<!-- Navigation path: 3.12 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/instances-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/instances-api.md -->
<!-- Raw bytes: 3926 -->
<!-- Raw SHA-256: 74e05371604dfc2ea8cad315f38e9744f9867da75ba17192b15495c60c0850b8 -->



# Instance actions
<a name="instances-api"></a>

 The following API actions are available for instances:
+ [AssociateApprovedOrigin](https://docs.aws.amazon.com/connect/latest/APIReference/API_AssociateApprovedOrigin.html)
+ [AssociateBot](https://docs.aws.amazon.com/connect/latest/APIReference/API_AssociateBot.html)
+ [AssociateInstanceStorageConfig](https://docs.aws.amazon.com/connect/latest/APIReference/API_AssociateInstanceStorageConfig.html)
+ [AssociateLambdaFunction](https://docs.aws.amazon.com/connect/latest/APIReference/API_AssociateLambdaFunction.html)
+ [AssociateLexBot](https://docs.aws.amazon.com/connect/latest/APIReference/API_AssociateLexBot.html)
+ [AssociateSecurityKey](https://docs.aws.amazon.com/connect/latest/APIReference/API_AssociateSecurityKey.html)
+ [CreateInstance](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateInstance.html)
+ [DeleteInstance](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteInstance.html)
+ [DescribeInstance](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeInstance.html)
+ [DescribeInstanceAttribute](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeInstanceAttribute.html)
+ [DescribeInstanceStorageConfig](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeInstanceStorageConfig.html)
+ [DisassociateApprovedOrigin](https://docs.aws.amazon.com/connect/latest/APIReference/API_DisassociateApprovedOrigin.html)
+ [DisassociateBot](https://docs.aws.amazon.com/connect/latest/APIReference/API_DisassociateBot.html)
+ [DisassociateInstanceStorageConfig](https://docs.aws.amazon.com/connect/latest/APIReference/API_DisassociateInstanceStorageConfig.html)
+ [DisassociateLambdaFunction](https://docs.aws.amazon.com/connect/latest/APIReference/API_DisassociateLambdaFunction.html)
+ [DisassociateLexBot](https://docs.aws.amazon.com/connect/latest/APIReference/API_DisassociateLexBot.html)
+ [DisassociateSecurityKey](https://docs.aws.amazon.com/connect/latest/APIReference/API_DisassociateSecurityKey.html)
+ [GetFederationToken](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetFederationToken.html)
+ [ListApprovedOrigins](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListApprovedOrigins.html)
+ [ListBots](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListBots.html)
+ [ListInstances](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListInstances.html)
+ [ListInstanceAttributes](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListInstanceAttributes.html)
+ [ListInstanceStorageConfigs](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListInstanceStorageConfigs.html)
+ [ListLambdaFunctions](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListLambdaFunctions.html)
+ [ListLexBots](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListLexBots.html)
+ [ListSecurityKeys](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListSecurityKeys.html)
+ [ReplicateInstance](https://docs.aws.amazon.com/connect/latest/APIReference/API_ReplicateInstance.html)
+ [UpdateInstanceAttribute](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateInstanceAttribute.html)
+ [UpdateInstanceStorageConfig](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateInstanceStorageConfig.html)

To create a CloudFormation template for instances, see the following topics:
+ [AWS::Connect::Instance](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-instance.html)
+ [AWS::Connect::InstanceStorageConfig](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-instancestorageconfig.html)

For more information about instances, see [Create an Connect Customer instance](https://docs.aws.amazon.com/connect/latest/adminguide/amazon-connect-instances.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0020 -->

<!-- BEGIN AWS SOURCE PAGE 0021 -->
<!-- Navigation title: Integration association actions -->
<!-- Navigation path: 3.13 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/integration-association-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/integration-association-api.md -->
<!-- Raw bytes: 976 -->
<!-- Raw SHA-256: f7f1889769beab7a238a478829922467387e87ee2172759ded9ca218f5763643 -->



# Integration association actions
<a name="integration-association-api"></a>

The following API actions are available for integration associations:
+ [CreateIntegrationAssociation](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateIntegrationAssociation.html)
+ [DeleteIntegrationAssociation](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteIntegrationAssociation.html)
+ [ListIntegrationAssociations](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListIntegrationAssociations.html)

To create a CloudFormation template for instance associations, see the following topic:
+ [AWS::Connect::IntegrationAssociation](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-integrationassociation.html)

For more information about integration associations, see [Set up pre-built integrations](https://docs.aws.amazon.com/connect/latest/adminguide/crm.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0021 -->

<!-- BEGIN AWS SOURCE PAGE 0022 -->
<!-- Navigation title: Metrics actions -->
<!-- Navigation path: 3.14 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/metrics-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/metrics-api.md -->
<!-- Raw bytes: 853 -->
<!-- Raw SHA-256: f7ad8f2c1c38a524a04b4092641fd96685834dd6464a9e9eb715b8290ae0ff60 -->



# Metrics actions
<a name="metrics-api"></a>

The following API actions are available for metrics:
+ [GetContactMetrics](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetContactMetrics.html)
+ [GetCurrentMetricData](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetCurrentMetricData.html)
+ [GetCurrentUserData](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetCurrentUserData.html)
+ [GetMetricData](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetMetricData.html)
+ [GetMetricDataV2](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetMetricDataV2.html)

For more information about metrics, see [Metrics, dashboards, and reports in Connect Customer](https://docs.aws.amazon.com/connect/latest/adminguide/amazon-connect-metrics.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0022 -->

<!-- BEGIN AWS SOURCE PAGE 0023 -->
<!-- Navigation title: Notifications actions -->
<!-- Navigation path: 3.15 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/notifications-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/notifications-api.md -->
<!-- Raw bytes: 1243 -->
<!-- Raw SHA-256: 60c108721f1cc05fccd743067224fb664fb986d0b0ca2705d843885353357f0a -->



# Notifications actions
<a name="notifications-api"></a>

The following API actions are available for notifications:
+ [CreateNotification](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateNotification.html)
+ [DeleteNotification](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteNotification.html)
+ [DescribeNotification](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeNotification.html)
+ [ListNotifications](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListNotifications.html)
+ [ListUserNotifications](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListUserNotifications.html)
+ [SearchNotifications](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchNotifications.html)
+ [UpdateNotificationContent](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateNotificationContent.html)
+ [UpdateUserNotificationStatus](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateUserNotificationStatus.html)

For more information about notifications, see [Notifications Connect Customer](https://docs.aws.amazon.com/connect/latest/adminguide/amazon-connect-notifications.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0023 -->

<!-- BEGIN AWS SOURCE PAGE 0024 -->
<!-- Navigation title: Phone number actions -->
<!-- Navigation path: 3.16 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/phone-numbers-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/phone-numbers-api.md -->
<!-- Raw bytes: 1828 -->
<!-- Raw SHA-256: c8e9b2d7a80d9b57562dae4b0c3894aa850588f00f87b50b8273da510a4820de -->



# Phone number actions
<a name="phone-numbers-api"></a>

The following API actions are available for phone numbers:
+ [AssociatePhoneNumberContactFlow](https://docs.aws.amazon.com/connect/latest/APIReference/API_AssociatePhoneNumberContactFlow.html)
+ [ClaimPhoneNumber](https://docs.aws.amazon.com/connect/latest/APIReference/API_ClaimPhoneNumber.html)
+ [DescribePhoneNumber](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribePhoneNumber.html)
+ [DisassociatePhoneNumberContactFlow](https://docs.aws.amazon.com/connect/latest/APIReference/API_DisassociatePhoneNumberContactFlow.html)
+ [ImportPhoneNumber](https://docs.aws.amazon.com/connect/latest/APIReference/API_ImportPhoneNumber.html)
+ [ListPhoneNumbers](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListPhoneNumbers.html)
+ [ListPhoneNumbersV2](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListPhoneNumbersV2.html)
+ [ReleasePhoneNumber](https://docs.aws.amazon.com/connect/latest/APIReference/API_ReleasePhoneNumber.html)
+ [SearchAvailablePhoneNumbers](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchAvailablePhoneNumbers.html)
+ [UpdatePhoneNumber](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdatePhoneNumber.html)
+ [UpdatePhoneNumberMetadata](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdatePhoneNumberMetadata.html)

To create a CloudFormation template for phone numbers, see the following topic:
+ [AWS::Connect::PhoneNumber](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-phonenumber.html)

For more information about phone numbers, see [Set up phone numbers for your contact center](https://docs.aws.amazon.com/connect/latest/adminguide/contact-center-phone-number.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0024 -->

<!-- BEGIN AWS SOURCE PAGE 0025 -->
<!-- Navigation title: Predefined attributes actions -->
<!-- Navigation path: 3.17 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/predefined-attributes-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/predefined-attributes-api.md -->
<!-- Raw bytes: 1240 -->
<!-- Raw SHA-256: 47a8199b34c603942b22b3688336a69699a7d8f2a52da0597fcacb41f565847d -->



# Predefined attributes actions
<a name="predefined-attributes-api"></a>

The following API actions are available for predefined attributes:
+ [CreatePredefinedAttribute](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreatePredefinedAttribute.html)
+ [DescribePredefinedAttribute](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribePredefinedAttribute.html)
+ [ListPredefinedAttributes](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListPredefinedAttributes.html)
+ [SearchPredefinedAttributes](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchPredefinedAttributes.html)
+ [UpdatePredefinedAttribute](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdatePredefinedAttribute.html)

To create a CloudFormation template for predefined attributes, see the following topic:
+ [AWS::Connect::PredefinedAttribute](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-predefinedattribute.html)

For more information about predefined attributes, see [Create predefined attributes for routing contacts to agents](https://docs.aws.amazon.com/connect/latest/adminguide/predefined-attributes.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0025 -->

<!-- BEGIN AWS SOURCE PAGE 0026 -->
<!-- Navigation title: Prompt actions -->
<!-- Navigation path: 3.18 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/prompts-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/prompts-api.md -->
<!-- Raw bytes: 1148 -->
<!-- Raw SHA-256: fed44434c7cb6c41bafec341d6b4a7f13eae2e5928e71723b03e4e70f0c979d9 -->



# Prompt actions
<a name="prompts-api"></a>

The following API actions are available for prompts:
+ [CreatePrompt](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreatePrompt.html)
+ [DeletePrompt](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeletePrompt.html)
+ [DescribePrompt](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribePrompt.html)
+ [GetPromptFile](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetPromptFile.html)
+ [ListPrompts](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListPrompts.html)
+ [SearchPrompts](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchPrompts.html)
+ [UpdatePrompt](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdatePrompt.html)

To create a CloudFormation template for prompts, see the following topic:
+ [AWS::Connect::Prompt](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-prompt.html)

For more information about prompts, see [Create prompts](https://docs.aws.amazon.com/connect/latest/adminguide/prompts.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0026 -->

<!-- BEGIN AWS SOURCE PAGE 0027 -->
<!-- Navigation title: Queue actions -->
<!-- Navigation path: 3.19 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/queues-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/queues-api.md -->
<!-- Raw bytes: 1528 -->
<!-- Raw SHA-256: 41c37bb288dece9c73870e101ad5828ed32b889d2ac7d8ca001f0dec9b827511 -->



# Queue actions
<a name="queues-api"></a>

The following API actions are available for queues:
+ [CreateQueue](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateQueue.html)
+ [DeleteQueue](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteQueue.html)
+ [DescribeQueue](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeQueue.html)
+ [ListQueues](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListQueues.html)
+ [SearchQueues](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchQueues.html)
+ [UpdateQueueHoursOfOperation](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateQueueHoursOfOperation.html)
+ [UpdateQueueMaxContacts](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateQueueMaxContacts.html)
+ [UpdateQueueName](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateQueueName.html)
+ [UpdateQueueOutboundCallerConfig](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateQueueOutboundCallerConfig.html)
+ [UpdateQueueStatus](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateQueueStatus.html)

To create a CloudFormation template for queues, see the following topic:
+ [AWS::Connect::Queue](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-queue.html)

For more information about queues, see [Set up routing](https://docs.aws.amazon.com/connect/latest/adminguide/connect-queues.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0027 -->

<!-- BEGIN AWS SOURCE PAGE 0028 -->
<!-- Navigation title: Quick connect actions -->
<!-- Navigation path: 3.20 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/quick-connects-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/quick-connects-api.md -->
<!-- Raw bytes: 1685 -->
<!-- Raw SHA-256: 76f2224bf4c7ec90a39a4120ca9b2c86abab67591cfa038b4990c261e51e6677 -->



# Quick connect actions
<a name="quick-connects-api"></a>

The following API actions are available for quick connects:
+ [AssociateQueueQuickConnects](https://docs.aws.amazon.com/connect/latest/APIReference/API_AssociateQueueQuickConnects.html)
+ [CreateQuickConnect](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateQuickConnect.html)
+ [DeleteQuickConnect](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteQuickConnect.html)
+ [DescribeQuickConnect](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeQuickConnect.html)
+ [DisassociateQueueQuickConnects](https://docs.aws.amazon.com/connect/latest/APIReference/API_DisassociateQueueQuickConnects.html)
+ [ListQueueQuickConnects](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListQueueQuickConnects.html)
+ [ListQuickConnects](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListQuickConnects.html)
+ [SearchQuickConnects](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchQuickConnects.html)
+ [UpdateQuickConnectConfig](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateQuickConnectConfig.html)
+ [UpdateQuickConnectName](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateQuickConnectName.html)

To create a CloudFormation template for quick connects, see the following topic:
+ [AWS::Connect::QuickConnect](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-quickconnect.html)

For more information about quick connects, see [Create quick connects](https://docs.aws.amazon.com/connect/latest/adminguide/quick-connects.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0028 -->

<!-- BEGIN AWS SOURCE PAGE 0029 -->
<!-- Navigation title: Routing profile actions -->
<!-- Navigation path: 3.21 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/routing-profiles-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/routing-profiles-api.md -->
<!-- Raw bytes: 2182 -->
<!-- Raw SHA-256: 61850e44540b8705db80fe9fbd2357559a52b162e4dac1191e22955251337ef1 -->



# Routing profile actions
<a name="routing-profiles-api"></a>

The following API actions are available for routing profiles:
+ [AssociateRoutingProfileQueues](https://docs.aws.amazon.com/connect/latest/APIReference/API_AssociateRoutingProfileQueues.html)
+ [CreateRoutingProfile](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateRoutingProfile.html)
+ [DeleteRoutingProfile](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteRoutingProfile.html)
+ [DescribeRoutingProfile](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeRoutingProfile.html)
+ [DisassociateRoutingProfileQueues](https://docs.aws.amazon.com/connect/latest/APIReference/API_DisassociateRoutingProfileQueues.html)
+ [ListRoutingProfileManualAssignmentQueues](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListRoutingProfileManualAssignmentQueues.html)
+ [ListRoutingProfiles](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListRoutingProfiles.html)
+ [ListRoutingProfileQueues](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListRoutingProfileQueues.html)
+ [SearchRoutingProfiles](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchRoutingProfiles.html)
+ [UpdateRoutingProfileConcurrency](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateRoutingProfileConcurrency.html)
+ [UpdateRoutingProfileDefaultOutboundQueue](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateRoutingProfileDefaultOutboundQueue.html)
+ [UpdateRoutingProfileName](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateRoutingProfileName.html)
+ [UpdateRoutingProfileQueues](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateRoutingProfileQueues.html)

To create a CloudFormation template for routing profiles, see the following topic:
+ [AWS::Connect::RoutingProfile](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-routingprofile.html)

For more information about routing profiles, see [Create a routing profile](https://docs.aws.amazon.com/connect/latest/adminguide/routing-profiles.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0029 -->

<!-- BEGIN AWS SOURCE PAGE 0030 -->
<!-- Navigation title: Rules actions -->
<!-- Navigation path: 3.22 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/rules-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/rules-api.md -->
<!-- Raw bytes: 1221 -->
<!-- Raw SHA-256: 536a1b96ac3a391b4970c9fbd72be546c011c72acdac32ec9ad7d01f42a03d9b -->



# Rules actions
<a name="rules-api"></a>

The following API actions are available for rules:
+ [CreateRule](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateRule.html)
+ [DeleteRule](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteRule.html)
+ [DescribeRule](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeRule.html)
+ [ListRules](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListRules.html)
+ [UpdateRule](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateRule.html)

To create a CloudFormation template for rules, see the following topic:
+ [AWS::Connect::Rule](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-rule.html)

Use the [Rules Function language](https://docs.aws.amazon.com/connect/latest/APIReference/connect-rules-language.html) to code conditions for the rules. 

For more information about Connect Customer rules, see [Create rules](https://docs.aws.amazon.com/connect/latest/adminguide/connect-rules.html) and [Create rules with Contact Lens](https://docs.aws.amazon.com/connect/latest/adminguide/build-rules-for-contact-lens.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0030 -->

<!-- BEGIN AWS SOURCE PAGE 0031 -->
<!-- Navigation title: Security profile actions -->
<!-- Navigation path: 3.23 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/security-profiles-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/security-profiles-api.md -->
<!-- Raw bytes: 1501 -->
<!-- Raw SHA-256: e9d1c248f2735003d04e592c5d7e905a1c69176a5b32fc24598795bbac25b02b -->



# Security profile actions
<a name="security-profiles-api"></a>

The following API actions are available for security profiles:
+ [CreateSecurityProfile](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateSecurityProfile.html)
+ [DescribeSecurityProfile](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeSecurityProfile.html)
+ [DeleteSecurityProfile](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteSecurityProfile.html)
+ [ListSecurityProfiles](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListSecurityProfiles.html)
+ [ListSecurityProfileApplications](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListSecurityProfileApplications.html)
+ [ListSecurityProfilePermissions](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListSecurityProfilePermissions.html)
+ [SearchSecurityProfiles](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchSecurityProfiles.html)
+ [UpdateSecurityProfile](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateSecurityProfile.html)

To create a CloudFormation template for tasks, see the following topic:
+ [AWS::Connect::SecurityProfile](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-securityprofile.html)

For more information about security profiles, see [Security profiles](https://docs.aws.amazon.com/connect/latest/adminguide/connect-security-profiles.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0031 -->

<!-- BEGIN AWS SOURCE PAGE 0032 -->
<!-- Navigation title: Tag actions -->
<!-- Navigation path: 3.24 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/tags-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/tags-api.md -->
<!-- Raw bytes: 694 -->
<!-- Raw SHA-256: 74d0bbc968dd22ce5da8598d8d855bc60f16c379216ecac91158ea01ca26b649 -->



# Tag actions
<a name="tags-api"></a>

The following API actions are available for tags:
+ [SearchResourceTags](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchResourceTags.html)
+ [TagResource](https://docs.aws.amazon.com/connect/latest/APIReference/API_TagResource.html)
+ [ListTagsForResource](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListTagsForResource.html)
+ [UntagResource](https://docs.aws.amazon.com/connect/latest/APIReference/API_UntagResource.html)

For more information about tags, see [Tagging resources in Connect Customer](https://docs.aws.amazon.com/connect/latest/adminguide/tagging.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0032 -->

<!-- BEGIN AWS SOURCE PAGE 0033 -->
<!-- Navigation title: Task actions -->
<!-- Navigation path: 3.25 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/tasks-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/tasks-api.md -->
<!-- Raw bytes: 1359 -->
<!-- Raw SHA-256: edf3455757a3c266ba147c79d7b611c2a993f537c1509782087f9d22e8d1ad2d -->



# Task actions
<a name="tasks-api"></a>

The following API actions are available for tasks:
+ [CreateTaskTemplate](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateTaskTemplate.html)
+ [DeleteTaskTemplate](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteTaskTemplate.html)
+ [GetTaskTemplate](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetTaskTemplate.html)
+ [ListTaskTemplates](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListTaskTemplates.html)
+ [StartTaskContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_StartTaskContact.html)
+ [UpdateTaskTemplate](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateTaskTemplate.html)

To create a CloudFormation template for tasks, see the following topic:
+ [AWS::Connect::TaskTemplate](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-tasktemplate.html)

For more information about tasks, see the following topics in the *Connect Customer Administrator Guide*:
+ [Tasks](https://docs.aws.amazon.com/connect/latest/adminguide/tasks.html)
+ [Set up tasks](https://docs.aws.amazon.com/connect/latest/adminguide/concepts-getting-started-tasks.html)
+ [Set up applications for task creation](https://docs.aws.amazon.com/connect/latest/adminguide/integrate-external-apps-tasks.html)

<!-- END AWS SOURCE PAGE 0033 -->

<!-- BEGIN AWS SOURCE PAGE 0034 -->
<!-- Navigation title: Traffic distribution group actions -->
<!-- Navigation path: 3.26 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/trafficdistributiongroups-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/trafficdistributiongroups-api.md -->
<!-- Raw bytes: 1858 -->
<!-- Raw SHA-256: 856be68fc17df7242356deb7b811ef9563e0f24bad9200a5dc61efa60737a26e -->



# Traffic distribution group actions
<a name="trafficdistributiongroups-api"></a>

The following API actions are available for traffic distribution groups:
+ [AssociateTrafficDistributionGroupUser](https://docs.aws.amazon.com/connect/latest/APIReference/API_AssociateTrafficDistributionGroupUser.html)
+ [CreateTrafficDistributionGroup](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateTrafficDistributionGroup.html)
+ [DeleteTrafficDistributionGroup](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteTrafficDistributionGroup.html)
+ [DescribeTrafficDistributionGroup](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeTrafficDistributionGroup.html)
+ [DisassociateTrafficDistributionGroupUser](https://docs.aws.amazon.com/connect/latest/APIReference/API_DisassociateTrafficDistributionGroupUser.html)
+ [GetTrafficDistribution](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetTrafficDistribution.html)
+ [ListTrafficDistributionGroups](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListTrafficDistributionGroups.html)
+ [ListTrafficDistributionGroupUsers](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListTrafficDistributionGroupUsers.html)
+ [UpdateTrafficDistribution](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateTrafficDistribution.html)

To create a CloudFormation template for traffic distribution groups, see the following topic:
+ [AWS::Connect::TrafficDistributionGroup](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-trafficdistributiongroup.html)

For more information about traffic distribution groups, see [Set up Connect Customer Global Resiliency](https://docs.aws.amazon.com/connect/latest/adminguide/setup-connect-global-resiliency.html) in the *Connect Customer Administrator Guide*.

<!-- END AWS SOURCE PAGE 0034 -->

<!-- BEGIN AWS SOURCE PAGE 0035 -->
<!-- Navigation title: Use cases actions -->
<!-- Navigation path: 3.27 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/use-cases-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/use-cases-api.md -->
<!-- Raw bytes: 398 -->
<!-- Raw SHA-256: 183290d9ea43ca563c9547f73f553760b0aec169b8dc874928924872de5b2bb3 -->



# Use cases actions
<a name="use-cases-api"></a>

The following API actions are available for use cases:
+ [CreateUseCase](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateUseCase.html)
+ [DeleteUseCase](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteUseCase.html)
+ [ListUseCases](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListUseCases.html)

<!-- END AWS SOURCE PAGE 0035 -->

<!-- BEGIN AWS SOURCE PAGE 0036 -->
<!-- Navigation title: User management actions -->
<!-- Navigation path: 3.28 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/users-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/users-api.md -->
<!-- Raw bytes: 2017 -->
<!-- Raw SHA-256: b0e6d3b29c1463c199e26f15d5cf6118f4bece149353d803d984bd3162170e98 -->



# User management actions
<a name="users-api"></a>

The following API actions are available for user management:
+ [AssociateUserProficiencies](https://docs.aws.amazon.com/connect/latest/APIReference/API_AssociateUserProficiencies.html)
+ [CreateUser](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateUser.html)
+ [DeleteUser](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteUser.html)
+ [DescribeUser](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeUser.html)
+ [DisassociateUserProficiencies](https://docs.aws.amazon.com/connect/latest/APIReference/API_DisassociateUserProficiencies.html)
+ [ListUsers](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListUsers.html)
+ [ListUserProficiencies](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListUserProficiencies.html)
+ [PutUserStatus](https://docs.aws.amazon.com/connect/latest/APIReference/API_PutUserStatus.html)
+ [SearchUsers](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchUsers.html)
+ [UpdateUserConfig](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateUserConfig.html)
+ [UpdateUserIdentityInfo](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateUserIdentityInfo.html)
+ [UpdateUserPhoneConfig](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateUserPhoneConfig.html)
+ [UpdateUserRoutingProfile](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateUserRoutingProfile.html)
+ [UpdateUserSecurityProfiles](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateUserSecurityProfiles.html)

To create a CloudFormation template for users, see the following topic:
+ [AWS::Connect::User](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-user.html)

For more information about managing users, see [Manage users in Connect Customer](https://docs.aws.amazon.com/connect/latest/adminguide/manage-users.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0036 -->

<!-- BEGIN AWS SOURCE PAGE 0037 -->
<!-- Navigation title: View actions -->
<!-- Navigation path: 3.29 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/view-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/view-api.md -->
<!-- Raw bytes: 1998 -->
<!-- Raw SHA-256: c855be3462b4ea0ee35a8ca57a73919f6489e3cd163e0a55a211f9e7e2c9cae6 -->



# View actions
<a name="view-api"></a>

The following API actions are available for views:
+ [CreateView](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateView.html)
+ [CreateViewVersion](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateViewVersion.html)
+ [DeleteView](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteView.html)
+ [DeleteViewVersion](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteViewVersion.html)
+ [DescribeView](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeView.html)
+ [ListViews](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListViews.html)
+ [ListViewVersions](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListViewVersions.html)
+ [UpdateViewContent](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateViewContent.html)
+ [UpdateViewMetadata](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateViewMetadata.html)
+ [View](https://docs.aws.amazon.com/connect/latest/APIReference/API_View.html)
+ [ViewContent](https://docs.aws.amazon.com/connect/latest/APIReference/API_ViewContent.html)
+ [ViewInputContent](https://docs.aws.amazon.com/connect/latest/APIReference/API_ViewInputContent.html)
+ [ViewSummary](https://docs.aws.amazon.com/connect/latest/APIReference/API_ViewSummary.html)
+ [ViewVersionSummary](https://docs.aws.amazon.com/connect/latest/APIReference/API_ViewVersionSummary.html)

To create a CloudFormation template for views, see the following topics:
+ [AWS::Connect::View](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-view.html)
+ [AWS::Connect::ViewVersion](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-connect-viewversion.html)

For more information about views, see the following topic in the *Connect Customer Administrator Guide*:
+ [View resource](https://docs.aws.amazon.com/connect/latest/adminguide/view-resources-sg.html)

<!-- END AWS SOURCE PAGE 0037 -->

<!-- BEGIN AWS SOURCE PAGE 0038 -->
<!-- Navigation title: Vocabulary actions -->
<!-- Navigation path: 3.30 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/vocabularies-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/vocabularies-api.md -->
<!-- Raw bytes: 988 -->
<!-- Raw SHA-256: cb671b2c9faea8050181587aedd56cc1ae0aa8fda932143b384ebc8add5bd0c7 -->



# Vocabulary actions
<a name="vocabularies-api"></a>

The following API actions are available for vocabularies:
+ [AssociateDefaultVocabulary](https://docs.aws.amazon.com/connect/latest/APIReference/API_AssociateDefaultVocabulary.html)
+ [CreateVocabulary](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateVocabulary.html)
+ [DeleteVocabulary](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteVocabulary.html)
+ [DescribeVocabulary](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeVocabulary.html)
+ [ListDefaultVocabularies](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListDefaultVocabularies.html)
+ [SearchVocabularies](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchVocabularies.html)

For more information about custom vocabularies, see [Add custom vocabularies](https://docs.aws.amazon.com/connect/latest/adminguide/add-custom-vocabulary.html) in the *Connect Customer Administrator Guide*. 

<!-- END AWS SOURCE PAGE 0038 -->

<!-- BEGIN AWS SOURCE PAGE 0039 -->
<!-- Navigation title: Voice actions -->
<!-- Navigation path: 3.31 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/voice-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/voice-api.md -->
<!-- Raw bytes: 1011 -->
<!-- Raw SHA-256: 7e13000354eacd3f03b52d6ba015154b833167fb47bb978bf9fddb50617edaa5 -->



# Voice actions
<a name="voice-api"></a>

The following API actions are available for voice:
+ [ResumeContactRecording](https://docs.aws.amazon.com/connect/latest/APIReference/API_ResumeContactRecording.html)
+ [StartContactRecording](https://docs.aws.amazon.com/connect/latest/APIReference/API_StartContactRecording.html)
+ [StartOutboundVoiceContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_StartOutboundVoiceContact.html)
+ [StopContactRecording](https://docs.aws.amazon.com/connect/latest/APIReference/API_StopContactRecording.html)
+ [SuspendContactRecording](https://docs.aws.amazon.com/connect/latest/APIReference/API_SuspendContactRecording.html)

For more information, see the following topics in the *Connect Customer Administrator Guide*: 
+ [Monitor live conversations](https://docs.aws.amazon.com/connect/latest/adminguide/monitor-conversations.html) 
+ [Review recorded conversations](https://docs.aws.amazon.com/connect/latest/adminguide/review-recorded-conversations.html) 

<!-- END AWS SOURCE PAGE 0039 -->

<!-- BEGIN AWS SOURCE PAGE 0040 -->
<!-- Navigation title: Workspace actions -->
<!-- Navigation path: 3.32 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/workspaces-api.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/workspaces-api.md -->
<!-- Raw bytes: 2282 -->
<!-- Raw SHA-256: 41ac5f4afd6460a6ae8630e6163eeb86802b6bae21783e65949b75c8a09eec9a -->



# Workspace actions
<a name="workspaces-api"></a>

The following API actions are available for workspaces:
+ [AssociateWorkspace](https://docs.aws.amazon.com/connect/latest/APIReference/API_AssociateWorkspace.html)
+ [CreateWorkspace](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateWorkspace.html)
+ [CreateWorkspacePage](https://docs.aws.amazon.com/connect/latest/APIReference/API_CreateWorkspacePage.html)
+ [DeleteWorkspace](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteWorkspace.html)
+ [DeleteWorkspaceMedia](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteWorkspaceMedia.html)
+ [DeleteWorkspacePage](https://docs.aws.amazon.com/connect/latest/APIReference/API_DeleteWorkspacePage.html)
+ [DescribeWorkspace](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeWorkspace.html)
+ [DisassociateWorkspace](https://docs.aws.amazon.com/connect/latest/APIReference/API_DisassociateWorkspace.html)
+ [ImportWorkspaceMedia](https://docs.aws.amazon.com/connect/latest/APIReference/API_ImportWorkspaceMedia.html)
+ [ListWorkspaceMedia](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListWorkspaceMedia.html)
+ [ListWorkspacePages](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListWorkspacePages.html)
+ [ListWorkspaces](https://docs.aws.amazon.com/connect/latest/APIReference/API_ListWorkspaces.html)
+ [SearchWorkspaceAssociations](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchWorkspaceAssociations.html)
+ [SearchWorkspaces](https://docs.aws.amazon.com/connect/latest/APIReference/API_SearchWorkspaces.html)
+ [UpdateWorkspaceMetadata](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateWorkspaceMetadata.html)
+ [UpdateWorkspacePage](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateWorkspacePage.html)
+ [UpdateWorkspaceTheme](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateWorkspaceTheme.html)
+ [UpdateWorkspaceVisibility](https://docs.aws.amazon.com/connect/latest/APIReference/API_UpdateWorkspaceVisibility.html)

For more information about workspaces, see [Workspaces](https://docs.aws.amazon.com/connect/latest/adminguide/amazon-connect-workspaces.html) in the *Connect Customer Administrator Guide*.

<!-- END AWS SOURCE PAGE 0040 -->

<!-- BEGIN AWS SOURCE PAGE 0041 -->
<!-- Navigation title: Flow language -->
<!-- Navigation path: 4 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-language.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-language.md -->
<!-- Raw bytes: 591 -->
<!-- Raw SHA-256: 20c8b085aa140d9f19ca795e642070b9d5c7356ec5b6d9da3a9129c474dd8689 -->



# Connect Customer Flow language
<a name="flow-language"></a>

This section describes the Connect Customer Flow language and how to use it. The Flow language is a JSON-based representation of a series of flow actions, and the criteria for moving between them.

We've provided you with the Flow language so you can: 
+ Efficiently update flows that you're migrating from one instance to another.
+ Write flows rather than drag blocks onto the flow designer.

**Topics**
+ [Concepts](flow-language-concepts.md)
+ [Example flow](flow-language-example.md)
+ [Actions](flow-language-actions.md)

<!-- END AWS SOURCE PAGE 0041 -->

<!-- BEGIN AWS SOURCE PAGE 0042 -->
<!-- Navigation title: Concepts -->
<!-- Navigation path: 4.1 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-language-concepts.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-language-concepts.md -->
<!-- Raw bytes: 1968 -->
<!-- Raw SHA-256: 1f02cb70c545a3c2aa2f783d27fb95f1b6dd66efb5952e33b82f1877a3f62334 -->



# Connect Customer Flow language concepts
<a name="flow-language-concepts"></a>

The following terms are used in the Flow language.

## Contact
<a name="flow-language-concepts-contact"></a>

Flows can be run in context of a contact. In this case, they are referred to as *flows*.

## Participant
<a name="flow-language-concepts-participant"></a>

Flows can additionally be run in a participant context. This allows participant actions—such as playing prompts or getting customer input—to be run. Certain types of flows, such as "No participants remaining" disconnect flows and Workitem flows, don't have a participant associated.

## Action types
<a name="flow-language-concepts-action-types"></a>

Flow actions have the following implicit types associated with them. A type determines when an action is attempted. 
+ [Contact actions in the Connect Customer Flow language](contact-actions.md). These actions are attempted only when the flow is run in context of a contact. They generally result in contact data being manipulated in some way.
+ [Flow control actions in the Connect Customer Flow language](flow-control-actions.md). These actions are used only to determine the path through a flow. They have no side effects. Certain data may not be available. For example, contact data isn't available if the action is determining its path based on contact data. These actions generally work in every circumstance.
+ [Interactions in the Connect Customer Flow language](interactions.md). These actions have side effects, but don't require a contact or a participant. Interactions include actions such as invoking an AWS Lambda function. They generally work in every circumstance. 
+ [Participant actions in the Connect Customer Flow language](participant-actions.md). These actions are attempted only when the flow is run in context of a participant. They generally result in an action that the participant experiences, such as playing a prompt or disconnecting.

<!-- END AWS SOURCE PAGE 0042 -->

<!-- BEGIN AWS SOURCE PAGE 0043 -->
<!-- Navigation title: Example flow -->
<!-- Navigation path: 4.2 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-language-example.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-language-example.md -->
<!-- Raw bytes: 2727 -->
<!-- Raw SHA-256: 22130a64360b9074b3e859ae0a852486630bab3c9c6ffcaf4b60cc3185638805 -->



# Example flow in Connect Customer Flow language
<a name="flow-language-example"></a>

The following example shows a JSON string that represents the content of the flow. It shows a simple flow that plays a prompt using static text and disconnects. 

To learn how to get block identifiers, we recommend creating a new flow in Connect Customer console, and then calling the [DescribeContactFlow](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeContactFlow.html) API for it.

```
{
    "Version": "2019-10-30",  //A string representing the version of the Flow. Currently the only supported version is 2019-10-30.
    
    "StartAction": "12345678-1234-1234-1234-123456789012", //A string representing the first Action to run when the flow starts running. 
                                                          //In this case, it's the identifier of the Play prompt block. 
                                                         //The value of this field must match the Identifier of an Action in the Actions list.
    "Metadata": { //An object that may be filled in with data as desired.
        "EntryPointPosition": { 
            "x": 88,
            "y": 100
        },
        "ActionMetadata": {
            "12345678-1234-1234-1234-123456789012": {//The identifier of the Play prompt block.
                "Position": {
                    "x": 270,
                    "y": 98
                }
            },
            "abcdef-abcd-abcd-abcd-abcdefghijkl": {//The identifier of the Disconnect/hang up block.
                "Position": {
                    "x": 545,
                    "y": 92
                }
            }

        }
    },
    "Actions": [  //A list of individual Action objects. These Actions are the definition of the Flow's behavior and are detailed below. 
                  //A single Flow may have no more than 250 Actions defined.
        {
            "Identifier": "12345678-1234-1234-1234-123456789012", //The identifier of the Play prompt block.
            "Type": "MessageParticipant",  //This is the flow action.
            "Transitions": {
                "NextAction": "abcdef-abcd-abcd-abcd-abcdefghijkl", //The identifier of the Disconnect/hang up block.
                "Errors": [],
                "Conditions": []
            },
            "Parameters": { 
                "Text": "Thanks for calling the sample flow!"                    
            }
        },
        {
            "Identifier": "abcdef-abcd-abcd-abcd-abcdefghijkl",  //The identifier of the Disconnect/hang up block.
            "Type": "DisconnectParticipant",  //This is the flow action.
            "Transitions": {},
            "Parameters": {}
        }
    ]
}
```

<!-- END AWS SOURCE PAGE 0043 -->

<!-- BEGIN AWS SOURCE PAGE 0044 -->
<!-- Navigation title: Actions -->
<!-- Navigation path: 4.3 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-language-actions.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-language-actions.md -->
<!-- Raw bytes: 6607 -->
<!-- Raw SHA-256: 85c3b3a40882ef6b6a554009531572c8869beab7bcf42ad38941c691c5364d21 -->



# Actions in the Connect Customer Flow Language
<a name="flow-language-actions"></a>

An Action is a single step of a flow's run. This topic describes the fields that must be defined.

## Identifier
<a name="flow-language-actions-identifier"></a>

A string that must be unique among all Actions within the same Flow. This Identifier can be up to 50 characters long, and can include any characters (including unicode and spaces). They can be opaque or user-friendly.

**Important**  
The following characters are not allowed in the Identifier field: (% : ( \\ / ) = $ , ; [ ] { })
The following strings are not allowed in the Identifier field: \_\_proto\_\_, constructor, \_\_defineGetter\_\_, \_\_defineSetter\_\_, toString, hasOwnProperty, isPrototypeOf, propertyIsEnumerable, toLocaleString, and valueOf. 

## Type
<a name="flow-language-actions-type"></a>

A string that identifies the type of action being performed for a particular step of the Flow. This type must be one of a list of allowable Types, which are covered later.

## Parameters
<a name="flow-language-actions-parameters"></a>

An object that defines the customizable behavior of a particular Action block. Each Action has its own format of this Parameters object, which is detailed in the individual Actions definition.

The Parameters object defines customizable behavior for the Action. For example, it defines which Attributes to set or which AWS Lambda function to run. The format differs for each Action type. To find the specific format of a specific Action's Parameter object, see the individual Action's definition below.

## Transitions
<a name="flow-language-actions-transitions"></a>

An object that defines the behavior for choosing the next Action after the current Action completes. Certain Actions terminate, meaning that they finish running the flow when they're run. This is because Transitions must be defined as an empty object.

The Transitions object defines how to proceed to the next Action during flow runtime. This object must have the following fields specified:

### NextAction
<a name="flow-language-actions-transitions-nextaction"></a>

NextAction is a string that contains the Identifier of the Action that should be run after this Action, if no error or condition is preferentially chosen.

### Errors
<a name="flow-language-actions-transitions-errors"></a>

Errors is a list of error objects. Each error object contains a type or category of error (ErrorType), and the Identifier of the Action that should be run subsequently when that error occurs (NextAction). 

Each individual Action supports specific Errors. These are detailed in the Action's definition.

### Conditions
<a name="flow-language-actions-transitions-conditions"></a>

Conditions are an ordered list that defines a series of checks to evaluate against the Action's result. This result changes per Action and can also change based on Parameters - examples of these are "the number of contacts in queue" for the CheckMetricData Action if the MetricType parameter refers to the NumberOfContactsInQueue, and "the value of the attribute" for the Compare Action. Conditions are evaluated in order, and the first Condition that evaluates to true will result in it being chosen as the Transition to occur, making that Condition's Target the next Action run. The Conditions object is explained in more detail below.

A Condition is a definition of how to evaluate an Action's result, and may evaluate to true or false. The Conditions object on the flow contains an ordered list of objects. Each object contains a NextAction (the Identifier of the Action to be invoked if the Condition evaluates to be true) and the Condition to evaluate:
+ NextAction: A string that contains the Identifier of the Action that should be run after this Action if this Condition is the first condition to evaluate to true.
+ Condition: An object that defines the evaluation logic.

#### The Condition object
<a name="flow-language-actions-transitions-condition-object"></a>

The Condition object must contain the following fields:
+ **Operator**: A string that indicates which comparison operator that is applied to the Operands. The list of allowed Operators and a description of their logic is defined in the following table.
+ **Operands**: A list of operands to which the Operator is applied. Depending on the Operator, these Operands may be strings or they may be Condition objects. The specific Operator defines which type of Operand is expected, along with the number of Operands expected (some Operators will require only one Operand, some will support a list of up to ten Operands). Conditions may be nested no more than five Conditions deep, and a single Condition may not contain more than 50 sub-Conditions, regardless of how deeply nested they are.

## List of Operators
<a name="flow-language-actions-operators"></a>


| Operator | Description | Operand type | Operand count | 
| --- | --- | --- | --- | 
| Equals | Returns **true** if the string specified exactly equals the result. | String | One | 
| TextStartsWith | Returns **true** if the result, interpreted as text, begins with the specified string. | String | One | 
| TextEndsWith | Returns **true** if the result, interpreted as text, ends with the specified string. | String | One | 
| TextContains | Returns **true** if the result, interpreted as text, contains the specified string at least once. | String | One | 
| NumberGreaterThan | Returns **true** if the result, interpreted as a numeric value, is larger than the specified string. If either the result or the specified string are not numeric, returns **false**. | String | One | 
| NumberGreaterOrEqualTo | Returns **true** if the result, interpreted as a numeric value, is larger than or equal to the specified string. If either the result or the specified string are not numeric, returns **false**. | String | One | 
| NumberLessThan | Returns **true** if the result, interpreted as a numeric value, is smaller than the specified string. If either the result or the specified string are not numeric, returns **false**. | String | One | 
| NumberLessOrEqualTo | Returns **true** if the result, interpreted as a numeric value, is smaller than or equal to the specified string. If either the result or the specified string are not numeric, returns **false**. | String | One | 

### Example Condition
<a name="flow-language-actions-example-condition"></a>

Following is an example of a condition that returns true if the result starts with "ABC":

```
{
    "Operator": "TextStartsWith",
    "Operands": [
        "ABC"
    ]
}
```

<!-- END AWS SOURCE PAGE 0044 -->

<!-- BEGIN AWS SOURCE PAGE 0045 -->
<!-- Navigation title: Parameter restrictions -->
<!-- Navigation path: 4.3.1 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-language-actions-parameter-restrictions.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-language-actions-parameter-restrictions.md -->
<!-- Raw bytes: 773 -->
<!-- Raw SHA-256: 21dcf1cf6b8ea1722ae0b8beb5297305faf35abe3e27b2599fdeb3834abb6d94 -->



# Parameter restrictions for actions in the Connect Customer Flow language
<a name="flow-language-actions-parameter-restrictions"></a>

There are several restrictions on parameters. Here's what they mean:
+ Must be defined statically. This means that JSONPath cannot be used at all in this value.
+ Must be defined statically or as a single valid JSONPath identifier. 

  If JSONPath is used, it must be the entirety of the value; you can't specify an input of "My name is $.Name". Further, the JSONPath must be valid - $.Attributes.stuff is okay, $.BadValue is not okay because there's no "BadValue" path on the object used by flows.
+ May be defined statically or dynamically. Anything goes. A value of "My name is $.Name" is fine here, as well as a fully static value.

<!-- END AWS SOURCE PAGE 0045 -->

<!-- BEGIN AWS SOURCE PAGE 0046 -->
<!-- Navigation title: Contact actions -->
<!-- Navigation path: 4.3.2 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions.md -->
<!-- Raw bytes: 2062 -->
<!-- Raw SHA-256: b755b542e3d08665fab96ee08fc0dc8c08c5aba8406117eeaaf73da27ad6c21e -->



# Contact actions in the Connect Customer Flow language
<a name="contact-actions"></a>

Contact actions are attempted only for flows that run in context of a contact. They generally result in contact data being manipulated in some way.

**Topics**
+ [CompleteOutboundCall](contact-actions-completeoutboundcall.md)
+ [CreateCase](createcase.md)
+ [CreateTask](createtask.md)
+ [CreateWisdomSession](createwisdomsession.md)
+ [DequeueContactAndTransferToQueue](contact-actions-dequeuecontactandtransfertoqueue.md)
+ [EndFlowModuleExecution](endflowmoduleexecution.md)
+ [GetCase](getcase.md)
+ [InvokeFlowModule](flow-language-actions-invoke-flow-module.md)
+ [StartOutboundChatContact](contact-actions-startoutboundchatcontact.md)
+ [TagContact](contact-actions-tagcontact.md)
+ [TransferContactToAgent](contact-actions-transfercontacttoagent.md)
+ [TransferContactToQueue](contact-actions-transfercontacttoqueue.md)
+ [UnTagContact](contact-actions-untagcontact.md)
+ [UpdateCase](updatecase.md)
+ [UpdateContactAttributes](contact-actions-updatecontactattributes.md)
+ [UpdateContactCallbackNumber](contact-actions-updatecontactcallbacknumber.md)
+ [UpdateContactData](contact-actions-updatecontactdata.md)
+ [UpdateContactEventHooks](contact-actions-updatecontacteventhooks.md)
+ [UpdateContactMediaProcessing](contact-actions-updatecontactmediaprocessing.md)
+ [UpdateContactMediaStreamingBehavior](contact-actions-updatecontactmediastreamingbehavior.md)
+ [UpdateContactRecordingAndAnalyticsBehavior](contact-actions-updatecontactrecordingandanalyticsbehavior.md)
+ [UpdateContactRecordingBehavior](contact-actions-updatecontactrecordingbehavior.md)
+ [ResumeContact](contact-actions-updatecontactresumecontact.md)
+ [UpdateContactRoutingBehavior](contact-actions-updatecontactroutingbehavior.md)
+ [UpdateContactTargetQueue](contact-actions-updatecontacttargetqueue.md)
+ [UpdateContactTextToSpeechVoice](contact-actions-updatecontacttexttospeechvoice.md)
+ [UpdatePreviousContactParticipantState](contact-actions-updatepreviouscontactparticipantstate.md)

<!-- END AWS SOURCE PAGE 0046 -->

<!-- BEGIN AWS SOURCE PAGE 0047 -->
<!-- Navigation title: CompleteOutboundCall -->
<!-- Navigation path: 4.3.2.1 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-completeoutboundcall.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-completeoutboundcall.md -->
<!-- Raw bytes: 2090 -->
<!-- Raw SHA-256: c2bfe25772fd5de80f8814a58711e689e6ec93e2659d291d5131489d9d0f6c19 -->



# CompleteOutboundCall
<a name="contact-actions-completeoutboundcall"></a>

When a flow is run before an outbound call is made as part of an outbound contact, this action calls the outbound destination. If this action is not used, the first participant action implicitly completes the outbound call. 

## Parameter object
<a name="completeoutboundcall-parameter"></a>

```
""CallerId": { Optional, an override of the caller ID to present when calling. Is ignored when using VoiceConnectors
  "Number": The caller ID number to present when calling. Can either be fully static or a single valid JSONPath identifier
}
"VoiceConnector": { Optional, Configuration of the voice connector 
   "VoiceConnectorType": Only support "ChimeConnector". Must be defined statically.
   "VoiceConnectorArn": The ARN of the Voice Connector. Can be set statically or dynamically.
   "FromUser": The user who makes the call. Can be set statically or dynamically.
   "ToUser": The user who receives the call. Can be set statically or dynamically.
   "UserToUserInformation": Optional, SIP user-to-user information. Can be set statically or dynamically.
}
"ConnectionTimeLimitSeconds": Optional, Only used for Voice Connector use case. An integer between 1 and 600 
                                                         (inclusive) representing the number of seconds 
                                                        to wait for the voice connector to answer before 
                                                        canceling the call. Can be set statically or dynamically.
```

## Results and conditions
<a name="completeoutboundcall-results"></a>

None.

## Errors
<a name="completeoutboundcall-errors"></a>

None.

## Restrictions
<a name="completeoutboundcall-restrictions"></a>

This action can be used only when the contact is in the process of making an outbound call, but has not yet called the outbound number. 

## Corresponding block in the UI
<a name="completeoutboundcall-ui"></a>

[Call phone number](https://docs.aws.amazon.com/connect/latest/adminguide/call-phone-number.html) 

<!-- END AWS SOURCE PAGE 0047 -->

<!-- BEGIN AWS SOURCE PAGE 0048 -->
<!-- Navigation title: CreateCase -->
<!-- Navigation path: 4.3.2.2 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/createcase.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/createcase.md -->
<!-- Raw bytes: 1680 -->
<!-- Raw SHA-256: 9ac63492cf085ba502b662cc14ac3e4804dac4eaa2e8769a46aae66e3acc938d -->



# CreateCase
<a name="createcase"></a>

Creates a new case using an existing case template. Templates come with predefined fields, some of which are required and will appear in a side panel when you start. You can review and fill in the required fields, and optionally update any other available fields based on your needs. These fields are set up in your instance ahead of time. You can also choose to link a contact to the new case if needed.

## Parameter object
<a name="createcase-parameter"></a>

```
"Parameters": {
        "LinkContactToCase": "true" or "false", If set to true, cases will open automatically when the agent accepts the contact.
        "CaseTemplateId": A templateId aligned with the existing case templateName
        "CaseRequestFields": An optional map of case fields to be set. Keys should be fields from Cases domain. Values can be static or dynamic.
}
```

## Results and conditions
<a name="createcase-results"></a>

None.

## Errors
<a name="createcase-errors"></a>
+ ContactNotLinked - If you specify to link the contact to case, then this error branch will appear. It might be that the contact was not linked after the case is retrieved (partial success/partial failure). If this happens, then the flow will follow this branch.
+ NoMatchingError - An error was encountered while trying to find the case. This may be due to a system error or how CreateCase is configured.

## Restrictions
<a name="createcase-restrictions"></a>

None. This can be used in any type of flow and any channel.

## Corresponding block in the UI
<a name="createcase-ui"></a>

[Flow block: Cases](https://docs.aws.amazon.com/connect/latest/adminguide/cases-block.html)

<!-- END AWS SOURCE PAGE 0048 -->

<!-- BEGIN AWS SOURCE PAGE 0049 -->
<!-- Navigation title: CreateTask -->
<!-- Navigation path: 4.3.2.3 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/createtask.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/createtask.md -->
<!-- Raw bytes: 1877 -->
<!-- Raw SHA-256: 46913c4a989b1b4fe2081d81f41b85f833a3c72c3e0fa5c768270b3a8c596a3d -->



# CreateTask
<a name="createtask"></a>

Creates a new task to run an assigned flow.

## Parameter object
<a name="createtask-parameter"></a>

```
"Parameters": 
{
        "ContactFlowId": A flow ID or flow ARN. *Must be fully static or a single valid JSONPath identifier*,
        "Attributes": [Optional] { an Object that holds the attributes to be set. 
          "Key": "Value" Both the key and value may be defined statically or dynamically.
        },
        "Name": Name of the task that needs to be created. This is a string.,
        "Description": [Optional] Description of the task that needs to be created. This is a string.,
        "References": [Optional] { an Object that holds the references to be set. 
          "Type": "Value" Both the key and value may be defined statically or dynamically.
        },
        "DelaySeconds": [Optional] Time in seconds after which the task should be created. This is used to schedule the task by the agent. 
        The integer value between 1 and 518400 (6 days). If ScheduledTime is specified, this parameter may not be specified.
        "ScheduledTime": [Optional] The date and time at which the task should be created. If DelaySeconds is specified, this parameter may not be specified.
        "TaskTemplateId": [Optional] ID of the task template that will be used to create the task. This must be defined statically.
      }
}
```

## Results and conditions
<a name="createtask-results"></a>

None. No conditions are supported.

## Errors
<a name="createtask-errors"></a>

NoMatchingError - if no other Error matches.

## Restrictions
<a name="createtask-restrictions"></a>

This action is supported on all channels and in all contact flow types.

## Corresponding block in the UI
<a name="createtask-ui"></a>

[Flow block: Create task](https://docs.aws.amazon.com/connect/latest/adminguide/create-task-block.html)

<!-- END AWS SOURCE PAGE 0049 -->

<!-- BEGIN AWS SOURCE PAGE 0050 -->
<!-- Navigation title: CreateWisdomSession -->
<!-- Navigation path: 4.3.2.4 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/createwisdomsession.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/createwisdomsession.md -->
<!-- Raw bytes: 920 -->
<!-- Raw SHA-256: fa9b95f787e1a11b5c42d8db0ee7555ccea9a96b41c08aeb31ab928d283964f9 -->



# CreateWisdomSession
<a name="createwisdomsession"></a>

Associates a Wisdom domain to a contact that is being executed in a Flow to enable real-time recommendations on the current contact.

## Parameter object
<a name="createwisdomsession-parameter"></a>

```
{
    "WisdomAssistantArn":  ARN for the Wisdom Assistant. May be specified statically or dynamically.
}
```

## Results and conditions
<a name="createwisdomsession-results"></a>

None. No conditions are supported.

## Errors
<a name="createwisdomsession-errors"></a>

NoMatchingError - if no other Error matches.

## Restrictions
<a name="createwisdomsession-restrictions"></a>

This action is only supported on the voice channel. This action can be used in all contact flow types.

## Corresponding block in the UI
<a name="createwisdomsession-ui"></a>

[Flow block: Amazon Q in Connect](https://docs.aws.amazon.com/connect/latest/adminguide/wisdom.html)

<!-- END AWS SOURCE PAGE 0050 -->

<!-- BEGIN AWS SOURCE PAGE 0051 -->
<!-- Navigation title: DequeueContactAndTransferToQueue -->
<!-- Navigation path: 4.3.2.5 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-dequeuecontactandtransfertoqueue.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-dequeuecontactandtransfertoqueue.md -->
<!-- Raw bytes: 1788 -->
<!-- Raw SHA-256: 2efa2b108bc833fb86081e635810d6bbb46d352201d5a833006d4cf6841f0d99 -->



# DequeueContactAndTransferToQueue
<a name="contact-actions-dequeuecontactandtransfertoqueue"></a>

This action is a combination of a "Dequeue" action and a "TransferContactToQueue" action. This means that a contact in a queue is removed from the queue, a new contact segment is created with the existing contact as its previous contact, and the new contact is placed into the specified queue (referred to as "Queue-to-queue transfer"). If this contact has not been queued, is actively being joined to an agent, or has been routed to an agent, this action fails. 

## Parameter object
<a name="dequeuecontactandtransfertoqueue-parameter"></a>

```
{
    "QueueId": [Optional] A queue ID or queue ARN. If AgentId is specified, this may not be specified. Must be either fully statically defined or a single, valid JSONPath identifier.
    "AgentId": [Optional] An agent ID or agent ARN, representing an agent queue. If QueueId is specified, this may not be specified. Must be either fully statically defined or a single, valid JSONPath identifier.
}
```

## Results and conditions
<a name="dequeuecontactandtransfertoqueue-results"></a>

None.

## Errors
<a name="dequeuecontactandtransfertoqueue-errors"></a>
+ QueueAtCapacity - if the destination queue is at capacity and the contact cannot be queued within it.
+ NoMatchingError - if no other Error matches.

## Restrictions
<a name="dequeuecontactandtransfertoqueue-restrictions"></a>

This action is only supported in the customer queue flow. It is not supported in any other type of flow. 

## Corresponding block in the UI
<a name="dequeuecontactandtransfertoqueue-ui"></a>

Maps to [Transfer to queue](https://docs.aws.amazon.com/connect/latest/adminguide/transfer-to-queue.html) block but only when used in a Customer queue flow.

<!-- END AWS SOURCE PAGE 0051 -->

<!-- BEGIN AWS SOURCE PAGE 0052 -->
<!-- Navigation title: EndFlowModuleExecution -->
<!-- Navigation path: 4.3.2.6 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/endflowmoduleexecution.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/endflowmoduleexecution.md -->
<!-- Raw bytes: 630 -->
<!-- Raw SHA-256: a0399a3a09514e4de5b4e919075ffafebd89ebdd1a392e410bf426be5358b988 -->



# EndFlowModuleExecution
<a name="endflowmoduleexecution"></a>

Ends the current module execution without disconnecting the contact.

## Parameter object
<a name="endflowmoduleexecution-parameter"></a>

```
{
                
}
```

## Results and conditions
<a name="endflowmoduleexecution-results"></a>

None. No conditions are supported.

## Errors
<a name="endflowmoduleexecution-errors"></a>

None

## Restrictions
<a name="endflowmoduleexecution-restrictions"></a>

This action is available only in flow modules.

## Corresponding block in the UI
<a name="endflowmoduleexecution-ui"></a>

Return Block (not yet documented)

<!-- END AWS SOURCE PAGE 0052 -->

<!-- BEGIN AWS SOURCE PAGE 0053 -->
<!-- Navigation title: GetCase -->
<!-- Navigation path: 4.3.2.7 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/getcase.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/getcase.md -->
<!-- Raw bytes: 1764 -->
<!-- Raw SHA-256: 27082ed5ba061d45fa706bac65605a15ed640abc658099161a938480d70e949c -->



# GetCase
<a name="getcase"></a>

Searches all existing cases with the provided customer ID. Add request fields to filter by case fields. Specify the case fields to be returned in the response to persist in the context.

## Parameter object
<a name="getcase-parameter"></a>

```
{
    "LinkContactToCase": "true" or "false", If set to true, cases will open automatically when the agent accepts the contact.
   "GetLastUpdatedCase": "true" or "false", You can specify to get only the last updated case for any search criteria. 
    "CustomerId": "Customer's Id", Search all cases for this customer Id.
    "CaseRequestFields": An optional map of cases request fields. Keys should be fields from Cases domain. Values can be static or dynamic.
    "CaseResponseFields": [ ] An optional list of field names that should be persisted in the case namespace.
}
```

## Results and conditions
<a name="getcase-results"></a>

None.

## Errors
<a name="getcase-errors"></a>
+ NoMatchingError - An error was encountered while trying to find the case. This may be due to a system error or how Get case is configured.
+ ContactNotLinked - If you specify to link the contact to case, then this error branch will appear. It might be that the contact was not linked after the case is retrieved (partial success/partial failure). If this happens, then the flow will follow this branch.
+ MultipleFound - Multiple cases are found with the search criteria.
+ NoneFound - No cases are found with the search criteria.

## Restrictions
<a name="getcase-restrictions"></a>

None. This can be used in any type of flow and any channel.

## Corresponding block in the UI
<a name="getcase-ui"></a>

[Flow block: Cases](https://docs.aws.amazon.com/connect/latest/adminguide/cases-block.html)

<!-- END AWS SOURCE PAGE 0053 -->

<!-- BEGIN AWS SOURCE PAGE 0054 -->
<!-- Navigation title: InvokeFlowModule -->
<!-- Navigation path: 4.3.2.8 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-language-actions-invoke-flow-module.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-language-actions-invoke-flow-module.md -->
<!-- Raw bytes: 1166 -->
<!-- Raw SHA-256: 5f423679d6224e5973cc120eb3f21da542021b894e2183884504f2c3bfc7168a -->



# InvokeFlowModule
<a name="flow-language-actions-invoke-flow-module"></a>

Invokes a flow module. *Flow modules* are reusable sections of a flow. You use them to extract repeatable logic across your flows, and create common functions. For more information about flow modules, see [Flow modules for reusable functions](https://docs.aws.amazon.com/connect/latest/adminguide/contact-flow-modules.html), in the *Connect Customer Administrator Guide*. 

## Parameter object
<a name="invoke-flow-module-parameter-object"></a>

```
{
    "FlowModuleId": The flow module ID or flow module ARN to be invoked. May be defined statically or dynamically.
}
```

## Results and conditions
<a name="invoke-flow-module-results-conditions"></a>

None.

## Errors
<a name="invoke-flow-module-errors"></a>

`NoMatchingError` if no other Error matches.

## Restrictions
<a name="invoke-flow-module-restrictions"></a>

This action is supported by all channels and only supports Inbound flow types.

## Corresponding block in the UI
<a name="invoke-flow-module-ui-block"></a>

[Flow block: Invoke module](https://docs.aws.amazon.com/connect/latest/adminguide/invoke-module-block.html).

<!-- END AWS SOURCE PAGE 0054 -->

<!-- BEGIN AWS SOURCE PAGE 0055 -->
<!-- Navigation title: StartOutboundChatContact -->
<!-- Navigation path: 4.3.2.9 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-startoutboundchatcontact.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-startoutboundchatcontact.md -->
<!-- Raw bytes: 1935 -->
<!-- Raw SHA-256: 84bd46a93c390254d55c89502e62266f8114a26d9b947458847b759e546b7d41 -->



# StartOutboundChatContact
<a name="contact-actions-startoutboundchatcontact"></a>

Initiate an outbound chat contact to a customer. Only SMS chats are supported. For more information, see the [StartOutboundChatContact](https://docs.aws.amazon.com/connect/latest/APIReference/API_StartOutboundChatContact.html) in the *Connect Customer API Reference*. 

## Parameter object
<a name="startoutboundchatcontact-parameter"></a>

```
{
    "SourceEndpoint": {
        "Address": ConnectPhoneNumberArn of the SourceEndpoint,
        "Type": Type of the SourceEndpoint, currently only supports CONNECT_PHONENUMBER_ARN
    },
    "DestinationEndpoint": {
        "Address": E164 phone number of the DestinationEndpoint,
        "Type": Type of the DestinationEndpoint, currently only supports TELEPHONE_NUMBER
    },
    "ContactFlowArn": ContactFlowArn of the flow to be executed for the new outbound chat,
    "ContactSubtype": Subtype of the new chat contact, currently only supports connect:SMS,
    "InitialSystemMessage": [Optional] {
        "Content": content of the initial system message to be sent to the DestinationEndpoint
    },
    "RelatedContact": [Optional] Only supported value is CURRENT
}
```

## Results and conditions
<a name="startoutboundchatcontact-results"></a>

None. No conditions are supported.

## Errors
<a name="startoutboundchatcontact-errors"></a>
+ NoMatchingError - if no other Error matches.

## Restrictions
<a name="startoutboundchatcontact-restrictions"></a>
+ This action only supports `connect:SMS` as the **ContactSubtype** currently.
+ This action only supports `CONNECT_PHONENUMBER_ARN` as the Type of **SourceEndpoint** currently.
+ This action only supports `TELEPHONE_NUMBER` as the Type of **DestinationEndpoint** currently.

## Corresponding block in the UI
<a name="startoutboundchatcontact-ui"></a>

[Send message](https://docs.aws.amazon.com/connect/latest/adminguide/send-message.html) 

<!-- END AWS SOURCE PAGE 0055 -->

<!-- BEGIN AWS SOURCE PAGE 0056 -->
<!-- Navigation title: TagContact -->
<!-- Navigation path: 4.3.2.10 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-tagcontact.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-tagcontact.md -->
<!-- Raw bytes: 1189 -->
<!-- Raw SHA-256: 97d2bfc70f4bec5bf695ee1da9d2011780dd0800080a36cc4d3bd8c455c3e44f -->



# TagContact
<a name="contact-actions-tagcontact"></a>

Sets a collection of tag to the current contact. With this type of operation, either all tags are set or none are set. 

Each tag on a contact is a key-value pair, that is, it is composed of a key and a value. There are two types of tags: user-defined tags and system tags. You create a user-defined tag. A system tag is automatically created by AWS services. A system tag is prefixed with `aws:`. You cannot change it. 

The TagContact action parameters correspond to user-defined tags that are applied on a contact.

## Parameter object
<a name="tagcontact-parameter"></a>

```
{
"Tags": { an Object that holds the tags to be set.
       "Key1":"Value1" Both the key and value may be defined statically or dynamically.
        }
}
```

## Results and conditions
<a name="tagcontact-results"></a>

None.

## Errors
<a name="tagcontact-errors"></a>

None.

## Restrictions
<a name="tagcontact-restrictions"></a>

None. This can be used in any type of flow and any channel.

## Corresponding block in the UI
<a name="tagcontact-ui"></a>

[Contact tags](https://docs.aws.amazon.com/connect/latest/adminguide/contact-tags-block.html) 

<!-- END AWS SOURCE PAGE 0056 -->

<!-- BEGIN AWS SOURCE PAGE 0057 -->
<!-- Navigation title: TransferContactToAgent -->
<!-- Navigation path: 4.3.2.11 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-transfercontacttoagent.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-transfercontacttoagent.md -->
<!-- Raw bytes: 849 -->
<!-- Raw SHA-256: 9450ba885ad4099728d575f4e8dec5ecab4e1255ab1683b1430e3e9b4d67ed4c -->



# TransferContactToAgent
<a name="contact-actions-transfercontacttoagent"></a>

Ends the current flow and transfers the customer to an agent. If the agent is already with someone else, the contact is disconnected. Transfer contact to agent works only for voice interactions. 

## Parameter object
<a name="transfercontacttoagent-parameter"></a>

No parameters are expected.

## Results and conditions
<a name="transfercontacttoagent-results"></a>

None.

## Errors
<a name="transfercontacttoagent-errors"></a>

None.

## Restrictions
<a name="transfercontacttoagent-restrictions"></a>

This action is supported in only transfer to agent and transfer to queue flows. 

## Corresponding block in the UI
<a name="transfercontacttoagent-ui"></a>

[Transfer to agent](https://docs.aws.amazon.com/connect/latest/adminguide/transfer-to-agent-block.html) 

<!-- END AWS SOURCE PAGE 0057 -->

<!-- BEGIN AWS SOURCE PAGE 0058 -->
<!-- Navigation title: TransferContactToQueue -->
<!-- Navigation path: 4.3.2.12 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-transfercontacttoqueue.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-transfercontacttoqueue.md -->
<!-- Raw bytes: 1128 -->
<!-- Raw SHA-256: dfe788bf5dbddb3233135585651d326ba8e730c28b6eb007e7c5bc8bd9285046 -->



# TransferContactToQueue
<a name="contact-actions-transfercontacttoqueue"></a>

This action places a contact that is not already in a queue into the contact's TargetQueue. If the contact has already been put into a queue (meaning that it is currently being routed to an agent, being joined to an agent, or is connected to an agent), the action fails. 

## Parameter object
<a name="transfercontacttoqueue-parameter"></a>

No parameters are expected.

## Results and conditions
<a name="transfercontacttoqueue-results"></a>

None.

## Errors
<a name="transfercontacttoqueue-errors"></a>
+ QueueAtCapacity - if the destination queue is at capacity and the contact cannot be queued within it.
+ NoMatchingError - if no other Error matches.

## Restrictions
<a name="transfercontacttoqueue-restrictions"></a>

This action is supported in inbound contact flows and transfer flows. It is not supported in whisper flows, customer queue flows, or hold flows. 

## Corresponding block in the UI
<a name="transfercontacttoqueue-ui"></a>

[Transfer to queue](https://docs.aws.amazon.com/connect/latest/adminguide/transfer-to-queue.html) 

<!-- END AWS SOURCE PAGE 0058 -->

<!-- BEGIN AWS SOURCE PAGE 0059 -->
<!-- Navigation title: UnTagContact -->
<!-- Navigation path: 4.3.2.13 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-untagcontact.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-untagcontact.md -->
<!-- Raw bytes: 1002 -->
<!-- Raw SHA-256: 6ae29c223823a3cfa98d88806196c0a0ea00afaa4d7133312b4e2a007ff0ee74 -->



# UnTagContact
<a name="contact-actions-untagcontact"></a>

Removes a collection of tags on the current contact. With this type of operation, either all tags are set or none are set. 

You cannot remove system-defined tags. You can only remove already existing user-defined tags from a contact.

## Parameter object
<a name="untagcontact-parameter"></a>

```
{
"TagKeys": [ an Object that holds the tag-keys for the tags to be removed.
     "Key1" Key(s) can only be set statically.
      ]
}
```

## Results and conditions
<a name="untagcontact-results"></a>

None.

## Errors
<a name="untagcontact-errors"></a>
+  NoMatchingError - if no other Error matches

## Restrictions
<a name="untagcontact-restrictions"></a>

This action is supported across all the Connect Customer media channels.

This action can be used in flows of all types.

## Corresponding block in the UI
<a name="untagcontact-ui"></a>

[Contact tags](https://docs.aws.amazon.com/connect/latest/adminguide/contact-tags-block.html) 

<!-- END AWS SOURCE PAGE 0059 -->

<!-- BEGIN AWS SOURCE PAGE 0060 -->
<!-- Navigation title: UpdateCase -->
<!-- Navigation path: 4.3.2.14 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/updatecase.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/updatecase.md -->
<!-- Raw bytes: 1323 -->
<!-- Raw SHA-256: be0c328ad1551ac4cb6742d4d5118075e12ca9fd804db6fd70b39907c2631940 -->



# UpdateCase
<a name="updatecase"></a>

Updates an existing case by providing the case’s id and the fields that should be updated.

## Parameter object
<a name="updatecase-parameter"></a>

```
{
  “LinkContactToCase” : "true" or "false", If set to true, cases open automatically when the agent accepts the contact.
  “CaseId”: the unique identifier of the case
  “CaseRequestFields”: An optional map of case fields to be updated. Keys should be fields from the Cases domain. Values can be static or dynamic.
}
```

## Results and conditions
<a name="updatecase-results"></a>

None.

## Errors
<a name="updatecase-errors"></a>
+ ContactNotLinked - If you specify to link the contact to case, then this error branch will appear. It might be that the contact was not linked after the case is retrieved (partial success/partial failure). If this happens, then the flow will follow this branch.
+ NoMatchingError - An error was encountered while trying to find the case. This may be due to a system error, or how Update case is configured.

## Restrictions
<a name="updatecase-restrictions"></a>

None. This can be used in any type of flow and any channel.

## Corresponding block in the UI
<a name="updatecase-ui"></a>

[Flow block: Cases](https://docs.aws.amazon.com/connect/latest/adminguide/cases-block.html)

<!-- END AWS SOURCE PAGE 0060 -->

<!-- BEGIN AWS SOURCE PAGE 0061 -->
<!-- Navigation title: UpdateContactAttributes -->
<!-- Navigation path: 4.3.2.15 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontactattributes.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontactattributes.md -->
<!-- Raw bytes: 1081 -->
<!-- Raw SHA-256: cb566e721618c8be5d299cfd213facae23b6c8297033ce895e308a3930940921 -->



# UpdateContactAttributes
<a name="contact-actions-updatecontactattributes"></a>

Sets a collection of contact attributes on either the current contact or the related contact. With this type of operation, either all attributes are set or none are set.

## Parameter object
<a name="updatecontactattributes-parameter"></a>

```
{
    "Attributes": { an Object that holds the attributes to be set. 
        "Key": "Value" Both the key and value may be defined statically or dynamically.
    },
    "TargetContact": either "Current" or "Related". Must be defined statically.
}
```

## Results and conditions
<a name="updatecontactattributes-results"></a>

None.

## Errors
<a name="updatecontactattributes-errors"></a>
+ NoMatchingError - if no other Error matches.

## Restrictions
<a name="updatecontactattributes-restrictions"></a>

None. This can be used in any type of flow and any channel. 

## Corresponding block in the UI
<a name="updatecontactattributes-ui"></a>

[Set contact attributes](https://docs.aws.amazon.com/connect/latest/adminguide/set-contact-attributes.html) 

<!-- END AWS SOURCE PAGE 0061 -->

<!-- BEGIN AWS SOURCE PAGE 0062 -->
<!-- Navigation title: UpdateContactCallbackNumber -->
<!-- Navigation path: 4.3.2.16 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontactcallbacknumber.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontactcallbacknumber.md -->
<!-- Raw bytes: 1215 -->
<!-- Raw SHA-256: 241f2e5f9eda6938bd7974f738c74ec0c723ac402a3173263a99bdaf686aef35 -->



# UpdateContactCallbackNumber
<a name="contact-actions-updatecontactcallbacknumber"></a>

Updates the contact callback number, which is the number used by the CreateCallbackContact action. This value defaults to the customer participant caller ID if this action is never used. 

## Parameter object
<a name="updatecontactcallbacknumber-parameter"></a>

```
{
    "CallbackNumber": The callback number to set. Must be a single, valid JSONPath reference, and cannot be set statically. 
}
```

## Results and conditions
<a name="updatecontactcallbacknumber-results"></a>

None.

## Errors
<a name="updatecontactcallbacknumber-errors"></a>
+ InvalidCallbackNumber - The callback number specified was not a valid (e.164) phone number.
+ CallbackNumberNotDialable - The callback number specified is not dialable by the instance.

## Restrictions
<a name="updatecontactcallbacknumber-restrictions"></a>

This is supported only in contact flows, transfer flows, and customer queue flows. This is not supported in whispers or hold flows. 

## Corresponding block in the UI
<a name="updatecontactcallbacknumber-ui"></a>

[Set callback number](https://docs.aws.amazon.com/connect/latest/adminguide/set-callback-number.html) 

<!-- END AWS SOURCE PAGE 0062 -->

<!-- BEGIN AWS SOURCE PAGE 0063 -->
<!-- Navigation title: UpdateContactData -->
<!-- Navigation path: 4.3.2.17 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontactdata.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontactdata.md -->
<!-- Raw bytes: 3110 -->
<!-- Raw SHA-256: b7650814403a462478292406679dbcc5f4e751940b9d77104bd0a05c2296a724 -->



# UpdateContactData
<a name="contact-actions-updatecontactdata"></a>

Sets a collection of connect defined attributes on specified contact. With this type of operation, either all attributes are set or none are set.

## Parameter object
<a name="updatecontactdata-parameter"></a>

```
"Parameters": 
{
        "Name": [Optional] The name of the contact. It is a string. May be set statically or dynamically.
        "Description": [Optional] The description of the contact. It is a string. 
        "LanguageCode": [Optional] The language to use for current contact.
        "CustomerId": [Optional] The customer id associated with the contact.
        "References": [Optional] { an Object that holds the references to be set. 
          "Type": "Value" Both the key and value may be defined statically or dynamically.
        },
        "IsVoiceIdStreamingEnabled": [Optional] Enable to start streaming audio from customer channel to Voice ID. It is a string. "TRUE" and "FALSE" are the only valid values.
        "IsVoiceAuthenticationEnabled": [Optional] Enable authentication by comparing voiceprint of the caller to the enrolled voiceprint of the claimed identity.It is a string. "TRUE" and "FALSE" are the only valid values.
        "IsFraudDetectionEnabled": [Optional] Enable detection for impersonation attempts and presence of known fraudsters. It is a string. "TRUE" and "FALSE" are the only valid values.
        "VoiceAuthenticationThreshold": [Optional] Threshold to validate against confidence score of a voice match. It is a string. Value must be between 0 and 100.
        "VoiceAuthenticationResponseTime": [Optional] Define required minimum caller speech seconds for voice authentication. It is a string. Value must be between 5 and 10.
        "FraudDetectionThreshold": [Optional] The threshold you set for fraud detection is used to measure risk. Scores higher than the threshold are reported as higher risk. Scores lower than the threshold are reported as lower risk. Raising the threshold lowers false positive rates (makes result more certain), but raises false negative rates. It is a string. Value must be between 0 and 100.
        "WatchlistId": [Optional] Identifier of watchlist to use when evaluating the voice session. It is a string. Value must be between 0 and 100.
        "WisdomSessionArn": [Optional] A session ARN provided by Connect Customer Wisdom for agent assistance. It is a string.
        "TargetContact": [Required] Target contact on which given attributes should be set. It is a string. "Current" or "Related" are the only valid values.    
}
```

## Results and conditions
<a name="updatecontactdata-results"></a>

None. No conditions are supported.

## Errors
<a name="updatecontactdata-errors"></a>
+ NoMatchingError - if no other Error matches.

## Restrictions
<a name="updatecontactdata-restrictions"></a>

This action is supported on all channels and in all flow types.

## Corresponding blocks in the UI
<a name="updatecontactdata-ui"></a>
+  [Set contact attributes](https://docs.aws.amazon.com/connect/latest/adminguide/set-contact-attributes.html) 

<!-- END AWS SOURCE PAGE 0063 -->

<!-- BEGIN AWS SOURCE PAGE 0064 -->
<!-- Navigation title: UpdateContactEventHooks -->
<!-- Navigation path: 4.3.2.18 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontacteventhooks.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontacteventhooks.md -->
<!-- Raw bytes: 1700 -->
<!-- Raw SHA-256: 19b17c7bbb038261f709f4f1929e3a1c3ebb93f74d75674f7f366cc0908cf5e6 -->



# UpdateContactEventHooks
<a name="contact-actions-updatecontacteventhooks"></a>

Sets one or more contact event hooks, which are flows associated with contact events, such as customer whisper or agent hold. For more information, see [Contact records data model](https://docs.aws.amazon.com/connect/latest/adminguide/ctr-data-model.html). The following event hooks are valid: 
+ AgentHold
+ AgentWhisper
+ CustomerHold
+ CustomerQueue
+ CustomerRemaining
+ CustomerWhisper
+ DefaultAgentUI
+ DisconnectAgentUI
+ PauseContact
+ ResumeContact

## Parameter object
<a name="updatecontacteventhooks-parameter"></a>

```
{
    "EventHooks": { an Object that holds the event hooks to be set. Only one entry may be present in this map.
        "Key": "Value" - the event hook to be set where the key is the event type and the value is the flow ID or ARN to run when that event occurs. Keys must be defined statically. 
    }
}
```

## Results and conditions
<a name="updatecontacteventhooks-results"></a>

None.

## Errors
<a name="updatecontacteventhooks-errors"></a>
+ NoMatchingError - if no other Error matches.

## Restrictions
<a name="updatecontacteventhooks-restrictions"></a>

This is supported in all types of flows. 

## Corresponding blocks in the UI
<a name="updatecontacteventhooks-ui"></a>
+  [Set customer queue flow](https://docs.aws.amazon.com/connect/latest/adminguide/set-customer-queue-flow.html) 
+ [Set event flow](https://docs.aws.amazon.com/connect/latest/adminguide/set-event-flow.html) 
+ [Set hold flow](https://docs.aws.amazon.com/connect/latest/adminguide/set-hold-flow.html) 
+ [Set whisper flow](https://docs.aws.amazon.com/connect/latest/adminguide/set-whisper-flow.html) 

<!-- END AWS SOURCE PAGE 0064 -->

<!-- BEGIN AWS SOURCE PAGE 0065 -->
<!-- Navigation title: UpdateContactMediaProcessing -->
<!-- Navigation path: 4.3.2.19 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontactmediaprocessing.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontactmediaprocessing.md -->
<!-- Raw bytes: 1598 -->
<!-- Raw SHA-256: b161e80f63bbed8e6fdd5be2f67856940dda8c1519bcd326717c4611b4a3c4a1 -->



# UpdateContactMediaProcessing
<a name="contact-actions-updatecontactmediaprocessing"></a>

Allows customers to configure their own Lambda processor, which will be applied to in-flight messages.

## Parameter object
<a name="updatecontactmediaprocessing-parameter"></a>

```
{
    "ChatProcessor": { // Configuration for bring-your-own-processor for chat channel.
        "ProcessingEnabled": either "True" or "False". Must be set statically. Determines whether to enable custom Lambda processing for chat messages.
        "LambdaProcessorARN": The ARN of the Lambda function to process chat messages. Must be set statically. Format: arn:aws:lambda:region:account-id:function:function-name
        "ChatProcessorSettings": { // An object that holds chat processor behavior settings
            "DeliverUnprocessedMessages": either "True" or "False". Must be set statically. Determines whether to deliver messages that fail Lambda processing.
        }
    }
}
```

## Results and conditions
<a name="updatecontactmediaprocessing-results"></a>

None.

## Errors
<a name="updatecontactmediaprocessing-errors"></a>
+ **NoMatchingError** - if no other Error matches. Must always be defined.
+ **ChannelMismatch** - if the media channel that initiated the contact is not the same as the one defined in the action. As of now, only chat is supported in this action.

## Corresponding block in the UI
<a name="updatecontactmediaprocessing-ui"></a>

[Set recording, analytics and processing behavior](https://docs.aws.amazon.com/connect/latest/adminguide/set-recording-analytics-processing-behavior.html)

<!-- END AWS SOURCE PAGE 0065 -->

<!-- BEGIN AWS SOURCE PAGE 0066 -->
<!-- Navigation title: UpdateContactMediaStreamingBehavior -->
<!-- Navigation path: 4.3.2.20 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontactmediastreamingbehavior.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontactmediastreamingbehavior.md -->
<!-- Raw bytes: 1712 -->
<!-- Raw SHA-256: 83aea5e7d507abf369a000536850f000605af619da1b99dc59a9e560c8a4200c -->



# UpdateContactMediaStreamingBehavior
<a name="contact-actions-updatecontactmediastreamingbehavior"></a>

Enables or disables contact media streaming for a set of participants. 

## Parameter object
<a name="updatecontactmediastreamingbehavior-parameter"></a>

```
{
    "MediaStreamingState": One of "Enabled" or "Disabled". Must be specified statically.
    "Participants": [  A list of participants to include in the stream if enabling the stream, or disable if disabling the stream
        {
            "ParticipantType": The type of participant to stream. Currently, only "Customer" is supported. Must be defined statically.
            "MediaDirections": [ ] A list of the directions of media to include in the stream - "From" and "To".  Must be defined statically.
        }
    ],
    "MediaStreamType": The type of media to enable or disable from the stream. Currently, only "Audio" is supported. Must be defined statically.
}
```

## Results and conditions
<a name="updatecontactmediastreamingbehavior-results"></a>

None.

## Errors
<a name="updatecontactmediastreamingbehavior-errors"></a>
+ NoMatchingError - if no other Error matches.

## Restrictions
<a name="updatecontactmediastreamingbehavior-restrictions"></a>

This is supported in contact flows, customer queue flows, transfer flows, and whisper flows. It is not supported in hold flows. 

This is supported only by the voice channel.

## Corresponding block in the UI
<a name="updatecontactmediastreamingbehavior-ui"></a>

[Start media streaming](https://docs.aws.amazon.com/connect/latest/adminguide/start-media-streaming.html) and [Stop media streaming](https://docs.aws.amazon.com/connect/latest/adminguide/stop-media-streaming.html) 

<!-- END AWS SOURCE PAGE 0066 -->

<!-- BEGIN AWS SOURCE PAGE 0067 -->
<!-- Navigation title: UpdateContactRecordingAndAnalyticsBehavior -->
<!-- Navigation path: 4.3.2.21 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontactrecordingandanalyticsbehavior.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontactrecordingandanalyticsbehavior.md -->
<!-- Raw bytes: 8507 -->
<!-- Raw SHA-256: 8b994e4515d652bb26f3168abeb4d8d614353ff6af3521556cee3e7ffdcddf7e -->



# UpdateContactRecordingAndAnalyticsBehavior
<a name="contact-actions-updatecontactrecordingandanalyticsbehavior"></a>

Sets contact recording behavior, including analysis behavior and which participants of the contact to record.

## Parameter object
<a name="updatecontactrecordingandanalyticsbehavior-parameter"></a>

```
{
    // Only ONE of the following channel behavior objects can be defined per configuration
    
    "ChatBehavior": { // Configuration for chat channel interactions
        "ChatAnalyticsBehavior": {
            "Enabled": either "True" or "False". Must be set statically.
            "AnalyticsLanguage": Must be one of languages supported by Contact Lens analysis. Can be set dynamically. Use the format xx-XX, for example, en-US for US English.
            "ConversationalAnalyticsRedactionConfiguration": { 
                "Enabled": either "True" or "False". Must be set statically. Determines whether to redact sensitive data in Contact Lens output.
                "RedactionResults": either "RedactedAndOriginal" or "RedactedOnly". Can be set dynamically. Determines whether to provide both versions or only redacted output.
                "RedactionMaskMode": either "EntityType" or "PII". Must be set statically.
                "RedactionEntities": [ ] a list of entity types to redact from the analytics output. Must be set statically.
            },
            "InFlightChatRedactionConfiguration": { // In-flight redaction for chat messages as they are sent. Only available for chat channel.
                "Enabled": either "True" or "False". Must be set statically. Determines whether to redact sensitive data in real-time chat messages.
                "RedactionMaskMode": either "EntityType" or "PII". Must be set statically.
                "RedactionEntities": [ ] a list of entity types to redact from chat messages in-flight. Must be set statically.
                "DeliverUnprocessedMessages": either "True" or "False". Must be set statically. Determines whether to deliver messages that fail redaction.
            },
            "AnalyticsModes": ["ContactLens"]. Can only be set to ContactLens for chat channel.
            "SentimentConfiguration": { // Optional parameter to enable sentiment analysis
                "Enabled": either "True" or "False". Must be set statically.
            },
            "SummaryConfiguration": { // Optional parameter to enable post-contact summary
                "SummaryModes": ["PostContact", "AutomatedInteraction"]. Can be set to "PostContact" or "AutomatedInteraction", or both for chat channel.
            }
        }
    },
    
    "VoiceBehavior": { // Configuration for voice channel interactions
        "VoiceRecordingBehavior": {
            "RecordedParticipants": [ ] a list of participants to record, chosen from "Agent" and "Customer". An empty list disables recording. Must be set statically.
            "IVRRecordingBehavior": Can be either "Enabled" or "Disabled". Must be set statically.
        },
        "VoiceAnalyticsBehavior": { // An object that holds voice analytics settings. Can only be set if RecordedParticipants contains both Agent and Customer.
            "Enabled": either "True" or "False". Must be set statically.
            "AnalyticsLanguage": Must be one of languages supported by Contact Lens analysis. Must be set statically. Use the format xx-XX, for example, en-US for US English.
            "ConversationalAnalyticsRedactionConfiguration": { // Redaction settings for analytics output (transcripts, audio files)
                "Enabled": either "True" or "False". Must be set statically. Determines whether to redact sensitive data in Contact Lens output.
                "RedactionResults": either "RedactedAndOriginal" or "RedactedOnly". Can be set dynamically. Determines whether to provide both versions or only redacted output.
                "RedactionMaskMode": either "EntityType" or "PII". Must be set statically.
                "RedactionEntities": [ ] a list of entity types to redact from the analytics output. Must be set statically.
            },
            "AnalyticsModes": ["RealTime", "AutomatedInteraction"]. Can be set to one of "RealTime" or "PostContact" and also can include "AutomatedInteraction" for voice channel.
            "SentimentConfiguration": { // Optional parameter to enable sentiment analysis
                "Enabled": either "True" or "False". Must be set statically.
            },
            "SummaryConfiguration": { // Optional parameter to enable post-contact summary
                "SummaryModes": ["PostContact", "AutomatedInteraction"]. Can be set to "PostContact" or "AutomatedInteraction", or both for voice channel. Must be set statically.
            }
        }
    },
    
    "ScreenRecordingBehavior": { // Optional configuration for agent screen recording. Can be defined independently or alongside any channel behavior.
        "ScreenRecordedParticipants": [ ] a list of participants for which to record their screen, can only include "Agent". An empty list disables screen recording. Must be set statically.
    }
}
```

**Notes**
+ `AnalyticsRedactionMaskMode`: Optional, String. Allowed values:
  + `PII`: All PII data is replaced with `[PII]`. For example, Jane Doe is replaced with `[PII]`
  + `EntityType`: Each PII entity is replaced with its type. For example, Jane Doe is replaced with `[NAME]`.
  + If no value is provided, the default `PII` is used.
+ `AnalyticsRedactionEntities`: Optional, Array of strings.
  + Valid values include: "BANK\_ACCOUNT\_NUMBER", "BANK\_ROUTING", "CREDIT\_DEBIT\_NUMBER", "CREDIT\_DEBIT\_CVV", "CREDIT\_DEBIT\_EXPIRY", "INTERNATIONAL\_BANK\_ACCOUNT\_NUMBER", "PIN", "SWIFT\_CODE", "CA\_HEALTH\_NUMBER", "UK\_NATIONAL\_HEALTH\_SERVICE\_NUMBER", "CA\_SOCIAL\_INSURANCE\_NUMBER", "SSN", "UK\_NATIONAL\_INSURANCE\_NUMBER", "PASSPORT\_NUMBER", "DRIVER\_ID", "IN\_AADHAAR", "NAME", "AGE", "EMAIL", "PHONE", "ADDRESS", "US\_INDIVIDUAL\_TAX\_IDENTIFICATION\_NUMBER", "UK\_UNIQUE\_TAXPAYER\_REFERENCE\_NUMBER", "IN\_PERMANENT\_ACCOUNT\_NUMBER", "IN\_NREGA", "AWS\_ACCESS\_KEY", "AWS\_SECRET\_KEY", "IP\_ADDRESS", "MAC\_ADDRESS", "PASSWORD", "URL", "USERNAME", "LICENSE\_PLATE", "VEHICLE\_IDENTIFICATION\_NUMBER", "IN\_VOTER\_NUMBER", "DATE\_TIME", "AGENT\_DISPLAY\_NAME", "CUSTOMER\_DISPLAY\_NAME", "ATTACHMENT\_NAME".
  + An empty array is not allowed.
  + If `AnalyticsRedactionEntities` is not present, the default "redact all PII data" is used.
  + The following redaction entities are not supported for chat in-flight redaction:
    + IN\_PERMANENT\_ACCOUNT\_NUMBER
    + IN\_NREGA
    + IN\_VOTER\_NUMBER
    + IN\_AADHAAR
    + DATE\_TIME
    + CUSTOMER\_DISPLAY\_NAME
    + AGENT\_DISPLAY\_NAME
    + ATTACHMENT\_NAME

For more information on sensitive data redaction, see [Enable redaction of sensitive data](https://docs.aws.amazon.com/connect/latest/adminguide/enable-analytics.html#enable-redaction) in the *Connect Customer Administrator's Guide*.

For more information on in-flight chat redaction, see [Enable in-flight sensitive data redaction and message processing](https://docs.aws.amazon.com/connect/latest/adminguide/redaction-message-processing.html).

For a list of languages supported by Contact Lens post-call analysis, see [Contact Lens supported languages](https://docs.aws.amazon.com/connect/latest/adminguide/supported-languages.html). For the 4-character language code to use, see [Supported languages](https://docs.aws.amazon.com/transcribe/latest/dg/supported-languages.html) in the *Amazon Transcribe Developer Guide*.

## Results and conditions
<a name="updatecontactrecordingandanalyticsbehavior-results"></a>

None.

## Errors
<a name="updatecontactrecordingandanalyticsbehavior-errors"></a>
+ **NoMatchingError** - if no other Error matches. Must always be defined.
+ **ChannelMismatch** - if the media channel that initiated the contact is not the same as the one defined in the action. For screen recording, any channel other than voice, chat or tasks would result in this branch being taken. Must always be defined.
+ **InFlightRedactionConfigurationFailed** - if starting/stopping in-flight chat redaction fails. Must be defined if chat behavior is defined in action.

## Corresponding block in the UI
<a name="updatecontactrecordingandanalyticsbehavior-ui"></a>

[Set recording, analytics and processing behavior](https://docs.aws.amazon.com/connect/latest/adminguide/set-recording-analytics-processing-behavior.html)

<!-- END AWS SOURCE PAGE 0067 -->

<!-- BEGIN AWS SOURCE PAGE 0068 -->
<!-- Navigation title: UpdateContactRecordingBehavior -->
<!-- Navigation path: 4.3.2.22 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontactrecordingbehavior.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontactrecordingbehavior.md -->
<!-- Raw bytes: 5767 -->
<!-- Raw SHA-256: 68dfebb8536332b170f240b46bf91203146b4a5afdb82fbcd29af2583a39bab6 -->



# UpdateContactRecordingBehavior
<a name="contact-actions-updatecontactrecordingbehavior"></a>

Sets contact recording behavior, including analysis behavior and which participants of the contact to record. 

## Parameter object
<a name="updatecontactrecordingbehavior-parameter"></a>

```
{
    "RecordingBehavior": { an object that holds the recording behavior
        "RecordedParticipants": [ ] a list of participants to record, chosen from "Agent" and "Customer". An empty list disables recording. Must be set statically.
        "ScreenRecordedParticipants": [ ] a list of participants for which to record their screen, can only include "Agent". Must be set statically.
        "IVRRecordingBehavior": Can be either "Enabled" or "Disabled". Must be set statically.
    },    
    "AnalyticsBehavior": { an object that holds the analytics behavior. Can only be set if the RecordedParticipants contains both Agent and Customer
        "Enabled": either "True" or "False". Must be set statically.
        "AnalyticsLanguage": Must be one of languages supported by Contact Lens post-call analysis. Must be set statically. Use the format xx-XX, for example, en-US for US English.
        "AnalyticsRedactionBehavior": either Enabled or Disabled. Defaults to Disabled if not set. Determines whether to redact sensitive data, such as personal information, in the Contact Lens output file and audio recording.
        "AnalyticsRedactionResults": either "RedactedAndOriginal" or "RedactedOnly". Can be set dynamically. Determines whether the customer gets both the redacted and the original transcripts and audio files, or just the redacted transcripts and audio files.
        "AnalyticsRedactionMaskMode": either "EntityType" or "PII".  Must be set statically.
        "AnalyticsRedactionEntities": ["BANK_ACCOUNT_NUMBER", "BANK_ROUTING", "CREDIT_DEBIT_NUMBER", "CREDIT_DEBIT_CVV", "CREDIT_DEBIT_EXPIRY", "INTERNATIONAL_BANK_ACCOUNT_NUMBER", "PIN", "SWIFT_CODE", "CA_HEALTH_NUMBER", "UK_NATIONAL_HEALTH_SERVICE_NUMBER", "CA_SOCIAL_INSURANCE_NUMBER", "SSN", "UK_NATIONAL_INSURANCE_NUMBER", "PASSPORT_NUMBER", "DRIVER_ID", "IN_AADHAAR", "NAME", "AGE", "EMAIL", "PHONE", "ADDRESS", "US_INDIVIDUAL_TAX_IDENTIFICATION_NUMBER", "UK_UNIQUE_TAXPAYER_REFERENCE_NUMBER", "IN_PERMANENT_ACCOUNT_NUMBER", "IN_NREGA", "AWS_ACCESS_KEY", "AWS_SECRET_KEY", "IP_ADDRESS", "MAC_ADDRESS", "PASSWORD", "URL", "USERNAME", "LICENSE_PLATE", "VEHICLE_IDENTIFICATION_NUMBER", "IN_VOTER_NUMBER", "DATE_TIME", "AGENT_DISPLAY_NAME", "CUSTOMER_DISPLAY_NAME", "ATTACHMENT_NAME"],
        "ChannelConfiguration": {
          "Chat": {
            "AnalyticsModes": ["ContactLens"]  Can only be set to ContactLens
          },
         "Voice": {
            "AnalyticsModes": ["RealTime"]  Can be set to RealTime and PostContact
          } 
       },
        "SummaryConfiguration": {
            "SummaryModes": ["PostContact"] Optional parameter to enable post-contact summary. At present we only support "PostContact".
        },
         "SentimentConfiguration": {
            "Enabled": either "True" or "False". Must be set statically.
        }
    }
}
```

**Notes**
+ `AnalyticsRedactionMaskMode`: Optional, String. Allowed values:
  + `PII`: All PII data is replaced with `[PII]`. For example, Jane Doe is replaced with `[PII]`
  + `EntityType`: Each PII entity is replaced with its type. For example, Jane Doe is replaced with `[NAME]`.
  + If no value is provided, the default `PII` is used.
+ `AnalyticsRedactionEntities`: Optional, Array of strings. 
  + Valid values include: "BANK\_ACCOUNT\_NUMBER", "BANK\_ROUTING", "CREDIT\_DEBIT\_NUMBER", "CREDIT\_DEBIT\_CVV", "CREDIT\_DEBIT\_EXPIRY", "INTERNATIONAL\_BANK\_ACCOUNT\_NUMBER", "PIN", "SWIFT\_CODE", "CA\_HEALTH\_NUMBER", "UK\_NATIONAL\_HEALTH\_SERVICE\_NUMBER", "CA\_SOCIAL\_INSURANCE\_NUMBER", "SSN", "UK\_NATIONAL\_INSURANCE\_NUMBER", "PASSPORT\_NUMBER", "DRIVER\_ID", "IN\_AADHAAR", "NAME", "AGE", "EMAIL", "PHONE", "ADDRESS", "US\_INDIVIDUAL\_TAX\_IDENTIFICATION\_NUMBER", "UK\_UNIQUE\_TAXPAYER\_REFERENCE\_NUMBER", "IN\_PERMANENT\_ACCOUNT\_NUMBER", "IN\_NREGA", "AWS\_ACCESS\_KEY", "AWS\_SECRET\_KEY", "IP\_ADDRESS", "MAC\_ADDRESS", "PASSWORD", "URL", "USERNAME", "LICENSE\_PLATE", "VEHICLE\_IDENTIFICATION\_NUMBER", "IN\_VOTER\_NUMBER", "DATE\_TIME", "AGENT\_DISPLAY\_NAME", "CUSTOMER\_DISPLAY\_NAME", "ATTACHMENT\_NAME".
  + An empty array is not allowed. 
  + If `AnalyticsRedactionEntities` is not present, the default "redact all PII data" is used.

For more information on sensitive data redaction, see [Enable redaction of sensitive data](https://docs.aws.amazon.com/connect/latest/adminguide/enable-redaction.html) in the *Connect Customer Administrator's Guide*.

For a list of languages supported by Contact Lens post-call analysis, see [Contact Lens supported languages](https://docs.aws.amazon.com/connect/latest/adminguide/supported-languages-contact-lens.html). For the 4-character language code to use, see [Supported languages](https://docs.aws.amazon.com/transcribe/latest/dg/supported-languages.html) in the *Amazon Transcribe Developer Guide*.

## Results and conditions
<a name="updatecontactrecordingbehavior-results"></a>

None.

## Errors
<a name="updatecontactrecordingbehavior-errors"></a>

None.

## Restrictions
<a name="updatecontactrecordingbehavior-restrictions"></a>

This is supported only in contact flows, transfer flows, outbound whispers, and customer queue flows. This is not supported in agent/customer whispers or hold flows. 

Analytics is only supported by the voice channel.

## Corresponding block in the UI
<a name="updatecontactrecordingbehavior-ui"></a>

[Set recording and analytics behavior](https://docs.aws.amazon.com/connect/latest/adminguide/set-recording-behavior.html) 

<!-- END AWS SOURCE PAGE 0068 -->

<!-- BEGIN AWS SOURCE PAGE 0069 -->
<!-- Navigation title: ResumeContact -->
<!-- Navigation path: 4.3.2.23 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontactresumecontact.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontactresumecontact.md -->
<!-- Raw bytes: 523 -->
<!-- Raw SHA-256: 5e57df02b8b42e1c305a45948b5b671c68e67be03d8396ff5545a3beb3c04070 -->



# ResumeContact
<a name="contact-actions-updatecontactresumecontact"></a>

Resumes a contact from a paused state.

## Parameter object
<a name="updatecontactresumecontact-parameter"></a>

No parameters are expected.

## Results and conditions
<a name="updatecontactresumecontact-results"></a>

None.

## Errors
<a name="updatecontactresumecontact-errors"></a>
+ NoMatchingError - if no other Error matches.

## Restrictions
<a name="updatecontactresumecontact-restrictions"></a>

None. This action can be used everywhere.

<!-- END AWS SOURCE PAGE 0069 -->

<!-- BEGIN AWS SOURCE PAGE 0070 -->
<!-- Navigation title: UpdateContactRoutingBehavior -->
<!-- Navigation path: 4.3.2.24 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontactroutingbehavior.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontactroutingbehavior.md -->
<!-- Raw bytes: 1445 -->
<!-- Raw SHA-256: 01288215fd6cd1e268a0f1886d0b21081a7b2893733b4dc7c4b7391010762f22 -->



# UpdateContactRoutingBehavior
<a name="contact-actions-updatecontactroutingbehavior"></a>

Updates the contact's routing details. This can move the contact forward or backward in queue, or specify a queue priority. 

## Parameter object
<a name="updatecontactroutingbehavior-parameter"></a>

```
{
  "QueuePriority": An integer that represents the queue priority to be applied to the contact (lower priorities are routed preferentially). Cannot be specified if QueueTimeAdjustmentSeconds is specified. Must be statically defined, must be larger than zero, and a valid integer value.
  "QueueTimeAdjustmentSeconds": An integer that represents the queue time adjust to be applied to the contact, in seconds (longer / larger queue times are routed preferentially). Cannot be specified if QueuePriority is specified. Must be statically defined and a valid integer value.
}
```

## Results and conditions
<a name="updatecontactroutingbehavior-results"></a>

None.

## Errors
<a name="updatecontactroutingbehavior-errors"></a>

None.

## Restrictions
<a name="updatecontactroutingbehavior-restrictions"></a>

This is supported only in inbound contact flows. It is not supported in transfer flows, whisper flows, customer queue flows, or hold flows. 

## Corresponding block in the UI
<a name="updatecontactroutingbehavior-ui"></a>

[Change routing priority / age](https://docs.aws.amazon.com/connect/latest/adminguide/change-routing-priority.html) 

<!-- END AWS SOURCE PAGE 0070 -->

<!-- BEGIN AWS SOURCE PAGE 0071 -->
<!-- Navigation title: UpdateContactTargetQueue -->
<!-- Navigation path: 4.3.2.25 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontacttargetqueue.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontacttargetqueue.md -->
<!-- Raw bytes: 1309 -->
<!-- Raw SHA-256: 92d121d003f7c653e29d19897c81afab0e4fbd4557d7e71a168705a919b9b680 -->



# UpdateContactTargetQueue
<a name="contact-actions-updatecontacttargetqueue"></a>

Sets the contact's TargetQueue. This is the queue is used by all other instructions that check a queue implicitly, and for TransferContactToQueue. 

## Parameter object
<a name="updatecontacttargetqueue-parameter"></a>

```
{
  "QueueId": [Optional] A queue ID or queue ARN. If AgentId is specified, this may not be specified. This must be either defined fully statically or as a single valid JSONPath identifier.
  "AgentId": [Optional] An agent ID or agent ARN, representing an agent queue. If QueueId is specified, this may not be specified. This must be either defined fully statically or as a single valid JSONPath identifier.
}
```

## Results and conditions
<a name="updatecontacttargetqueue-results"></a>

None.

## Errors
<a name="updatecontacttargetqueue-errors"></a>
+ NoMatchingError - if no other Error matches.

## Restrictions
<a name="updatecontacttargetqueue-restrictions"></a>

This action is supported only in inbound contact flows and transfer flows. It is not supported in whisper flows, hold flows, or customer queue flows. 

## Corresponding block in the UI
<a name="updatecontacttargetqueue-ui"></a>

[Set working queue](https://docs.aws.amazon.com/connect/latest/adminguide/set-working-queue.html) 

<!-- END AWS SOURCE PAGE 0071 -->

<!-- BEGIN AWS SOURCE PAGE 0072 -->
<!-- Navigation title: UpdateContactTextToSpeechVoice -->
<!-- Navigation path: 4.3.2.26 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontacttexttospeechvoice.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatecontacttexttospeechvoice.md -->
<!-- Raw bytes: 1518 -->
<!-- Raw SHA-256: 6078121a828ae49f3959b0fac4fd445f1007e4f7b2b797f1bf2fedc75560dc12 -->



# UpdateContactTextToSpeechVoice
<a name="contact-actions-updatecontacttexttospeechvoice"></a>

Updates the Amazon Polly voice used by text-to-speech for voice contacts (message with text-to-speech, or Amazon Lex bots). This defaults to Joanna if this action is never run. 

## Parameter object
<a name="updatecontacttexttospeechvoice-parameter"></a>

```
{
  "TextToSpeechVoice": A string holding the name of an Amazon Polly voice. May be defined statically or dynamically. If this is an invalid text to speech voice, text to speech is no longer function for this contact.
  "TextToSpeechEngine": The engine associated with the Amazon Polly voice. May be defined statically or dynamically.
  "TextToSpeechStyle" : The speech style associated with the Amazon Polly Voice. It could be None, Coversational, or Newscaster. May be defined statically or dynamically.
}
```

## Results and conditions
<a name="updatecontacttexttospeechvoice-results"></a>

Results in error if voice or engine are invalid, or if the selected voice does not support the selected engine.

## Errors
<a name="updatecontacttexttospeechvoice-errors"></a>
+ NoMatchingError - if no other Error matches. Must always be defined.

## Restrictions
<a name="updatecontacttexttospeechvoice-restrictions"></a>

None. This action is supported in all flow types, and across all channels. 

## Corresponding block in the UI
<a name="updatecontacttexttospeechvoice-ui"></a>

[Set voice](https://docs.aws.amazon.com/connect/latest/adminguide/set-voice.html) 

<!-- END AWS SOURCE PAGE 0072 -->

<!-- BEGIN AWS SOURCE PAGE 0073 -->
<!-- Navigation title: UpdatePreviousContactParticipantState -->
<!-- Navigation path: 4.3.2.27 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatepreviouscontactparticipantstate.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/contact-actions-updatepreviouscontactparticipantstate.md -->
<!-- Raw bytes: 1290 -->
<!-- Raw SHA-256: b1f9b75e4a2d0cfb11ae0abbb40e131081f4b0b1218ff6da9088210c160e8bf1 -->



# UpdatePreviousContactParticipantState
<a name="contact-actions-updatepreviouscontactparticipantstate"></a>

This action is primarily used to prevent previous participants on the contact from observing the contact. Common use cases are disconnecting the agent that initiates a transfer when they transfer a contact to a secure destination, or putting the agent on hold when transferring to a quick connect that securely gathers customer input such as credit card numbers. 

## Parameter object
<a name="updatepreviouscontactparticipantstate-parameter"></a>

```
{
    "PreviousContactParticipantState": One of ["AgentOnHold", "CustomerOnHold", "OffHold"], which are only supported for voice contacts. 
}
```

## Execution results and conditions
<a name="updatepreviouscontactparticipantstate-results"></a>

None.

## Errors
<a name="updatepreviouscontactparticipantstate-errors"></a>
+ NoMatchingError - if no other Error matches.

## Restrictions
<a name="updatepreviouscontactparticipantstate-restrictions"></a>

This action is supported only in inbound contact flows and transfer flows. 

## Corresponding block in the UI
<a name="updatepreviouscontactparticipantstate-ui"></a>

[Hold customer or agent](https://docs.aws.amazon.com/connect/latest/adminguide/hold-customer-agent.html) 

<!-- END AWS SOURCE PAGE 0073 -->

<!-- BEGIN AWS SOURCE PAGE 0074 -->
<!-- Navigation title: Flow control actions -->
<!-- Navigation path: 4.3.3 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions.md -->
<!-- Raw bytes: 1557 -->
<!-- Raw SHA-256: 947346ac667461c8ca9697b9a97ce6495f3a8678491a9688ef8c4646ef53f728 -->



# Flow control actions in the Connect Customer Flow language
<a name="flow-control-actions"></a>

These actions don't have any side effects and are only used to determine the path through a flow. Certain data may not be available (such as contact data, if the action is determining its path based on contact data). These actions generally work in every circumstance.

A flow control action is an action that:
+ Does not need a contact or a participant to succeed.
+ Controls the behavior of the flow, by either enabling or disabling flow behavior (such as logging) or by choosing a branch when the flow runs.

**Topics**
+ [CheckHoursOfOperation](flow-control-actions-checkhoursofoperation.md)
+ [CheckMetricData](flow-control-actions-checkmetricdata.md)
+ [CheckOutboundCallStatus](flow-control-actions-checkoutboundcallstatus.md)
+ [CheckVoiceId](flow-control-actions-checkvoiceid.md)
+ [Compare](flow-control-actions-compare.md)
+ [DistributeByPercentage](flow-control-actions-distributebypercentage.md)
+ [EndFlowExecution](flow-control-actions-endflowexecution.md)
+ [GetMetricData](flow-control-actions-getmetricdata.md)
+ [Loop](flow-control-actions-loop.md)
+ [StartVoiceIdStream](flow-control-actions-startvoiceidstream.md)
+ [TransferToFlow](flow-control-actions-transfertoflow.md)
+ [UpdateFlowAttributes](flow-control-actions-updateflowattributes.md)
+ [UpdateFlowLoggingBehavior](flow-control-actions-updateflowloggingbehavior.md)
+ [UpdateRoutingCriteria](flow-control-actions-updateroutingcriteria.md)
+ [Wait](flow-control-actions-wait.md)

<!-- END AWS SOURCE PAGE 0074 -->

<!-- BEGIN AWS SOURCE PAGE 0075 -->
<!-- Navigation title: CheckHoursOfOperation -->
<!-- Navigation path: 4.3.3.1 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-checkhoursofoperation.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-checkhoursofoperation.md -->
<!-- Raw bytes: 1420 -->
<!-- Raw SHA-256: c4135d0a10a7362addb9c57dc678d0480ec5bcffad71bb1bfef5e46e03936b93 -->



# CheckHoursOfOperation
<a name="flow-control-actions-checkhoursofoperation"></a>

Returns whether the specified hours of operation object (or the hours of operation object associated with the current queue if no hours of operation is referenced) is in hours or out of hours as its result, allowing comparisons against it. 

## Parameter object
<a name="checkhoursofoperation-parameter"></a>

```
{ 
  "HoursOfOperationId": [Optional] An hours of operation ID or hours of operation ARN. *Must be either fully static or fully dynamic*. If not specified, the TargetQueue's hours of operation for the contact are used
}
```

## Results and conditions
<a name="checkhoursofoperation-results"></a>

**True** or **False** based on whether the hours of operation object specified is in hours or out of hours. There must be a Condition provided for Equals **True** and a Condition for Equals **False**, and no other conditions.

## Errors
<a name="checkhoursofoperation-errors"></a>
+ NoMatchingError - if no other Error matches.

## Restrictions
<a name="checkhoursofoperation-restrictions"></a>

This action is available in inbound flows, transfer flows, and customer queue flows. It is not available to hold flows or to whisper flows. 

## Corresponding block in the UI
<a name="checkhoursofoperation-ui"></a>

[Check hours of operation](https://docs.aws.amazon.com/connect/latest/adminguide/check-hours-of-operation.html) 

<!-- END AWS SOURCE PAGE 0075 -->

<!-- BEGIN AWS SOURCE PAGE 0076 -->
<!-- Navigation title: CheckMetricData -->
<!-- Navigation path: 4.3.3.2 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-checkmetricdata.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-checkmetricdata.md -->
<!-- Raw bytes: 2176 -->
<!-- Raw SHA-256: ea9927bb3664b812ceb0cb8c301b97de923d8ff5b782ccb81b25f8082250428a -->



# CheckMetricData
<a name="flow-control-actions-checkmetricdata"></a>

A shortcut single action to avoid using GetMetricData and Compare for a set of simple metrics. This action loads the specified metric data for the specified queue, and allows comparisons to the loaded value. For example, it loads number of contacts in queue, age of oldest contact in queue, number of agents staffed on the queue, number of agents available on the queue, or number of agents online on the queue. 

## Parameter object
<a name="checkmetricdata-parameter"></a>

```
{
  "MetricType": One of [NumberOfAgentsAvailable, NumberOfAgentsStaffed, NumberOfAgentsOnline, OldestContactInQueueAgeSeconds, NumberOfContactsInQueue]. **Dynamic values are not supported**,
  "QueueId": [Optional] A queue ID or queue ARN. If AgentId is specified, this may not be specified. *Dynamic values are supported*,
  "AgentId": [Optional] An agent ID or agent ARN, representing an agent queue. If QueueId is specified, this may not be specified. *Dynamic values are supported*. If neither this nor QueueId are specified, the contact TargetQueue is used
}
```

## Execution results and conditions
<a name="checkmetricdata-results"></a>

A number, representing the value of the metric that was requested. This can be used for conditions. If the MetricType is NumberOfAgents\* then the only supported condition is "NumberGreaterThan 0", otherwise Equals and any Number\* Operands are allowed.

## Errors
<a name="checkmetricdata-errors"></a>
+ NoMatchingError - if no other Error matches.
+ NoMatchingCondition - if no other Condition matches (only supported if the MetricType is OldestContactInQueueAgeSeconds or NumberOfContactsInQueue).

## Restrictions
<a name="checkmetricdata-restrictions"></a>

This action is only usable in flows, queue and agent transfers, and customer queue flows. It is not available in any type of whisper or hold flows. 

## Corresponding block in the UI
<a name="checkmetricdata-ui"></a>
+ [Check staffing](https://docs.aws.amazon.com/connect/latest/adminguide/check-staffing.html) 
+ [Check queue status](https://docs.aws.amazon.com/connect/latest/adminguide/check-queue-status.html) 

<!-- END AWS SOURCE PAGE 0076 -->

<!-- BEGIN AWS SOURCE PAGE 0077 -->
<!-- Navigation title: CheckOutboundCallStatus -->
<!-- Navigation path: 4.3.3.3 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-checkoutboundcallstatus.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-checkoutboundcallstatus.md -->
<!-- Raw bytes: 1686 -->
<!-- Raw SHA-256: 6812db5615a472600fa229978fe2930c60d971277a5272462dd3404e587dd9dd -->



# CheckOutboundCallStatus
<a name="flow-control-actions-checkoutboundcallstatus"></a>

Engages with the output provided by an answering machine, and provides branches to route the contact accordingly.

## Parameter object
<a name="checkoutboundcallstatus-parameter"></a>

```
{
 
}
```

## Execution results and conditions
<a name="checkoutboundcallstatus-results"></a>
+ "CallAnswered" if the call has been answered by a person.
+ "VoicemailBeep" if Connect Customer identifies that the call ended in a voice mail and it detects a beep.
+ "VoicemailNoBeep" if Connect Customer identifies that call ended in a voicemail, but it doesn't detect a beep, or the beep is unknown.
+ "NotDetected" if Connect Customer could not detect whether there is a voicemail. This happens when Connect Customer is unable to make a positive determination of whether a call was answered by a live voice or an answering machine. Typical situations that result in this state include long silences or excessive background noise.

Conditions are supported, but only the "Equals" operator is supported. "CallAnswered", "VoicemailBeep" , "VoicemailNoBeep" and "NotDetected" are the only supported operands.

## Errors
<a name="checkoutboundcallstatus-errors"></a>
+ NoMatchingError if no condition matches.

## Restrictions
<a name="checkoutboundcallstatus-restrictions"></a>

This action works with [Connect Customer outbound campaigns](https://docs.aws.amazon.com/connect/latest/adminguide/enable-outbound-campaigns.html) only. 

## Corresponding block in the UI
<a name="checkoutboundcallstatus-ui"></a>

[Check call progress](https://docs.aws.amazon.com/connect/latest/adminguide/check-call-progress.html) 

<!-- END AWS SOURCE PAGE 0077 -->

<!-- BEGIN AWS SOURCE PAGE 0078 -->
<!-- Navigation title: CheckVoiceId -->
<!-- Navigation path: 4.3.3.4 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-checkvoiceid.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-checkvoiceid.md -->
<!-- Raw bytes: 2607 -->
<!-- Raw SHA-256: 218cd4be277f93bf58813fa6e926e1cdaf1ce593346e6a28e42ac2346d9f5732 -->



# CheckVoiceId
<a name="flow-control-actions-checkvoiceid"></a>

Checks the enrollment status, voice authentication or fraud detection results of the voice analysis returned by Voice ID. 

## Parameter object
<a name="checkvoiceid-parameter"></a>

```
{
 "CheckVoiceIdOption": "enrollmentStatus"
}
```

```
{
 "CheckVoiceIdOption": "voiceAuthentication"
}
```

```
{
 "CheckVoiceIdOption": "fraudDetection"
}
```

## Execution results and conditions
<a name="checkvoiceid-results"></a>

The checkVoiceId action returns results of the voice analysis and the status returned by Voice ID. The following is returned when CheckVoiceIdOption input is set as: 
+ **enrollmentStatus**: 
  + **Enrolled**: The caller is enrolled in voice authentication.
  + **Not enrolled**: The caller has not yet been enrolled in voice authentication. When this status is returned, for example, you may want to directly route the call to an agent for enrollment.
  + **Opted out**: The caller has opted out of voice authentication.

  You are not charged for checking enrollment status. 
+ **voiceAuthentication**:
  + **Authenticated**: The caller's identity has been verified. That is, the authentication score is greater than or equal to the threshold (default threshold of 90 or your custom threshold).
  + **Not authenticated**: The authentication score is lower than threshold that you configured.
  + **Inconclusive**: Unable to analyze a caller's speech for authentication. This is usually because Voice ID did not get the required 10 seconds to provide a result for authentication. 
  + **Not enrolled**: The caller has not yet been enrolled in voice authentication. When this status is returned, for example, you may want to directly route the call to an agent for enrollment.
  + **Opted out**: The caller has opted out of voice authentication.

  You are not charged if the result is **Inconclusive**, **Not enrolled** or **Opted out**.
+ **fraudDetection**: 
  + **High risk**: The risk score meets or exceeds the set threshold.
  + **Low risk**: The risk score did not meet the set threshold.
  + **Inconclusive**: Unable to analyze a caller's voice for detection of fraudsters in a watchlist.

## Errors
<a name="checkvoiceid-errors"></a>
+ NoMatchingError if no condition matches.

## Restrictions
<a name="checkvoiceid-restrictions"></a>

Only supported for voice channel. If used with the chat or task channels, the action takes the **Error** branch. 

## Corresponding block in the UI
<a name="checkvoiceid-ui"></a>

[Check Voice ID](https://docs.aws.amazon.com/connect/latest/adminguide/check-voice-id.html) 

<!-- END AWS SOURCE PAGE 0078 -->

<!-- BEGIN AWS SOURCE PAGE 0079 -->
<!-- Navigation title: Compare -->
<!-- Navigation path: 4.3.3.5 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-compare.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-compare.md -->
<!-- Raw bytes: 779 -->
<!-- Raw SHA-256: d2bd4f03eaf669c4ca00dfb79ada662308f3cddb95c1240e24e8c5297ba84e19 -->



# Compare
<a name="flow-control-actions-compare"></a>

Allows comparisons against the specified value. 

## Parameter object
<a name="compare-parameter"></a>

```
{
  "ComparisonValue": Any **single** JSONPath identifier that is valid for the flow data object
}
```

## Execution results and conditions
<a name="compare-results"></a>

The value specified for comparison. This can be used for conditions.

## Errors
<a name="compare-errors"></a>
+ NoMatchingCondition - if no other Condition matches. 

## Restrictions
<a name="compare-restrictions"></a>

This action is available in every type of flow. 

## Corresponding block in the UI
<a name="compare-ui"></a>

[Check contact attributes](https://docs.aws.amazon.com/connect/latest/adminguide/check-contact-attributes.html) 

<!-- END AWS SOURCE PAGE 0079 -->

<!-- BEGIN AWS SOURCE PAGE 0080 -->
<!-- Navigation title: DistributeByPercentage -->
<!-- Navigation path: 4.3.3.6 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-distributebypercentage.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-distributebypercentage.md -->
<!-- Raw bytes: 1230 -->
<!-- Raw SHA-256: 5d001156d2e8c43f73ecb33591f61c6032d0f3d44ee02e89d8703cfb1444217d -->



# DistributeByPercentage
<a name="flow-control-actions-distributebypercentage"></a>

Returns a random number between 1 and 100 (inclusive) as its result, allowing comparisons against it. 

## Parameter object
<a name="distributebypercentage-parameter"></a>

```
{
                
}
```

## Results and conditions
<a name="distributebypercentage-results"></a>

A number between 1 and 100, inclusive, chosen randomly. Comparisons are supported, but they must be a chain of NumericLessThan comparisons, with each subsequent comparison checking the previous value, plus the percentage that is desired to go down this next action, and no Comparison comparing a value larger than 100.

## Errors
<a name="distributebypercentage-errors"></a>
+ NoMatchingCondition if no Condition matches. This is the default option in the flow editor.

## Restrictions
<a name="distributebypercentage-restrictions"></a>

This action is available in inbound flows, transfer flows, and customer queue flows. It is not available to hold flows or to whisper flows. 

## Corresponding block in the UI
<a name="distributebypercentage-ui"></a>

[Distribute by percentage](https://docs.aws.amazon.com/connect/latest/adminguide/distribute-by-percentage.html) 

<!-- END AWS SOURCE PAGE 0080 -->

<!-- BEGIN AWS SOURCE PAGE 0081 -->
<!-- Navigation title: EndFlowExecution -->
<!-- Navigation path: 4.3.3.7 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-endflowexecution.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-endflowexecution.md -->
<!-- Raw bytes: 964 -->
<!-- Raw SHA-256: 72ed79dd438e8c39d66cf63bd258bd66b7c3e1c3a66198c582cd6befe988b4d9 -->



# EndFlowExecution
<a name="flow-control-actions-endflowexecution"></a>

Finishes flow, but does not explicitly disconnect the participant. The participant may be disconnected by contact logic after this. For example, if a flow ends before the contact is put into queue, ending the flow results in the contact being ended. 

## Parameter object
<a name="endflowexecution-parameter"></a>

```
{
   
}
```

## Results and conditions
<a name="endflowexecution-results"></a>

None. No conditions are supported.

## Errors
<a name="endflowexecution-errors"></a>

None. This is always a terminal action.

## Restrictions
<a name="endflowexecution-restrictions"></a>

This action is available only in whisper flows and customer queue flows. It is not available in flows, hold flows, or transfer flows. 

## Corresponding block in the UI
<a name="endflowexecution-ui"></a>

[End flow / Resume](https://docs.aws.amazon.com/connect/latest/adminguide/end-flow-resume.html) 

<!-- END AWS SOURCE PAGE 0081 -->

<!-- BEGIN AWS SOURCE PAGE 0082 -->
<!-- Navigation title: GetMetricData -->
<!-- Navigation path: 4.3.3.8 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-getmetricdata.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-getmetricdata.md -->
<!-- Raw bytes: 1437 -->
<!-- Raw SHA-256: 79bd71723876ee4178a6077f555efef888f3fd55fd1607e2d3134b3e2a3de7e6 -->



# GetMetricData
<a name="flow-control-actions-getmetricdata"></a>

Loads real time queue metrics for the queue specified by queue ID, agent ID (for agent queues), or the target queue, and makes them available on the flow run data. May be extended in the future to allow getting historical metric data in addition to current metric data, and to getting agent metrics in addition to queue metrics. 

## Parameter object
<a name="getmetricdata-parameter"></a>

```
{ 
  "QueueId": [Optional] A queue ID or queue ARN. If AgentId is specified, this may not be specified. *Dynamic values are supported*,
  "AgentId": [Optional] An agent ID or agent ARN, representing an agent queue. If QueueId is specified, this may not be specified. *Dynamic values are supported*
  "QueueChannel": [Optional] Either "Voice" or "Chat". Can be set dynamically. Determines the channel for which metrics are returned. If not specified, metrics are returned for all channels.
}
```

## Execution results and conditions
<a name="getmetricdata-results"></a>

None. No conditions are supported.

## Errors
<a name="getmetricdata-errors"></a>
+ NoMatchingError - if no other Error matches.

## Restrictions
<a name="getmetricdata-restrictions"></a>

This action is available in every type of flow. 

## Corresponding block in the UI
<a name="getmetricdata-ui"></a>

[Get queue metrics](https://docs.aws.amazon.com/connect/latest/adminguide/get-queue-metrics.html) 

<!-- END AWS SOURCE PAGE 0082 -->

<!-- BEGIN AWS SOURCE PAGE 0083 -->
<!-- Navigation title: Loop -->
<!-- Navigation path: 4.3.3.9 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-loop.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-loop.md -->
<!-- Raw bytes: 1020 -->
<!-- Raw SHA-256: c8fe68ab57e242b50960e52ba2cbde1d5f6070121fe90dc882bcce0f27b562d4 -->



# Loop
<a name="flow-control-actions-loop"></a>

When the same action (the same Action Identifier) is run multiple times, this block returns a result of "NotDone" a number of times equal to the specified loop count, then "Done" once, then reset. 

## Parameter object
<a name="loop-parameter"></a>

```
{
    "LoopCount": Number of times to loop, must be between 0 and 100 (inclusive). Must either be fully static or fully dynamic.
}
```

## Execution results and conditions
<a name="loop-results"></a>

"ContinueLooping" if the loop should continue. "DoneLooping" if the loop should finish. Conditions are supported, there must be a Condition provided for Equals ContinueLooping and for Equals DoneLooping, and no other Conditions can be specified.

## Errors
<a name="loop-errors"></a>

None.

## Restrictions
<a name="loop-restrictions"></a>

This is supported in every type of flow. 

## Corresponding block in the UI
<a name="loop-ui"></a>

[Loop](https://docs.aws.amazon.com/connect/latest/adminguide/loop.html) 

<!-- END AWS SOURCE PAGE 0083 -->

<!-- BEGIN AWS SOURCE PAGE 0084 -->
<!-- Navigation title: StartVoiceIdStream -->
<!-- Navigation path: 4.3.3.10 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-startvoiceidstream.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-startvoiceidstream.md -->
<!-- Raw bytes: 901 -->
<!-- Raw SHA-256: a522e521ba5e7d9ff6b1034fd30739fd3a703999439808874300114d10822577 -->



# StartVoiceIdStream
<a name="flow-control-actions-startvoiceidstream"></a>

Sends audio to Connect Customer Voice ID to verify the caller's identity and match against fraudsters in watchlist, as soon as the call is connected to a flow.

## Parameter object
<a name="startvoiceidstream-parameter"></a>

```
{
 
}
```

## Execution results and conditions
<a name="startvoiceidstream-results"></a>

None. No conditions are supported. 

## Errors
<a name="startvoiceidstream-errors"></a>
+ NoMatchingError if no condition matches.

## Restrictions
<a name="startvoiceidstream-restrictions"></a>

Only supported for the voice channel. If used with the chat or task channels, the action takes the **Error** branch. Not supported in hold flows.

## Corresponding block in the UI
<a name="startvoiceidstream-ui"></a>

[Set Voice ID](https://docs.aws.amazon.com/connect/latest/adminguide/set-voice-id.html) 

<!-- END AWS SOURCE PAGE 0084 -->

<!-- BEGIN AWS SOURCE PAGE 0085 -->
<!-- Navigation title: TransferToFlow -->
<!-- Navigation path: 4.3.3.11 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-transfertoflow.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-transfertoflow.md -->
<!-- Raw bytes: 883 -->
<!-- Raw SHA-256: 1dc38d3b57689d2f28f2a4ac051bdbdef71fe1d8501c4d7e7ad29d329e15997c -->



# TransferToFlow
<a name="flow-control-actions-transfertoflow"></a>

Execution jumps to a different flow, and continues running at that flow's beginning. 

## Parameter object
<a name="transfertoflow-parameter"></a>

```
{
    "ContactFlowId": A flow ID or flow ARN. *Must be either fully static or a single valid JSONPath identifier*
}
```

## Execution results and conditions
<a name="transfertoflow-results"></a>

None.

## Errors
<a name="transfertoflow-errors"></a>
+ NoMatchingError - if no other Error matches.

## Restrictions
<a name="transfertoflow-restrictions"></a>

This action is available in inbound flows and transfer flows. It is not available to hold flows, customer queue flows, or whisper flows. 

## Corresponding block in the UI
<a name="transfertoflow-ui"></a>

[Transfer to flow](https://docs.aws.amazon.com/connect/latest/adminguide/transfer-to-flow.html) 

<!-- END AWS SOURCE PAGE 0085 -->

<!-- BEGIN AWS SOURCE PAGE 0086 -->
<!-- Navigation title: UpdateFlowAttributes -->
<!-- Navigation path: 4.3.3.12 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-updateflowattributes.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-updateflowattributes.md -->
<!-- Raw bytes: 1048 -->
<!-- Raw SHA-256: d1968251bc2049a6c36d6918175a2af93c3f319b0c73881bd6f58aca6d18a639 -->



# UpdateFlowAttributes
<a name="flow-control-actions-updateflowattributes"></a>

Sets a collection of attributes on the current flow. These attributes are not carried over to the subsequent flows. With this type of operation, either all attributes are set or none are set.

## Parameter object
<a name="updateflowattributes-parameter"></a>

```
{
    ""FlowAttributes": { An Object that holds the attributes to be set. Keys are of type String, Values are of type FlowAttribute
        "Type": {
            FlowAttribute" : "Value"
        }
    }
}
```

## Results and conditions
<a name="updateflowattributes-results"></a>

None. No conditions are supported.

## Errors
<a name="updateflowattributes-errors"></a>

None.

## Restrictions
<a name="updateflowloggingbehavior-restrictions"></a>

This action is supported on all channels and in all flow types. 

## Corresponding block in the UI
<a name="updateflowloggingbehavior-ui"></a>

[Set contact attributes](https://docs.aws.amazon.com/connect/latest/adminguide/set-contact-attributes.html) 

<!-- END AWS SOURCE PAGE 0086 -->

<!-- BEGIN AWS SOURCE PAGE 0087 -->
<!-- Navigation title: UpdateFlowLoggingBehavior -->
<!-- Navigation path: 4.3.3.13 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-updateflowloggingbehavior.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-updateflowloggingbehavior.md -->
<!-- Raw bytes: 955 -->
<!-- Raw SHA-256: e38cd5363bc305c3f030c5250d6d3fcfc919a57419ee6f2d02519a535ad58ded -->



# UpdateFlowLoggingBehavior
<a name="flow-control-actions-updateflowloggingbehavior"></a>

Enables or disables flow logging. If this is a flow, this same behavior remains unless it is overridden for the rest of the contact segment. It is also automatically inherited by new segments in the chain. 

## Parameter object
<a name="updateflowloggingbehavior-parameter"></a>

```
{ 
  "FlowLoggingBehavior": One of [Enabled,Disabled]. *Dynamic values are not supported*
}
```

## Results and conditions
<a name="updateflowloggingbehavior-results"></a>

None. No conditions are supported.

## Errors
<a name="updateflowloggingbehavior-errors"></a>

None.

## Restrictions
<a name="updateflowloggingbehavior-restrictions"></a>

This action is available in every type of flow. 

## Corresponding block in the UI
<a name="updateflowloggingbehavior-ui"></a>

[Set logging behavior](https://docs.aws.amazon.com/connect/latest/adminguide/set-logging-behavior.html) 

<!-- END AWS SOURCE PAGE 0087 -->

<!-- BEGIN AWS SOURCE PAGE 0088 -->
<!-- Navigation title: UpdateRoutingCriteria -->
<!-- Navigation path: 4.3.3.14 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-updateroutingcriteria.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-updateroutingcriteria.md -->
<!-- Raw bytes: 2487 -->
<!-- Raw SHA-256: 2825bd91343e88b4e8b4363f73904e3694a2a355465ad8d52237528237db1bf6 -->



# UpdateRoutingCriteria
<a name="flow-control-actions-updateroutingcriteria"></a>

Sets the routing criteria for the contact. 

## Parameter object
<a name="updateroutingcriteria-parameter"></a>

```
{
    "RoutingCriteria": { Required. RoutingCriteria is a JSON object.
            "Steps": [{  Required. List of routing steps. When Connect Customer not find an available agent meeting the requirements in a step for a given step duration, the routing criteria will move on to the next step sequentially until a join is completed with an agent. When all steps are exhausted, the contact will be offered to any agent in the queue.  May be set statically or dynamically
                "Expression": { Required. An object to specify the expression of a routing step. It is a tagged union to specify expression for a routing step.
                    "AttributeCondition": {An object to specify the predefined attribute condition.
                        "Name": The name of predefined attribute. It is a string and has length constraints between 1-64.
                        "Value": The value of predefined attribute. It is a string and has length constraints between 1-64.
                        "ProficiencyLevel": The proficiency level of the condition. It is a float value. Valid values are: 1.0, 2.0, 3.0, 4.0 and 5.0
                        "ComparisonOperator": The operator of the condition. It is a string. Valid values: NumberGreaterOrEqualTo
                    }
                   "AndExpression": [List of routing expressions (attribute conditions) which will be AND-ed together.]
                },
                "Expiry": { An object to specify the expiration of a routing step.
                    "DurationInSeconds": The number of seconds to wait before expiring the routing step. Can be set only statically
                }
            }]
        }
}
```

## Results and conditions
<a name="updateroutingcriteria-results"></a>

None. No conditions are supported.

## Errors
<a name="updateroutingcriteria-errors"></a>

NoMatchingError - if no other Error matches.

## Restrictions
<a name="updateroutingcriteria-restrictions"></a>

This action is supported on all channels and in only in Inbound flow, Customer Queue flow, Transfer to Agent flow, and Transfer to Queue flow types.

## Corresponding block in the UI
<a name="updateroutingcriteria-ui"></a>

[Set routing criteria](https://docs.aws.amazon.com/connect/latest/adminguide/set-routing-criteria.html) 

<!-- END AWS SOURCE PAGE 0088 -->

<!-- BEGIN AWS SOURCE PAGE 0089 -->
<!-- Navigation title: Wait -->
<!-- Navigation path: 4.3.3.15 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-wait.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/flow-control-actions-wait.md -->
<!-- Raw bytes: 1570 -->
<!-- Raw SHA-256: e25b31683019bb50ff2e7b2b6a233442b8c8f166cd8699e7e27d925b34fb9658 -->



# Wait
<a name="flow-control-actions-wait"></a>

Pauses the flow for a specified duration, or until a specified event happens, whichever happens first. 

## Parameter object
<a name="wait-parameter"></a>

```
{
    "TimeoutSeconds": The amount of time to wait before the action finishes with the "WaitCompleted" result. This can be either statically defined, or a single valid JSONPath identifier. If defined statically, this must be a positive integer value no greater than 604800 (seven days),
    "Events": An optional list of all events that can trigger an interrupt. The supported events currently are "CustomerReturned" and "BotParticipantDisconnected". This must be defined statically.
  
}
```

## Execution results and conditions
<a name="wait-results"></a>

If an event interrupts the wait, the run result is the event that interrupted. If no event interrupts the Wait and the time elapses, the run result is WaitCompleted. Conditions are supported, but only the "Equals" operator is supported. "WaitCompleted" is always required operand, and every specified event is also required to be present as a condition operand.

## Errors
<a name="wait-errors"></a>
+ NoMatchingError - If no other Error matches.
+ ParticipantNotFound - The supported event currently is "BotParticipantDisconnected".

## Restrictions
<a name="wait-restrictions"></a>

This is supported in every type of flow, but is supported only by the chat channel. 

## Corresponding block in the UI
<a name="wait-ui"></a>

[Wait](https://docs.aws.amazon.com/connect/latest/adminguide/wait.html) 

<!-- END AWS SOURCE PAGE 0089 -->

<!-- BEGIN AWS SOURCE PAGE 0090 -->
<!-- Navigation title: Interactions -->
<!-- Navigation path: 4.3.4 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/interactions.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/interactions.md -->
<!-- Raw bytes: 873 -->
<!-- Raw SHA-256: 58b647a69d2fbce0b1fe56b7f9be564da41d249db4504d07d24344aac492c699 -->



# Interactions in the Connect Customer Flow language
<a name="interactions"></a>

Interactions actions have side effects, but they don't require a contact or a participant. They include actions such as invoking an AWS Lambda function. They generally work in every circumstance.

**Topics**
+ [AssociateContactToCustomerProfile](interactions-associatecontacttocustomerprofile.md)
+ [CreateCallbackContact](interactions-createcallbackcontact.md)
+ [CreateCustomerProfile](interactions-createcustomerprofile.md)
+ [InvokeLambdaFunction](interactions-invokelambdafunction.md)
+ [GetCustomerProfile](interactions-getcustomerprofile.md)
+ [GetCustomerProfileObject](interactions-getcustomerprofileobject.md)
+ [GetCalculatedAttributesForCustomerProfile](interactions-getcalculatedattributesforcustomerprofile.md)
+ [UpdateCustomerProfile](interactions-updatecustomerprofile.md)

<!-- END AWS SOURCE PAGE 0090 -->

<!-- BEGIN AWS SOURCE PAGE 0091 -->
<!-- Navigation title: AssociateContactToCustomerProfile -->
<!-- Navigation path: 4.3.4.1 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/interactions-associatecontacttocustomerprofile.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/interactions-associatecontacttocustomerprofile.md -->
<!-- Raw bytes: 1131 -->
<!-- Raw SHA-256: 78c783cb670e06cb3308788ac3af2868601814f66507c416c24ada1f8740882f -->



# AssociateContactToCustomerProfile
<a name="interactions-associatecontacttocustomerprofile"></a>

Associate a contact to a customer profile. Customer Profiles must be enabled for your Connect Customer instance.

See [AddProfileKey](https://docs.aws.amazon.com/customerprofiles/latest/APIReference/API_AddProfileKey.html) in the *Connect Customer Customer Profiles API Reference*.

## Parameter object
<a name="associatecontacttocustomerprofile-parameter"></a>

A `ProfileId` and `ContactId` must be present.

```
{
    "ProfileRequestData": {
        "ProfileId": Profile being associated
        "ContactId": ContactId being associated
    },
   "ProfileResponseData": {
       None.
   }
}
```

## Results and conditions
<a name="associatecontacttocustomerprofile-results"></a>

None. Conditions are not supported.

## Errors
<a name="associatecontacttocustomerprofile-errors"></a>
+ NoMatchingError - if no other Error matches.

## Corresponding block in the UI
<a name="associatecontacttocustomerprofile-ui"></a>

[Customer profiles block](https://docs.aws.amazon.com/connect/latest/adminguide/customer-profiles-block.html) 

<!-- END AWS SOURCE PAGE 0091 -->

<!-- BEGIN AWS SOURCE PAGE 0092 -->
<!-- Navigation title: CreateCallbackContact -->
<!-- Navigation path: 4.3.4.2 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/interactions-createcallbackcontact.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/interactions-createcallbackcontact.md -->
<!-- Raw bytes: 2802 -->
<!-- Raw SHA-256: a45b08337da2bf7e443796960b515ed1eb9432296d8408574a2d9c08edaa3a6c -->



# CreateCallbackContact
<a name="interactions-createcallbackcontact"></a>

Creates a new callback contact. If no customer number is specified, and this is run in context of a contact, the contact's CustomerCallbackNumber is used as the customer number. If you specify a ContactFlowId, then InitialCallDelaySeconds parameter is ignored.

## Parameter object
<a name="createcallbackcontact-parameter"></a>

```
{
    "QueueId": [Optional] A queue ID or queue ARN. The callback contact is routed with this queue, or if this is not specified, the contact's current TargetQueue. Must be specified fully statically or with a single valid JSONPath identifier.
    "AgentId": [Optional] An agent ID or agent ARN, representing an agent queue. If QueueId is specified, this may not be specified. This must be either defined fully statically or as a single valid JSONPath identifier.
    "InitialCallDelaySeconds": The amount of time, in seconds, to wait at a minimum before routing the callback contact. This gives the customer enough time to end their existing contact before being called back. Must be larger than 0, no greater than 259,200 (three days), and an integer. Must be defined statically.
    "MaximumConnectionAttempts": The number of attempts at a maximum to connect this contact to a customer, if the callback is not answered. Must be larger than zero, and an integer. Must be defined statically.
    "RetryDelaySeconds": The minimum amount of time to wait, in seconds, between an unanswered callback attempt is made and the next attempt to reach the customer. Must be larger than 0, no greater than 259,200 (three days), and an integer. Must be defined statically.
    "ContactFlowId": [Optional] A contactFlow ID or contactFlow ARN. Callback contact created will execute this flow post creation, if specified. This must be either defined fully statically or as a single valid JSONPath identifier.
    "CallerId": [Optional] A caller ID representing the phone number to use for the callback. This is what the customer sees when dialed. Must be a valid phone number claimed in your Connect Customer instance. This must be either defined fully statically or as a single valid JSONPath identifier.
}
```

## Results and conditions
<a name="createcallbackcontact-results"></a>

None. No conditions are supported. 

## Errors
<a name="createcallbackcontact-errors"></a>
+ NoMatchingError - if no other Error matches.

## Restrictions
<a name="createcallbackcontact-restrictions"></a>

This action is supported in contact flows, transfer flows, and customer queue flows. It is not supported in whisper flows or hold flows.

## Corresponding block in the UI
<a name="createcallbackcontact-ui"></a>

[Set callback number](https://docs.aws.amazon.com/connect/latest/adminguide/set-callback-number.html) 

<!-- END AWS SOURCE PAGE 0092 -->

<!-- BEGIN AWS SOURCE PAGE 0093 -->
<!-- Navigation title: CreateCustomerProfile -->
<!-- Navigation path: 4.3.4.3 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/interactions-createcustomerprofile.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/interactions-createcustomerprofile.md -->
<!-- Raw bytes: 3999 -->
<!-- Raw SHA-256: 9212d0dd6f7a54b61bc52647087440a004b506a8509941ac04cea7f7bd17f72a -->



# CreateCustomerProfile
<a name="interactions-createcustomerprofile"></a>

Create a customer profile. Customer Profiles must be enabled for your Connect Customer instance.

See [CreateProfile](https://docs.aws.amazon.com/customerprofiles/latest/APIReference/API_CreateProfile.html) in the *Connect Customer Customer Profiles API Reference*.

## Parameter object
<a name="createcustomerprofile-parameter"></a>

```
{
"ProfileRequestData": {
    All of these fields are optional.
        "FirstName",
        "MiddleName",
        "LastName",
        "PhoneNumber",
        "EmailAddress",
        "AccountNumber",
        "AdditionalInformation",
        "PartyType",
        "BusinessName",
        "BirthDate",
        "Gender",
        "MobilePhoneNumber",
        "HomePhoneNumber",
        "BusinessPhoneNumber",
        "BusinessEmailAddress",
        "Address1",
        "Address2",
        "Address3",
        "Address4",
        "City",
        "County",
        "Country",
        "PostalCode",
        "Province",
        "State",
        "ShippingAddress1",
        "ShippingAddress2",
        "ShippingAddress3",
        "ShippingAddress4",
        "ShippingCity",
        "ShippingCounty",
        "ShippingCountry",
        "ShippingPostalCode",
        "ShippingProvince",
        "ShippingState",
        "MailingAddress1",
        "MailingAddress2",
        "MailingAddress3",
        "MailingAddress4",
        "MailingCity",
        "MailingCounty",
        "MailingCountry",
        "MailingPostalCode",
        "MailingProvince",
        "MailingState",
        "BillingAddress1",
        "BillingAddress2",
        "BillingAddress3",
        "BillingAddress4",
        "BillingCity",
        "BillingCounty",
        "BillingCountry",
        "BillingPostalCode",
        "BillingProvince",
        "BillingState",
        "Attributes.x"
    },
   "ProfileResponseData": {
       All of these fields are optional.
       Newly created profile ID is persisted under the Customer -> ProfileID attribute + $.Customer.ProfileId
        "FirstName",
        "MiddleName",
        "LastName",
        "PhoneNumber",
        "EmailAddress",
        "AccountNumber",
        "AdditionalInformation",
        "PartyType",
        "BusinessName",
        "BirthDate",
        "Gender",
        "MobilePhoneNumber",
        "HomePhoneNumber",
        "BusinessPhoneNumber",
        "BusinessEmailAddress",
        "Address1",
        "Address2",
        "Address3",
        "Address4",
        "City",
        "County",
        "Country",
        "PostalCode",
        "Province",
        "State",
        "ShippingAddress1",
        "ShippingAddress2",
        "ShippingAddress3",
        "ShippingAddress4",
        "ShippingCity",
        "ShippingCounty",
        "ShippingCountry",
        "ShippingPostalCode",
        "ShippingProvince",
        "ShippingState",
        "MailingAddress1",
        "MailingAddress2",
        "MailingAddress3",
        "MailingAddress4",
        "MailingCity",
        "MailingCounty",
        "MailingCountry",
        "MailingPostalCode",
        "MailingProvince",
        "MailingState",
        "BillingAddress1",
        "BillingAddress2",
        "BillingAddress3",
        "BillingAddress4",
        "BillingCity",
        "BillingCounty",
        "BillingCountry",
        "BillingPostalCode",
        "BillingProvince",
        "BillingState",
        "Attributes.x"
}
```

## Results and conditions
<a name="createcustomerprofile-results"></a>

None. Conditions are not supported. If an error does not occur, the response's attributes are available dynamically under the `$.Customer` path based on the attributes included in `ProfileResponseData`.

## Errors
<a name="createcustomerprofile-errors"></a>
+ NoMatchingError - if no other Error matches.

## Corresponding block in the UI
<a name="createcustomerprofile-ui"></a>

[Customer profiles block](https://docs.aws.amazon.com/connect/latest/adminguide/customer-profiles-block.html) 

<!-- END AWS SOURCE PAGE 0093 -->

<!-- BEGIN AWS SOURCE PAGE 0094 -->
<!-- Navigation title: InvokeLambdaFunction -->
<!-- Navigation path: 4.3.4.4 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/interactions-invokelambdafunction.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/interactions-invokelambdafunction.md -->
<!-- Raw bytes: 1933 -->
<!-- Raw SHA-256: 39d5aa7ceb192e273a63058c75a5fe4529fd5f2f170582e3b9fe7b52839f3239 -->



# InvokeLambdaFunction
<a name="interactions-invokelambdafunction"></a>

Invokes an AWS Lambda function with a collection of optional parameters. This AWS Lambda function is also given a copy of the flow run data if there is an associated contact with the flow. 

## Parameter object
<a name="invokelambdafunction-parameter"></a>

```
{
    "LambdaFunctionARN": The ARN of the AWS Lambda function to be invoked. May be defined statically or dynamically. 
    "InvocationTimeLimitSeconds": The number of seconds to wait for a response from the AWS Lambda function. Must be greater than 0, no larger than 8, and an integer. Must be set statically. 
    "InvocationType": Specifies the invocation type, allowed values: "SYNCHRONOUS" | "ASYNCHRONOUS".
    "LambdaInvocationAttributes" { A map of additional data to send to the AWS Lambda function when invoking it. Keys and values may be set statically or dynamically.
    }
    "ResponseValidation": {
      "ResponseType": "STRING_MAP" or "JSON", If response validation is set to STRING_MAP, then the Lambda function should return a flat object of key/value pairs of the string type. Otherwise, if response validation is set to JSON, the Lambda function can return any valid JSON, including nested JSON. Must be set statically.
    }
}
```

## Results and conditions
<a name="invokelambdafunction-results"></a>

None. Conditions are not supported. If an error does not occur, the response's attributes are available dynamically under the $.External path. 

## Errors
<a name="invokelambdafunction-errors"></a>
+ NoMatchingError - if no other Error matches.

## Restrictions
<a name="invokelambdafunction-restrictions"></a>

None. This action is supported by all channels and in all types of flows.

## Corresponding block in the UI
<a name="invokelambdafunction-ui"></a>

[AWS Lambda function](https://docs.aws.amazon.com/connect/latest/adminguide/invoke-lambda-function-block.html) 

<!-- END AWS SOURCE PAGE 0094 -->

<!-- BEGIN AWS SOURCE PAGE 0095 -->
<!-- Navigation title: GetCustomerProfile -->
<!-- Navigation path: 4.3.4.5 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/interactions-getcustomerprofile.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/interactions-getcustomerprofile.md -->
<!-- Raw bytes: 3423 -->
<!-- Raw SHA-256: 2c5eb07fac5b4eabdfc75fcca4023111603a6f746a96d598d8cbac1bc9de1eb4 -->



# GetCustomerProfile
<a name="interactions-getcustomerprofile"></a>

Retrieve a customer profile based any search identifier, up to five total. Customer Profiles must be enabled for your Connect Customer instance.

See [SearchProfiles](https://docs.aws.amazon.com/customerprofiles/latest/APIReference/API_SearchProfiles.html) in the *Connect Customer Customer Profiles API Reference*.

## Parameter object
<a name="getcustomerprofile-parameter"></a>

At least one search identifier must be present.

```
{
    "ProfileRequestData": {
        Requires either IdentiferName and IdentifierValue, or SearchCriteria.
       
        "IdentifierName": Name to search for profiles with one identifier,
        "IdentiferValue": Value to search for profiles with one identifier,
        
        "SearchCriteria": [
            {
                "IdentifierName": Name to search for profiles with multiple identifiers,
                "IdentifierValue": Value to search for profiles with multiple identifiers
            }
        ],
        Required when using SearchCriteria
        "LogicalOperator": AND or OR
        
    },
   "ProfileResponseData": {
       All of these fields are optional.
       Newly created profile ID is persisted under the Customer -> ProfileID attribute + $.Customer.ProfileId
        "FirstName",
        "MiddleName",
        "LastName",
        "PhoneNumber",
        "EmailAddress",
        "AccountNumber",
        "AdditionalInformation",
        "PartyType",
        "BusinessName",
        "BirthDate",
        "Gender",
        "MobilePhoneNumber",
        "HomePhoneNumber",
        "BusinessPhoneNumber",
        "BusinessEmailAddress",
        "Address1",
        "Address2",
        "Address3",
        "Address4",
        "City",
        "County",
        "Country",
        "PostalCode",
        "Province",
        "State",
        "ShippingAddress1",
        "ShippingAddress2",
        "ShippingAddress3",
        "ShippingAddress4",
        "ShippingCity",
        "ShippingCounty",
        "ShippingCountry",
        "ShippingPostalCode",
        "ShippingProvince",
        "ShippingState",
        "MailingAddress1",
        "MailingAddress2",
        "MailingAddress3",
        "MailingAddress4",
        "MailingCity",
        "MailingCounty",
        "MailingCountry",
        "MailingPostalCode",
        "MailingProvince",
        "MailingState",
        "BillingAddress1",
        "BillingAddress2",
        "BillingAddress3",
        "BillingAddress4",
        "BillingCity",
        "BillingCounty",
        "BillingCountry",
        "BillingPostalCode",
        "BillingProvince",
        "BillingState",
        "Attributes.x"
}
```

## Results and conditions
<a name="getcustomerprofile-results"></a>

None. Conditions are not supported. If an error does not occur, the response's attributes are available dynamically under the `$.Customer` path based on the attributes included in `ProfileResponseData`.

## Errors
<a name="getcustomerprofile-errors"></a>
+ MultipleFoundError - if multiple profiles were found for the associated profile search key.
+ NoneFoundError - if no profiles were found for the associated profile search key.
+ NoMatchingError - if no other Error matches.

## Corresponding block in the UI
<a name="getcustomerprofile-ui"></a>

[Customer profiles block](https://docs.aws.amazon.com/connect/latest/adminguide/customer-profiles-block.html) 

<!-- END AWS SOURCE PAGE 0095 -->

<!-- BEGIN AWS SOURCE PAGE 0096 -->
<!-- Navigation title: GetCustomerProfileObject -->
<!-- Navigation path: 4.3.4.6 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/interactions-getcustomerprofileobject.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/interactions-getcustomerprofileobject.md -->
<!-- Raw bytes: 4391 -->
<!-- Raw SHA-256: af3516d805d57e2b684b492a0f33073a3d5e5027ae35dbb396bb9c83a80733b5 -->



# GetCustomerProfileObject
<a name="interactions-getcustomerprofileobject"></a>

Retrieve a customer profile object of the desired type, based on recency or any search identifier. Customer Profiles must be enabled for your Connect Customer instance.

See [ListProfileObjects](https://docs.aws.amazon.com/customerprofiles/latest/APIReference/API_ListProfileObjects.html) in the *Connect Customer Customer Profiles API Reference*.

## Parameter object
<a name="getcustomerprofileobject-parameter"></a>

A `ProfileId` and `ObjectType` must be present. Either `UseLatest`, or `IdentifierName` and `IdentifierValue` must be present.

```
{
    "ProfileRequestData": {
        "ProfileId": Profile owning the object,
        "ObjectType": Type of object being retrieved,
        
        "IdentifierName": Optional name of search identifier,
        "IdentifierValue": Optional value of search identifier,
        "UseLatest": true / false 
    },
   "ProfileResponseData": {
       All of these fields are optional.
       Asset ID, if a single asset is found, is always persisted under the Customer -> Asset -> AssetID attribute + $.Customer.Asset.AssetId
       Order ID, if a single order is found, is always persisted under the Customer -> Order -> OrderId attribute + $.Customer.Order.OrderId
       Case ID, if a single case is found, is always persisted under the Customer -> Case -> CaseID attribute + $.Customer.Case.CaseId
        "AssetAssetId",
        "AssetProfileId",
        "AssetAssetName",
        "AssetSerialNumber",
        "AssetModelNumber",
        "AssetModelName",
        "AssetProductSKU",
        "AssetPurchaseDate",
        "AssetUsageEndDate",
        "AssetStatus",
        "AssetPrice",
        "AssetQuantity",
        "AssetDescription",
        "AssetAdditionalInformation",
        "AssetDataSource",
        "AssetAttributes.x",
        "OrderOrderId",
        "OrderProfileId",
        "OrderCustomerEmail",
        "OrderCustomerPhone",
        "OrderCreatedDate",
        "OrderUpdatedDate",
        "OrderProcessedDate",
        "OrderClosedDate",
        "OrderCancelledDate",
        "OrderCancelReason",
        "OrderName",
        "OrderAdditionalInformation",
        "OrderGateway",
        "OrderStatus",
        "OrderStatusCode",
        "OrderStatusUrl",
        "OrderCreditCardNumber",
        "OrderCreditCardCompany",
        "OrderFulfillmentStatus",
        "OrderTotalPrice",
        "OrderTotalTax",
        "OrderTotalDiscounts",
        "OrderTotalItemsPrice",
        "OrderTotalShippingPrice",
        "OrderTotalTipReceived",
        "OrderCurrency",
        "OrderTotalWeight",
        "OrderBillingName",
        "OrderBillingAddress1",
        "OrderBillingAddress2",
        "OrderBillingAddress3",
        "OrderBillingAddress4",
        "OrderBillingCity",
        "OrderBillingCounty",
        "OrderBillingCountry",
        "OrderBillingPostalCode",
        "OrderBillingProvince",
        "OrderBillingState",
        "OrderShippingName",
        "OrderShippingAddress1",
        "OrderShippingAddress2",
        "OrderShippingAddress3",
        "OrderShippingAddress4",
        "OrderShippingCity",
        "OrderShippingCounty",
        "OrderShippingCountry",
        "OrderShippingPostalCode",
        "OrderShippingProvince",
        "OrderShippingState",
        "OrderAttributes.x",
        "CaseCaseId",
        "CaseProfileId",
        "CaseTitle",
        "CaseSummary",
        "CaseStatus",
        "CaseReason",
        "CaseCreatedBy",
        "CaseCreatedDate",
        "CaseUpdatedDate",
        "CaseClosedDate",
        "CaseAdditionalInformation",
        "CaseDataSource",
        "CaseAttributes.x",
        "ObjectAttributes.x"
   }
}
```

## Results and conditions
<a name="getcustomerprofileobject-results"></a>

None. Conditions are not supported. If an error does not occur, the response's attributes are available dynamically under the `$.Customer` path based on the attributes included in `ProfileResponseData`.

## Errors
<a name="getcustomerprofileobject-errors"></a>
+ NoneFoundError - if no profiles were found for the associated profile search key.
+ NoMatchingError - if no other Error matches.

## Corresponding block in the UI
<a name="getcustomerprofileobject-ui"></a>

[Customer profiles block](https://docs.aws.amazon.com/connect/latest/adminguide/customer-profiles-block.html) 

<!-- END AWS SOURCE PAGE 0096 -->

<!-- BEGIN AWS SOURCE PAGE 0097 -->
<!-- Navigation title: GetCalculatedAttributesForCustomerProfile -->
<!-- Navigation path: 4.3.4.7 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/interactions-getcalculatedattributesforcustomerprofile.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/interactions-getcalculatedattributesforcustomerprofile.md -->
<!-- Raw bytes: 1383 -->
<!-- Raw SHA-256: c5bee3a8f0ff2f39b8f288d19d09fd145b513ce200f54558a71781c2a2663ce2 -->



# GetCalculatedAttributesForCustomerProfile
<a name="interactions-getcalculatedattributesforcustomerprofile"></a>

Retrieve calculated attributes for a customer profile. Customer Profiles must be enabled for your Connect Customer instance.

## Parameter object
<a name="getcalculatedattributesforcustomerprofile-parameter"></a>

A `ProfileId` must be present.

```
{
    "ProfileRequestData": {
        "ProfileId": Profile owning the calculated attribute
    },
   "ProfileResponseData": {
       All of these fields are optional.
       "CalculatedAttributes._average_hold_time",
       "CalculatedAttributes._frequent_caller",
       "CalculatedAttributes.x",
   }
}
```

## Results and conditions
<a name="getcalculatedattributesforcustomerprofile-results"></a>

None. Conditions are not supported. If an error does not occur, the response's attributes are available dynamically under the `$.Customer` path based on the attributes included in `ProfileResponseData`.

## Errors
<a name="getcalculatedattributesforcustomerprofile-errors"></a>
+ NoneFoundError - if no profiles were found for the associated profile search key.
+ NoMatchingError - if no other Error matches.

## Corresponding block in the UI
<a name="getcalculatedattributesforcustomerprofile-ui"></a>

[Customer profiles block](https://docs.aws.amazon.com/connect/latest/adminguide/customer-profiles-block.html) 

<!-- END AWS SOURCE PAGE 0097 -->

<!-- BEGIN AWS SOURCE PAGE 0098 -->
<!-- Navigation title: UpdateCustomerProfile -->
<!-- Navigation path: 4.3.4.8 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/interactions-updatecustomerprofile.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/interactions-updatecustomerprofile.md -->
<!-- Raw bytes: 4052 -->
<!-- Raw SHA-256: 2a7aa782c2e6cb4f857b2e74a5007b64ea81693d0f6f0f298c97378bf79bd387 -->



# UpdateCustomerProfile
<a name="interactions-updatecustomerprofile"></a>

Update a customer profile that was previously created or retrieved in the flow. Customer Profiles must be enabled for your Connect Customer instance.

See [UpdateProfile](https://docs.aws.amazon.com/customerprofiles/latest/APIReference/API_UpdateProfile.html) in the *Connect Customer Customer Profiles API Reference*.

## Parameter object
<a name="updatecustomerprofile-parameter"></a>

```
{
"ProfileRequestData": {
    All of these fields are optional.
        "FirstName",
        "MiddleName",
        "LastName",
        "PhoneNumber",
        "EmailAddress",
        "AccountNumber",
        "AdditionalInformation",
        "PartyType",
        "BusinessName",
        "BirthDate",
        "Gender",
        "MobilePhoneNumber",
        "HomePhoneNumber",
        "BusinessPhoneNumber",
        "BusinessEmailAddress",
        "Address1",
        "Address2",
        "Address3",
        "Address4",
        "City",
        "County",
        "Country",
        "PostalCode",
        "Province",
        "State",
        "ShippingAddress1",
        "ShippingAddress2",
        "ShippingAddress3",
        "ShippingAddress4",
        "ShippingCity",
        "ShippingCounty",
        "ShippingCountry",
        "ShippingPostalCode",
        "ShippingProvince",
        "ShippingState",
        "MailingAddress1",
        "MailingAddress2",
        "MailingAddress3",
        "MailingAddress4",
        "MailingCity",
        "MailingCounty",
        "MailingCountry",
        "MailingPostalCode",
        "MailingProvince",
        "MailingState",
        "BillingAddress1",
        "BillingAddress2",
        "BillingAddress3",
        "BillingAddress4",
        "BillingCity",
        "BillingCounty",
        "BillingCountry",
        "BillingPostalCode",
        "BillingProvince",
        "BillingState",
        "Attributes.x"
    },
   "ProfileResponseData": {
       All of these fields are optional.
       Newly created profile ID is persisted under the Customer -> ProfileID attribute + $.Customer.ProfileId
        "FirstName",
        "MiddleName",
        "LastName",
        "PhoneNumber",
        "EmailAddress",
        "AccountNumber",
        "AdditionalInformation",
        "PartyType",
        "BusinessName",
        "BirthDate",
        "Gender",
        "MobilePhoneNumber",
        "HomePhoneNumber",
        "BusinessPhoneNumber",
        "BusinessEmailAddress",
        "Address1",
        "Address2",
        "Address3",
        "Address4",
        "City",
        "County",
        "Country",
        "PostalCode",
        "Province",
        "State",
        "ShippingAddress1",
        "ShippingAddress2",
        "ShippingAddress3",
        "ShippingAddress4",
        "ShippingCity",
        "ShippingCounty",
        "ShippingCountry",
        "ShippingPostalCode",
        "ShippingProvince",
        "ShippingState",
        "MailingAddress1",
        "MailingAddress2",
        "MailingAddress3",
        "MailingAddress4",
        "MailingCity",
        "MailingCounty",
        "MailingCountry",
        "MailingPostalCode",
        "MailingProvince",
        "MailingState",
        "BillingAddress1",
        "BillingAddress2",
        "BillingAddress3",
        "BillingAddress4",
        "BillingCity",
        "BillingCounty",
        "BillingCountry",
        "BillingPostalCode",
        "BillingProvince",
        "BillingState",
        "Attributes.x"
}
```

## Results and conditions
<a name="updatecustomerprofile-results"></a>

None. Conditions are not supported. If an error does not occur, the response's attributes are available dynamically under the `$.Customer` path based on the attributes included in `ProfileResponseData`.

## Errors
<a name="updatecustomerprofile-errors"></a>
+ NoMatchingError - if no other Error matches.

## Corresponding block in the UI
<a name="updatecustomerprofile-ui"></a>

[Customer profiles block](https://docs.aws.amazon.com/connect/latest/adminguide/customer-profiles-block.html) 

<!-- END AWS SOURCE PAGE 0098 -->

<!-- BEGIN AWS SOURCE PAGE 0099 -->
<!-- Navigation title: Participant actions -->
<!-- Navigation path: 4.3.5 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/participant-actions.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/participant-actions.md -->
<!-- Raw bytes: 736 -->
<!-- Raw SHA-256: df568b4e5429c7b250c2df007a0f363c3e2f8c97f6cc48cf39ac529c1bc95637 -->



# Participant actions in the Connect Customer Flow language
<a name="participant-actions"></a>

Participant actions are attempted only when the flow is run in context of a participant. They generally result in an action that the participant experiences, such as playing a prompt or disconnecting.

**Topics**
+ [ConnectParticipantWithLexBot](participant-actions-connectparticipantwithlexbot.md)
+ [DisconnectParticipant](participant-actions-disconnectparticipant.md)
+ [GetParticipantInput](participant-actions-getparticipantinput.md)
+ [MessageParticipant](participant-actions-messageparticipant.md)
+ [MessageParticipantIteratively](participant-actions-messageparticipantiteratively.md)
+ [ShowView](participant-actions-showview.md)

<!-- END AWS SOURCE PAGE 0099 -->

<!-- BEGIN AWS SOURCE PAGE 0100 -->
<!-- Navigation title: ConnectParticipantWithLexBot -->
<!-- Navigation path: 4.3.5.1 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/participant-actions-connectparticipantwithlexbot.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/participant-actions-connectparticipantwithlexbot.md -->
<!-- Raw bytes: 5613 -->
<!-- Raw SHA-256: 0e6a5abc61634e10209e3630b0e95a50b4c70804981f1c4017b475f5662c3838 -->



# ConnectParticipantWithLexBot
<a name="participant-actions-connectparticipantwithlexbot"></a>

Connects the participant with the specified Amazon Lex bot. When the interaction is over, the Intent and Slots of the bot are available to the flow during its run. 

## Action syntax
<a name="connectparticipantwithlexbot-action-syntax"></a>

```
{
      "Parameters": {
        "PromptId": "string",
        "Text": "string",
        "SSML": "string",
        "Media": {
            "Uri": "string",
            "SourceType": "string",
            "MediaType": "string"
        },
        "LexV2Bot": {
          "AliasArn": "string"
        },
        "LexBot": {
            "Name": "string",
            "Region": "string",
            "Alias": "string"
        },
        "LexSessionAttributes": {
          "string": "string"
        },
        "LexInitializationData": {
          "InitialMessage": "string"
        },
        "LexTimeoutSeconds": {
          "Text": "number"
        }
      },
      "Identifier": "string",
      "Type": "ConnectParticipantWithLexBot",
      "Transitions": {
        "NextAction": "string",
        "Errors": [
          {
            "NextAction": "string",
            "ErrorType": "InputTimeLimitExceeded"
          },
          {
            "NextAction": "string",
            "ErrorType": "NoMatchingError"
          },
          {
            "NextAction": "string",
            "ErrorType": "NoMatchingCondition"
          }
        ]
      }
    }
```

## Parameter object
<a name="connectparticipantwithlexbot-parameter"></a>

Provide either LexBot or LexV2Bot object depending on the Amazon Lex version in the following format.

 **PromptId** 

 A prompt ID or prompt ARN to play to the participant along with gathering input. This is an optional property and is not required if Text or SSML is specified. This must be either statically defined or a single valid JSONPath identifier. 

 Type: String 

 Required: No 

 **Text** 

 An optional string that defines text to send to the participant along with gathering input. May not be specified if PromptId or SSML is also specified. May be defined statically or dynamically. 

 Type: String 

 Required: No 

 **SSML** 

 An optional string that defines SSML to send to the participant along with gathering input. May not be specified if Text or PromptId is also specified. May be defined statically or dynamically. 

 Type: String 

 Required: No 

 **Media** 

 An optional object that defines an external media source.
+ **Uri**: Location of the message.
+ **SourceType**: The source from which the message will be fetched. The only supported type is S3.
+ **MediaType**: The type of the message to be played. The only supported type is Audio.

 **LexV2Bot** 

 The details of the LexV2 bot to invoke.
+ **AliasArn**: The alias ARN of the LexV2 bot to invoke. May be specified statically or dynamically.

 Required: Yes 

 **LexSessionAttributes** 

 A map of session attributes to pass to the Amazon LexV2 bot when it is invoked. The keys and values may be static or dynamic. 

 Required: No 

 **LexInitializationData** 

 A mapping that defines the initialization data which will be passed to Lex to prime the bot to improve end-customer experience. Lex initialization experience is only supported for Chat channel today. The Voice channel is not supported.
+ **InitialMessage**: An optional string that defines the initial message parsed to Lex to prime the bot. The value for InitialMessage parameter is always serialized to$.Media.InitialMessage which resolves to the customer's initial chat message.

 Required: No 

**Note**  
 If the initial message attribute is not included as part of the contact, it will result in the Get customer input block taking the error branch in the flow. To have separate flow configurations for different messaging types, such as web chat, SMS, or Apple Messages for Business, you can use the Check contact attributes block prior to using the Get customer input block to verify the initial message is available. 

 **LexTimeoutSeconds** 

 A mapping that defines the length of Lex timer in second, which will timeout inactive customers in a Lex interaction.
+ **Text**: An optional string that defines the Lex timer length for chat.

 Required: No 

## Transitions
<a name="connectparticipantwithlexbot-results"></a>

If the Amazon Lex interaction succeeds, the result is the Intent of the bot. Conditions are supported, but only the Equals operator is supported within these conditions.

## Errors
<a name="connectparticipantwithlexbot-errors"></a>
+ **NoMatchingCondition**: If no specified condition evaluated to True.
+ **NoMatchingError**: If an error occurred and no other error matched.
+ **InputTimeLimitExceeded**: if there is no response before the configured LexTimeoutSeconds.

## Conditions
<a name="connectparticipantwithlexbot-conditions"></a>
+ **NextAction**: A string that contains the Identifier of the Action that should be run after this Action, if no error or condition is preferentially chosen.
+ **Supported Conditions**: Conditions are supported but only the EQUALS operator may be used on conditions. 

## Restrictions
<a name="connectparticipantwithlexbot-restrictions"></a>

This action is supported by all channels.

This action is available only in contact flows, transfer flows, and customer queue flows. It is not available in whisper flows or hold flows.

## Corresponding block in the UI
<a name="connectparticipantwithlexbot-ui"></a>

[Get customer input](https://docs.aws.amazon.com/connect/latest/adminguide/get-customer-input.html) 

<!-- END AWS SOURCE PAGE 0100 -->

<!-- BEGIN AWS SOURCE PAGE 0101 -->
<!-- Navigation title: DisconnectParticipant -->
<!-- Navigation path: 4.3.5.2 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/participant-actions-disconnectparticipant.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/participant-actions-disconnectparticipant.md -->
<!-- Raw bytes: 784 -->
<!-- Raw SHA-256: dc0cee9d61160754fb0df70e241eb177a0e91f8079526a81d26d30c5a42d7d94 -->



# DisconnectParticipant
<a name="participant-actions-disconnectparticipant"></a>

Disconnects the participant from the contact and stops this flow from running. 

## Parameter object
<a name="disconnectparticipant-parameter"></a>

No parameters are expected.

## Results and conditions
<a name="disconnectparticipant-results"></a>

None. Conditions are not supported.

## Errors
<a name="disconnectparticipant-errors"></a>

None.

## Restrictions
<a name="disconnectparticipant-restrictions"></a>

This action is supported for all channels and in contact flows, transfer flows, and customer queue flows. 

## Corresponding block in the UI
<a name="disconnectparticipant-ui"></a>

[Disconnect / hang up](https://docs.aws.amazon.com/connect/latest/adminguide/disconnect-hang-up.html) 

<!-- END AWS SOURCE PAGE 0101 -->

<!-- BEGIN AWS SOURCE PAGE 0102 -->
<!-- Navigation title: GetParticipantInput -->
<!-- Navigation path: 4.3.5.3 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/participant-actions-getparticipantinput.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/participant-actions-getparticipantinput.md -->
<!-- Raw bytes: 5484 -->
<!-- Raw SHA-256: b2efcab36640774f6f50fe2bb44dea9320f7b4d5f291544b205613e8015d918a -->



# GetParticipantInput
<a name="participant-actions-getparticipantinput"></a>

Gathers customer input (a DTMF collection for voice contacts, or an entered string for other channels). There are many optional behaviors after gathering this: encryption, validation, storing to a "LastParticipantInput" section on the flow run data, specifying a custom DTMF terminator for voice contacts and so on. Details are in the parameter object section. 

## Parameter object
<a name="getparticipantinput-parameter"></a>

```
{
    "PromptId": [Optional] A prompt ID or prompt ARN to play to the participant along with gathering input. May not be specified if Text or SSML is also specified. Must be either statically defined or a single valid JSONPath identifier.
    "Text":  An optional string that defines text to send to the participant along with gathering input. May not be specified if PromptId or SSML is also specified. May be defined statically or dynamically.
    "SSML": An optional string that defines SSML to send to the participant along with gathering input. May not be specified if Text or PromptId is also specified. May be defined statically or dynamically. 
    "Media": { An optional object that defines an external media source
        "Uri": Location of the message
        "SourceType": The source from which the message will be fetched. The only supported type is S3
        "MediaType": The type of the message to be played. The only supported type is Audio
    }
    "InputTimeLimitSeconds": The number of seconds to wait for input to be collected before proceeding with a timeout error. For the Voice channel this is the timeout until the *first* DTMF digit is entered. Must be defined statically, and must be a valid integer larger than zero.
    "StoreInput": "True" or "False". Must be statically defined.
    "InputValidation": { An object that defines how to validate customer inputs, required if and only if StoreInput is True
        "PhoneNumberValidation": { Optional, one of the ways to validate inputs, make sure that it's a valid phone number. May not be specified if CustomValidation is specified.
             "NumberFormat": "Local" or "E164". If "Local" is specified, it is validated to be a local number (without the + and the country code), "E164" enforces that the customer input is a fully defined e.164 phone number. Must be defined statically.
             "CountryCode": If the number format is "Local", this must be defined. This is the two letter country code to be associated with the input number when validating. Must be defined statically. 
        }
        "CustomValidation": { Optional, the other way to validate inputs. May not be specified if PhoneNumberValidation is specified.
            "MaximumLength": A number representing the maximum length of the input. May be defined statically or dynamically.
        }
    },
    "InputEncryption": { An optional object that defines how to encrypt the customer input. May only be specified if "CustomValidation" is provided.
        "EncryptionKeyId": The identifier of a key that has been uploaded in the AWS console for the purposes of customer input encryption. May be specified statically or dynamically.
        "Key": The PEM definition of the public key to use to encrypt this data. This key must be signed with the encryption key identified by the EncryptionKeyId. May be specified statically or dynamically. 
    },
    "DTMFConfiguration": { An optional object to override default DTMF behavior for voice calls
        "InputTerminationSequence": Up to five digits to serve as the terminating sequence when gathering DTMF
        "DisableCancelKey": "True" or "False". If "True", the "*" key doesn't cancel gathering DTMF digits.
        "InterdigitTimeLimitSeconds": The number of seconds to wait between each DTMF digit entry before proceeding with a timeout error. This timeout applies after the first digit has been entered and resets after each subsequent digit. May be defined statically or dynamically, and must be a valid integer between 1 and 20 seconds.
    }
}
```

## Results and conditions
<a name="getparticipantinput-results"></a>

If the "StoreInput" option is "True", there is no run result and conditions are not supported. If the "StoreInput" option is not defined or is "False", the run result is the participant input, and conditions are supported but only the Equals operator may be used on conditions. The values being compared must be static and be a single character - 0-9 numeric, \*, or \#.

## Errors
<a name="getparticipantinput-errors"></a>
+ NoMatchingCondition - None of the specified conditions evaluated to true. Must be defined only if StoreInput is False.
+ NoMatchingError - if no other Error matches. Must always be defined.
+ InvalidPhoneNumber - the stored input was not a valid phone number according to the specified PhoneNumberValidation. Must be defined only if StoreInput is true, and PhoneNumberValidation is specified.
+ InputTimeLimitExceeded - if there is no response before the configured InputTimeLimitSeconds.

## Restrictions
<a name="getparticipantinput-restrictions"></a>

This action is only supported on the voice channel.

This action can be used in contact flows, transfer flows, and customer queue flows but not in whisper flows or hold flows.

## Corresponding block in the UI
<a name="getparticipantinput-ui"></a>

[Get customer input](https://docs.aws.amazon.com/connect/latest/adminguide/get-customer-input.html) 

<!-- END AWS SOURCE PAGE 0102 -->

<!-- BEGIN AWS SOURCE PAGE 0103 -->
<!-- Navigation title: MessageParticipant -->
<!-- Navigation path: 4.3.5.4 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/participant-actions-messageparticipant.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/participant-actions-messageparticipant.md -->
<!-- Raw bytes: 1948 -->
<!-- Raw SHA-256: 303f578521dec81a27b561dbe3d44067bfbde56d0e7883af8b65d1c3bf731021 -->



# MessageParticipant
<a name="participant-actions-messageparticipant"></a>

Sends a message to the participant. This is an audio prompt or text-to-speech for voice contacts, or a text message for other channels. 

## Parameter object
<a name="messageparticipant-parameter"></a>

```
{
    "PromptId": [Optional] A prompt ID or prompt ARN to play to the participant along with gathering input. May not be specified if Text or SSML is also specified. Must be specified either statically or as a single valid JSONPath identifier.
    "Text":  An optional string that defines text to send to the participant along with gathering input. May not be specified if PromptId or SSML is also specified. May be specified statically or dynamically.
    "SSML": An optional string that defines SSML to send to the participant along with gathering input. May not be specified if Text or PromptId is also specified May be specified statically or dynamically.
    "Media": { An optional object that defines an external media source
        "Uri": Location of the message
        "SourceType": The source from which the message will be fetched. The only supported type is S3
        "MediaType": The type of the message to be played. The only supported type is Audio
    }
}
```

## Results and conditions
<a name="messageparticipant-results"></a>

None. No conditions are supported.

## Errors
<a name="messageparticipant-errors"></a>

NoMatchingError - If an error occurred and no other error matched.

## Restrictions
<a name="messageparticipant-restrictions"></a>

This action is supported in contact flows, transfer flows, whisper flows, and customer queue flows. It is not supported in hold flows.

"PromptId" and "SSML" are only supported for the voice channel. All other channels support only the "Text" option.

## Corresponding block in the UI
<a name="messageparticipant-ui"></a>

[Play](https://docs.aws.amazon.com/connect/latest/adminguide/play.html) 

<!-- END AWS SOURCE PAGE 0103 -->

<!-- BEGIN AWS SOURCE PAGE 0104 -->
<!-- Navigation title: MessageParticipantIteratively -->
<!-- Navigation path: 4.3.5.5 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/participant-actions-messageparticipantiteratively.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/participant-actions-messageparticipantiteratively.md -->
<!-- Raw bytes: 2365 -->
<!-- Raw SHA-256: da2abaf0e19b1d4fd6c0229089a6cf53d3da6a0a2ae53fc7cdea26ea8698ecae -->



# MessageParticipantIteratively
<a name="participant-actions-messageparticipantiteratively"></a>

Loops a sequence of prompts while a customer or agent is on hold or in queue. This block can be configured with an interruption timeout when in a Queue flow that interrupts the message loop to run other flow logic. The message loop can include entries for both Text and Prompts. 

## Parameter object
<a name="messageparticipantiteratively-parameter"></a>

```
{
   "Messages" : [ A List of messages to be played in a loop. These are defined with either TTS or a Prompt
       {
         "Text" : An optional string that defines text to send to the participant
       },
       {
         "PromptId" : A prompt ID or prompt ARN to play to the participant
       },
       { 
         "SSML" : An optional string that defines the ssml  
       },
       {
         "Media": { An optional object that defines an external media source
           "Uri": Location of the message
           "SourceType": The source from which the message will be fetched. The only supported type is S3
           "MediaType": The type of the message to be played. The only supported type is Audio
         }
       }
       
   ],
   "InterruptFrequencySeconds" : [Optional] Time to elapse before the action completes with "MessagesInterrupted" run result 
}
```

## Results and conditions
<a name="messageparticipantiteratively-results"></a>

When the timeout elapses, the action completes with the result as "MessagesInterrupted". Conditions are supported, but only the "Equals" operator is supported. The only supported operand is MessagesInterrupted.

## Errors
<a name="messageparticipantiteratively-errors"></a>
+ NoMatchingError - if no other Error matches.

## Restrictions
<a name="messageparticipantiteratively-restrictions"></a>

This action is supported in Customer Queue, Customer Hold, and Agent Hold flows.

"PromptId" is supported only for the Voice channel, all other channels support only the "Text" option.

If this action is used on the chat channel, it immediately takes the error branch. If no error branch is available, the flow stop running and the contact is routed to next available agent. 

## Corresponding block in the UI
<a name="messageparticipantiteratively-ui"></a>

[Loop prompt](https://docs.aws.amazon.com/connect/latest/adminguide/loop-prompts.html) 

<!-- END AWS SOURCE PAGE 0104 -->

<!-- BEGIN AWS SOURCE PAGE 0105 -->
<!-- Navigation title: ShowView -->
<!-- Navigation path: 4.3.5.6 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/participant-actions-showview.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/participant-actions-showview.md -->
<!-- Raw bytes: 2097 -->
<!-- Raw SHA-256: 7a9a43b0e834693bf40143b9994613c2f095f31ece0744d2a8a4c324e9ca33ea -->



# ShowView
<a name="participant-actions-showview"></a>

Initiates a UI-based workflow that can be surfaced to users of front end applications. This action can be used to create [step-by-step guides ](https://docs.aws.amazon.com/connect/latest/adminguide/step-by-step-guided-experiences.html) for agents who are using the Connect Customer agent workspace.

## Parameter object
<a name="showview-parameter"></a>

```
{
    "ViewResource": {
        "Id": "{{Id of the View Resource that will be shown in the UI.}}",
        "Version": "{{Version of the View Resource that will be shown in the UI.}}"
    },
    "InvocationTimeLimitSeconds": 400,
    "ViewData": {
        "Description": "{{An optional map of data that will be passed to the View Resource. Keys and values may be set statically or dynamically.}}"
    },
    "SensitiveDataConfiguration": {
        "HideResponseOn": ["{{TRANSCRIPT}}"]
    }
}
```

## Results and conditions
<a name="showview-results"></a>

The result that the user selects when interacting with the View. The available conditions will be dependent on the View resource specified in action parameters.

## Errors
<a name="showview-errors"></a>
+ NoMatchingError - if no other Error matches.
+ NoMatchingCondition - if no other Condition matches.
+ TimeLimitExceeded - if there is no response before the configured `InvocationTimeLimitSeconds`.

## Restrictions
<a name="showview-restrictions"></a>

This action is only supported on the chat channel.

This action can be used in inbound flows and customer queue flows.

To ensure reliable show view rendering, limit combined inputs and contact attributes to 16KB or less.

## Corresponding block in the UI
<a name="showview-ui"></a>

 [Show View](https://docs.aws.amazon.com/connect/latest/adminguide/show-view-block.html) 

This action routes step-by-step guides that are to be displayed to agents in the agent workspace. It routes the guides as chat contacts. This type of chat contact is different from the customer-based contact that the agent is handling.

This action can only be used in inbound contact flows.

<!-- END AWS SOURCE PAGE 0105 -->

<!-- BEGIN AWS SOURCE PAGE 0106 -->
<!-- Navigation title: Rules Function language -->
<!-- Navigation path: 5 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/connect-rules-language.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/connect-rules-language.md -->
<!-- Raw bytes: 446 -->
<!-- Raw SHA-256: a6a154f090db15a01bfb179340ae2d3eb4280f89bed581c9509d203e3e1dd351 -->



# Connect Customer Rules Function language
<a name="connect-rules-language"></a>

This section describes the Connect Customer Rules Function language. You can use it to add conditions to rules programmatically. The function language is a JSON-based representation of a series of rule conditions.

**Topics**
+ [Concepts](rules-language-concepts.md)
+ [Example rule function](example-rule-function.md)
+ [Conditions](rule-function-conditions.md)

<!-- END AWS SOURCE PAGE 0106 -->

<!-- BEGIN AWS SOURCE PAGE 0107 -->
<!-- Navigation title: Concepts -->
<!-- Navigation path: 5.1 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/rules-language-concepts.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/rules-language-concepts.md -->
<!-- Raw bytes: 748 -->
<!-- Raw SHA-256: b9ef8f89f36cdf7a149f5c88a5934d0182e585ac8e2bf4f8e7b915ec690fca10 -->



# Concepts
<a name="rules-language-concepts"></a>

The following terms are used in the Rules Function language.

**Operator**  
A function that is used to evaluate Operands. The very top Operator has to be either AND or OR. 

**Operands**  
An array of objects that Operator is evaluating on. The length the array and the type of each object depends on the Operator defined on the same level.

**ComparisonValue**  
A JSON path string that specifies the value field the rule is comparing.

**FilterClause**  
An object that defines additional criteria that the rule is evaluating against. Depending on **ComparisonValue**, the value of this field varies.

**Negate**  
A Boolean value that indicates if negation should be applied to the operator.

<!-- END AWS SOURCE PAGE 0107 -->

<!-- BEGIN AWS SOURCE PAGE 0108 -->
<!-- Navigation title: Example rule function -->
<!-- Navigation path: 5.2 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/example-rule-function.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/example-rule-function.md -->
<!-- Raw bytes: 1466 -->
<!-- Raw SHA-256: 78cf1b4e21c9ec3661f1cd0b986430356f49fdbc6d4406c9f3d7ed1ab6853ac3 -->



# Example rule function in Connect Customer Rule Function language
<a name="example-rule-function"></a>

The following example shows a simple rule that would be evaluated to `true` if "refund" is mentioned by the customer who is in a specific queue. 

To learn how to use conditions correctly, we recommend creating a new rule in the Connect Customer console, and then calling the [DescribeRule](https://docs.aws.amazon.com/connect/latest/APIReference/API_DescribeRule.html) API for it.

```
{
  "Version": "2022-11-25", // A string representing the version of the rule. Currently the only supported version is 2022-11-25.
  "RuleFunction": { // RuleFunction object body
    "Operator": "AND",
    "Operands": [
      {
        "Operator": "CONTAINS_ANY",
        "Operands": [
          "refund"
        ],
        "ComparisonValue": "$.ContactLens.RealTimeCall.ExactMatch.Transcript",
        "FilterClause": {
          "LogicOperator": "AND",
          "Filters": [
            {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER"
            }
          ]
        },
        "Negate": false // If Negate were set to true, it would mean the word "refund" was NOT mentioned
      },
      {
        "Operator": "CONTAINS_ANY",
        "Operands": [
          "11111111-1234-5678-9123-12345678012" // QueueId 
        ],
        "ComparisonValue": "$.ContactLens.RealTimeCall.Queue.QueueId",
        "Negate": false
      }
    ]
  }
}
```

<!-- END AWS SOURCE PAGE 0108 -->

<!-- BEGIN AWS SOURCE PAGE 0109 -->
<!-- Navigation title: Conditions -->
<!-- Navigation path: 5.3 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/rule-function-conditions.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/rule-function-conditions.md -->
<!-- Raw bytes: 1025 -->
<!-- Raw SHA-256: 49ecd3b9d0639cec5fe2bec0835202f10e2fec3225df8140f7028e26e08f92e1 -->



# Conditions in Connect Customer Rules Function language
<a name="rule-function-conditions"></a>

A rule function needs to start with either an AND or OR Operator. The Operands of AND or OR Operators is a list of conditions. Conditions vary depending on the TriggerEventSource.

Following are the conditions that you can use.

**Topics**
+ [OnMetricDataUpdate](OnMetricDataUpdate.md)
+ [OnContactEvaluationSubmit](OnContactEvaluationSubmit.md)
+ [OnPostCallAnalysisAvailable](OnPostCallAnalysisAvailable.md)
+ [OnRealTimeCallAnalysisAvailable](OnRealTimeCallAnalysisAvailable.md)
+ [OnPostChatAnalysisAvailable](OnPostChatAnalysisAvailable.md)
+ [OnEmailAnalysisAvailable](OnEmailAnalysisAvailable.md)
+ [OnZendeskTicketCreate](OnZendeskTicketCreate.md)
+ [OnZendeskTicketStatusUpdate](OnZendeskTicketStatusUpdate.md)
+ [OnSalesforceCaseCreate](OnSalesforceCaseCreate.md)
+ [OnCaseCreate](OnCaseCreate.md)
+ [OnCaseUpdate](OnCaseUpdate.md)
+ [OnSlaBreach](OnSlaBreach.md)
+ [PatternMatch Operands](patternmatch-operands.md)

<!-- END AWS SOURCE PAGE 0109 -->

<!-- BEGIN AWS SOURCE PAGE 0110 -->
<!-- Navigation title: OnMetricDataUpdate -->
<!-- Navigation path: 5.3.1 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/OnMetricDataUpdate.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/OnMetricDataUpdate.md -->
<!-- Raw bytes: 46853 -->
<!-- Raw SHA-256: a67cf1fe16b042a34023722d21d94aea89ffbd6afada453f15c055ea3b8689d1 -->



# OnMetricDataUpdate
<a name="OnMetricDataUpdate"></a>

## Metric Data Update - Rule Conditions
<a name="OnMetricDataUpdate-ruleconditions"></a>

**Parameters**
+ Operator - "AND" or "OR"
+ Operands – An array of `MetricGroup`, can support up to two groups. 
+ FilterClause – Rule level metric filter for **End Dimension** or grouping. Choosing an End Dimension restricts the usage of metrics, as described in [Metric Data Update - MetricCondition](https://docs.aws.amazon.com/connect/latest/APIReference/OnMetricDataUpdate.html#OnMetricDataUpdate-MetricCondition). 

```
"Operator": "AND", // "AND or "OR"
"Operand": MetricGroup[], // Upto 2 array elements
"FilterClause" {
    "LogicOperator": "AND", // Only "AND" is supported
    "Filters": [
        {
            "Type": "MetricDataGrouping",
            "Data": ["AGENT" | "QUEUE" | "ROUTING_PROFILE" | "FLOW"] // // Only one is supported
        },
    ]
}
```

## Metric Data Update - MetricGroup
<a name="OnMetricDataUpdate-MetricGroup"></a>

Each MetricGroup can have up to compatible 10 MetricConditions grouped by an "AND" or "OR". Up to two MetricGroups are supported within the same Rule Condition.

```
"Operands": [
    {
        "Operator": "AND", // "AND or "OR"
        "Operands": MetricCondition[], // Upto 10 array elements
    },
    ...
]
```

## Metric Data Update - Metric Filters
<a name="OnMetricDataUpdate-MetricFilters"></a>

Every MetricCondition has a compound filter format, and requires a list of mandatory filters and some optional filters.

### Required filters
<a name="MetricGroup-requiredfilters"></a>

These filters are always required in MetricCondition for the when supported, but not supported in others.

#### MetricDataPeriodSeconds
<a name="MetricDataPeriodSeconds"></a>

The trailing time period window, in seconds, for which the metric is calculated. All MetricCondition within the same MetricGroup are required to have a consistent MetricDataPeriodSeconds, that is, the exact same filter in all of them, or none of them should have these filters. The time window has to less than 24 hours (< 86400).

```
{
    "Type": "MetricDataPeriodSeconds", // Required for Historical mertcis
    "Data": { "Past": 300} 
}
```

Supported metrics: `AVG_HANDLE_TIME`, `AVG_QUEUE_ANSWER_TIME`, `AVG_INTERACTION_TIME`, `AVG_HOLD_TIME`, `SERVICE_LEVEL_X`, `AGENT_OCCUPANCY`. These metrics cannot be clubbed with other metrics in the same MetricGroup.

#### AgentActivityDurationSeconds
<a name="AgentActivityDurationSeconds"></a>

This filter is only required for `AGENT_ACTIVITY` metric, and determines the time period window, in seconds, for which the Agent Activity status is held. It has to less than 24 hours (< 86400).

```
{
    "Type": "AgentActvityDurationSeconds",
    "Data": { "Past": 300} 
}
```

#### MetricDataThresholdSeconds
<a name="MetricDataThresholdSeconds"></a>

This filter is only required for `SERVICE_LEVEL_X`, and is defined [here](https://docs.aws.amazon.com/connect/latest/APIReference/API_MetricV2.html#connect-Type-MetricV2-Threshold). 

```
{
    "Type": "MetricDataThresholdSeconds",
    "Data": { "Comparison": "LT", "ThresholdValue": 300} // Comparison == "LT" only
}
```

### End Dimension filters
<a name="EndDimensionFilters"></a>

Exactly one of the below filters is required for every MetricCondition. If the MetricConditions are in the same group, then they are required to have the same End Dimension Filter. For more information about these filters, see [GetMetricDataV2 request filters](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetMetricDataV2.html#connect-GetMetricDataV2-request-Filters). 

#### MetricDataFilterByAgent
<a name="MetricDataFilterByAgent"></a>

Provide the list of Agent IDs in MetricCondition. Up to 25 values can be provided.

```
{
    "Type": "MetricDataFilterByAgent",
    "Data": ["c04377e2-db01-4182-bc02-4285a66279e7", "1e5a6965-7b64-420d-88a8-a83d2a15081d"]
}
```

#### MetricDataFilterByAgentHierarchyLevelX
<a name="MetricDataFilterByAgentHierarchyLevelX"></a>

Agent Hierarchy filters can be any of the five types: 

1. MetricDataFilterByAgentHierarchyLevelOne

1. MetricDataFilterByAgentHierarchyLevelTwo 

1. MetricDataFilterByAgentHierarchyLevelThree

1. MetricDataFilterByAgentHierarchyLevelFour

1. MetricDataFilterByAgentHierarchyLevelFive

Provide the Agent Hierarchy ID in the filter. 

```
{
    "Type": "MetricDataFilterByAgentHierarchyLevelFive", 
    "Data": ["b99ba702-b84b-4279-abad-5ceda9ff2640"] // One array element only
}
```

**Note**  
Only one value is supported in the filter.

#### MetricDataFilterByQueue
<a name="MetricDataFilterByQueue"></a>

Provide the list of Queue IDs in MetricCondition. Up to 25 values can be provided.

```
{
    "Type": "MetricDataFilterByQueue",
    "Data": ["c04377e2-db01-4182-bc02-4285a66279e7", "1e5a6965-7b64-420d-88a8-a83d2a15081d"]
}
```

#### MetricDataFilterByRoutingProfile
<a name="MetricDataFilterByRoutingProfile"></a>

Provide the list of Routing Profile IDs in MetricCondition. Up to 25 values can be provided.

```
{
    "Type": "MetricDataFilterByRoutingProfile",
    "Data": ["b653beae-0a34-4f0c-83d3-067c9b8370bf" , "60a4c89a-b485-4bf2-8396-2a151b4e05a7"]
}
```

#### MetricDataFilterByFlow
<a name="MetricDataFilterByFlow"></a>

Provide the list of Flow IDs in MetricCondition. Up to 25 values can be provided.

```
{
    "Type": "MetricDataFilterByFlow",
    "Data": ["a04377e2-zb01-g182-nc02-a285a66279en", "ae5a6965-zb64-g20d-n8a8-a83d2a15081n"]
}
```

#### MetricDataFilterByFlowModule
<a name="MetricDataFilterByFlowModule"></a>

Provide the list of flow module IDs in MetricCondition. Up to 25 values can be provided.

```
{
    "Type": "MetricDataFilterByFlowModule",
    "Data": ["a04377e2-zb01-g182-nc02-a285a66279en", "ae5a6965-zb64-g20d-n8a8-a83d2a15081n"]
}
```

#### MetricDataFilterByFlowOutcomeType
<a name="MetricDataFilterByFlowOutcomeType"></a>

Flow Outcome Type filter values can be any of the following depending on the filter resource is flow/module.
+ DROPPED
+ DISCONNECTED\_PARTICIPANT
+ ENDED\_FLOW\_EXECUTION
+ TRANSFERRED\_TO\_QUEUE
+ TRANSFERRED\_TO\_AGENT
+ TRANSFERRED\_TO\_FLOW
+ TRANSFERRED\_TO\_PHONE\_NUMBER
+ RETURNED\_TO\_FLOW

```
{
    "Type": "MetricDataFilterByFlowOutcomeType", 
    "Data": ["DROPPED", "TRANSFERRED_TO_QUEUE"] // Multiple values can be provided
}
```

### Optional filters
<a name="optionalfilters"></a>

The following filters are optional in MetricCondition.

#### MetricDataFilterByChannel
<a name="MetricDataFilterByChannel"></a>

This is an optional filter that is supported in MetricCondition for all metrics. However, if used, it is require to be consistent for every MetricCondition. 

```
{
    "Type": "MetricDataFilterByChannel",
    "Data": ["VOICE", "CHAT", "TASK"], // any subset of this is valid
}
```

Exception: It cannot be used with `AGENT_ACTIVITY` and `AGENT_OCCUPANCY` metrics, but can be used for other metrics in the same RuleCondition but within a different MetricGroup.

## Metric Data Update - MetricCondition
<a name="OnMetricDataUpdate-MetricCondition"></a>

**Topics**
+ [AGENT\_ACTIVITY](#MetricCondition-Agent-Activity)
+ [OLDEST\_CONTACT\_AGE](#MetricCondition-Oldest-contact-age)
+ [AGENTS\_AVAILABLE](#MetricCondition-AGENTS_AVAILABLE)
+ [CONTACTS\_IN\_QUEUE](#MetricCondition-CONTACTS_IN_QUEUE)
+ [AVG\_QUEUE\_ANSWER\_TIME](#MetricCondition-AVG_QUEUE_ANSWER_TIME)
+ [AVG\_INTERACTION\_TIME](#MetricCondition-AVG_INTERACTION_TIME)
+ [AVG\_HOLD\_TIME](#MetricCondition-AVG_HOLD_TIME)
+ [AVG\_HANDLE\_TIME](#MetricCondition-AVG_HANDLE_TIME)
+ [AGENT\_OCCUPANCY](#MetricCondition-AGENT_OCCUPANCY)
+ [SERVICE\_LEVEL](#MetricCondition-SERVICE_LEVEL)
+ [FLOWS\_STARTED](#FLOWSSTARTED)
+ [AVG\_FLOW\_TIME](#AVG_FLOW_TIME)
+ [MAX\_FLOW\_TIME](#MAX_FLOW_TIME)
+ [MIN\_FLOW\_TIME](#MIN_FLOW_TIME)
+ [FLOWS\_OUTCOME](#FLOWS_OUTCOME)
+ [PERCENT\_FLOWS\_OUTCOME](#PERCENT_FLOWS_OUTCOME)

### AGENT\_ACTIVITY
<a name="MetricCondition-Agent-Activity"></a>

For more information about the AGENT\_ACTIVITY metric, see [AGENT\_ACTIVITY](https://docs.aws.amazon.com/connect/latest/adminguide/real-time-metrics-definitions.html#agent-activity-state-real-time) and [About agent status](https://docs.aws.amazon.com/connect/latest/adminguide/metrics-agent-status.html). 

The `AGENT_ACTIVITY` metric supports an agent s`tatusId`, or string values of one of the following states: `ERROR`, `MISSED`, `REJECTED`, `ON_CONTACT`, `AFTER_CONTACT_WORK`, `INCOMING`, `AVAILABLE`.

The following example shows:

```
Rule: When any agent with Hierarchy Level 1 (filterValue = b99ba702-b84b-4279-abad-5ceda9ff2640) has 
                        had AGENT_ACTIVITY equal to statusId ee8c71b9-49c2-4d00-ab6d-244f2d9a5c58 for the last 600 seconds, then perform a [RuleAction](https://docs.aws.amazon.com/connect/latest/APIReference/API_RuleAction.html).
```

```
{
    Operator: "EQUALS", // Fixed value
    ComparisonValue: "$.MetricData.AGENT_ACTIVITY",
    Operands: ["ee8c71b9-49c2-4d00-ab6d-244f2d9a5c58"],
    FilterClause: {
      LogicOperator: "AND", // Always "AND"
      Filters: [
        {
          Type: "MetricDataFilterByAgentHierarchyLevelOne",
          Data: ["b99ba702-b84b-4279-abad-5ceda9ff2640"],
        },
        {
          Type: "AgentActivityDurationSeconds",
          Data: { Past: 600 },
        },
      ],
    },
    Negate: true, // or false
  },
```

Supported End Dimensions (MetricDataGrouping): `AGENT`

Required Filters: `AgentActivityDurationSeconds`

Supported End Dimension Filters: `MetricDataFilterByAgent`, `MetricDataFilterByAgentHierarchyLevelX`, `MetricDataFilterByQueue`, `MetricDataFilterByRoutingProfile`

### OLDEST\_CONTACT\_AGE
<a name="MetricCondition-Oldest-contact-age"></a>

For more information about the OLDEST\_CONTACT\_AGE metric, see [GetCurrentMetricData](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetCurrentMetricData.html) and [Oldest](https://docs.aws.amazon.com/connect/latest/adminguide/real-time-metrics-definitions.html#oldest-real-time). 

Rule: OLDEST\_CONTACT\_AGE metric value, filtered by listed queues and channels ≥ 900 (15 minutes), then perform a [RuleAction](https://docs.aws.amazon.com/connect/latest/APIReference/API_RuleAction.html). 

```
{
    Operator: "NumberGreaterOrEqualTo", // also supports "NumberLessOrEqualTo"
    ComparisonValue: "$.MetricData.OLDEST_CONTACT_AGE",
    Operands: [900],
    FilterClause: {
      LogicOperator: "AND", // Always "AND"
      Filters: [
        {
          Type: "MetricDataFilterByQueue",
          Data: ["c04377e2-db01-4182-bc02-4285a66279e7", "1e5a6965-7b64-420d-88a8-a83d2a15081d"],
        },
        {
          Type: "MetricDataFilterByChannel",
          Data: ["CHAT"],
        },
      ],
    },
    Negate: false, // Fixed value
}
```

Supported End Dimensions (MetricDataGrouping): `QUEUE`

Required filters: `MetricDataFilterByQueue`, `MetricDataFilterByRoutingProfile`

Supported optional filters: `MetricDataFilterByChannel`

### AGENTS\_AVAILABLE
<a name="MetricCondition-AGENTS_AVAILABLE"></a>

For more information about the AGENTS\_AVAILABLE metric, see [GetCurrentMetricData](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetCurrentMetricData.html) and [Available](https://docs.aws.amazon.com/connect/latest/adminguide/real-time-metrics-definitions.html#available-real-time). 

Rule: `AGENTS_AVAILABLE` metric value, filtered by listed queues and channels ≤ 5, then perform a [RuleAction](https://docs.aws.amazon.com/connect/latest/APIReference/API_RuleAction.html).

```
{
    Operator: "NumberLessOrEqualTo", // also supports "NumberGreaterOrEqualTo"
    ComparisonValue: "$.MetricData.AGENTS_AVAILABLE",
    Operands: [5],
    FilterClause: {
      LogicOperator: "AND", // Always "AND"
      Filters: [
        {
          Type: "MetricDataFilterByQueue",
          Data: ["c04377e2-db01-4182-bc02-4285a66279e7", "1e5a6965-7b64-420d-88a8-a83d2a15081d"],
        },
        {
          Type: "MetricDataFilterByChannel",
          Data: ["CHAT"],
        },
      ],
    },
    Negate: false, // fixed value
  },
```

Supported End Dimensions (MetricDataGrouping): `QUEUE`, `ROUTING_PROFILE`

Supported End Dimension filters: `MetricDataFilterByQueue`, `MetricDataFilterByRoutingProfile`

Supported optional filters: `MetricDataFilterByChannel`

### CONTACTS\_IN\_QUEUE
<a name="MetricCondition-CONTACTS_IN_QUEUE"></a>

For more information about the `CONTACTS_IN_QUEUE` metric, see [GetCurrentMetricData](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetCurrentMetricData.html) and [In queue](https://docs.aws.amazon.com/connect/latest/adminguide/real-time-metrics-definitions.html#in-queue-real-time). 

Rule: CONTACTS\_IN\_QUEUE metric value, filtered by listed queues and channels ≥ 100, then perform a [RuleAction](https://docs.aws.amazon.com/connect/latest/APIReference/API_RuleAction.html).

```
{
    Operator: "NumberGreaterOrEqualTo", // also supports "NumberLessOrEqualTo"
    ComparisonValue: "$.MetricData.CONTACTS_IN_QUEUE",
    Operands: [100],
    FilterClause: {
      LogicOperator: "AND", // Always "AND"
      Filters: [
        {
          Type: "MetricDataFilterByQueue",
          Data: ["c04377e2-db01-4182-bc02-4285a66279e7", "1e5a6965-7b64-420d-88a8-a83d2a15081d"],
        },
        {
          Type: "MetricDataFilterByChannel",
          Data: ["CHAT"],
        },
      ],
    },
    Negate: false, // fixed value
},
```

Supported End Dimensions (MetricDataGrouping): `QUEUE` 

Supported End Dimension filters: `MetricDataFilterByQueue`, `MetricDataFilterByRoutingProfile`

Supported optional filters: `MetricDataFilterByChannel`

### AVG\_QUEUE\_ANSWER\_TIME
<a name="MetricCondition-AVG_QUEUE_ANSWER_TIME"></a>

For more information about the AVG\_QUEUE\_ANSWER\_TIME metric, see [GetCurrentMetricData](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetMetricDataV2.html) and [Avg queue answer time](https://docs.aws.amazon.com/connect/latest/adminguide/real-time-metrics-definitions.html#average-queue-answer-time-real-time). 

Rule: AVG\_QUEUE\_ANSWER\_TIME metric value, over the given duration of 28800 seconds (8 hours), filtered by listed queues and channels ≥ 900 (15 minutes), then perform a [RuleAction](https://docs.aws.amazon.com/connect/latest/APIReference/API_RuleAction.html).

```
{
    Operator: "NumberGreaterOrEqualTo", // also supports "NumberLessOrEqualTo"
    ComparisonValue: "$.MetricData.AVG_QUEUE_ANSWER_TIME",
    Operands: [900],
    FilterClause: {
      LogicOperator: "AND", // Always "AND"
      Filters: [
        {
          Type: "MetricDataFilterByQueue",
          Data: ["c04377e2-db01-4182-bc02-4285a66279e7", "1e5a6965-7b64-420d-88a8-a83d2a15081d"],
        },
        {
          Type: "MetricDataFilterByChannel",
          Data: ["CHAT"],
        },
        {
          Type: "MetricDataDurationSeconds",
          Data: { Past: 28800 },
        },
      ],
    },
    Negate: false, // fixed value
  }
```

Supported End Dimensions (MetricDataGrouping): `QUEUE` 

Required Filters: `MetricDataDurationSeconds`

Supported End Dimension filters: `MetricDataFilterByQueue`, `MetricDataFilterByRoutingProfile`

Supported optional filters: `MetricDataFilterByChannel`

### AVG\_INTERACTION\_TIME
<a name="MetricCondition-AVG_INTERACTION_TIME"></a>

For more information about the AVG\_INTERACTION\_TIME metric, see [GetMetricDataV2](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetMetricDataV2.html). 

Rule: AVG\_INTERACTION\_TIME metric value, over the given duration of 28800 seconds (8 hours), filtered by listed queues and channels ≥ 1800 (30 minutes), then perform a [RuleAction](https://docs.aws.amazon.com/connect/latest/APIReference/API_RuleAction.html).

```
{
    Operator: "NumberGreaterOrEqualTo", // also supports "NumberLessOrEqualTo"
    ComparisonValue: "$.MetricData.AVG_INTERACTION_TIME",
    Operands: [1800],
    FilterClause: {
      LogicOperator: "AND", // Always "AND"
      Filters: [
        {
          Type: "MetricDataFilterByQueue",
          Data: ["c04377e2-db01-4182-bc02-4285a66279e7", "1e5a6965-7b64-420d-88a8-a83d2a15081d"],
        },
        {
          Type: "MetricDataFilterByChannel",
          Data: ["CHAT"],
        },
        {
          Type: "MetricDataDurationSeconds",
          Data: { Past: 28800 }, // 8 hours
        },
      ],
    },
    Negate: false, // fixed value
  },
```

Supported End Dimensions (MetricDataGrouping): `QUEUE` 

Required Filters: `MetricDataDurationSeconds`

Supported End Dimension filters: `MetricDataFilterByQueue`, `MetricDataFilterByRoutingProfile`

Supported optional filters: `MetricDataFilterByChannel`

### AVG\_HOLD\_TIME
<a name="MetricCondition-AVG_HOLD_TIME"></a>

For more information about the AVG\_HOLD\_TIME metric, see [GetMetricDataV2](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetMetricDataV2.html). 

Rule: AVG\_HOLD\_TIME metric value, over the given duration of 28800 seconds (8 hours), filtered by listed queues and channels ≥ 1800 (30 minutes), then perform a [RuleAction](https://docs.aws.amazon.com/connect/latest/APIReference/API_RuleAction.html).

```
{
    Operator: "NumberGreaterOrEqualTo", // also supports "NumberLessOrEqualTo"
    ComparisonValue: "$.MetricData.AVG_HOLD_TIME",
    Operands: [1800],
    FilterClause: {
      LogicOperator: "AND", // Always "AND"
      Filters: [
        {
          Type: "MetricDataFilterByQueue",
          Data: ["c04377e2-db01-4182-bc02-4285a66279e7", "1e5a6965-7b64-420d-88a8-a83d2a15081d"],
        },
        {
          Type:"MetricDataFilterByChannel",
          Data: ["CHAT"],
        },
        {
          Type: "MetricDataDurationSeconds",
          Data: { Past: 28800 },
        },
      ],
    },
    Negate: false, // fixed value
  },
```

Supported End Dimensions (MetricDataGrouping): `QUEUE` 

Required Filters: `MetricDataDurationSeconds`

Supported End Dimension filters: `MetricDataFilterByQueue`, `MetricDataFilterByRoutingProfile`

Supported optional filters: `MetricDataFilterByChannel`

### AVG\_HANDLE\_TIME
<a name="MetricCondition-AVG_HANDLE_TIME"></a>

For more information about the AVG\_HANDLE\_TIME metric, see [GetMetricDataV2](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetMetricDataV2.html). 

Rule: AVG\_HANDLE\_TIME metric value, over the given duration of 28800 seconds (8 hours), filtered by listed queues and channels ≥ 1800 (30 minutes), then perform a [RuleAction](https://docs.aws.amazon.com/connect/latest/APIReference/API_RuleAction.html).

```
{
    Operator: "NumberGreaterOrEqualTo", // also supports "NumberLessOrEqualTo"
    ComparisonValue: "$.MetricData.AVG_HANDLE_TIME",
    Operands: [1800],
    FilterClause: {
      LogicOperator: "AND", // Always "AND"
      Filters: [
        {
          Type: "MetricDataFilterByQueue",
          Data: ["c04377e2-db01-4182-bc02-4285a66279e7", "1e5a6965-7b64-420d-88a8-a83d2a15081d"],
        },
        {
          Type: "MetricDataFilterByChannel",
          Data: ["CHAT"],
        },
        {
          Type: "MetricDataDurationSeconds",
          Data: { Past: 28800 },
        },
      ],
    },
    Negate: false, // fixed value
  },
```

Supported End Dimensions (MetricDataGrouping): `QUEUE`, `AGENT` 

Required Filters: `MetricDataDurationSeconds`

Supported End Dimension filters: For QUEUE end dimension, `MetricDataFilterByQueue` and `MetricDataFilterByRoutingProfile` are supported. For AGENT end dimensions, `MetricDataFilterByQueue`, `MetricDataFilterByRoutingProfile`, `MetricDataFilterByAgent`, and `MetricDataFilterByAgentLevelX` are supported

Supported optional filters: `MetricDataFilterByChannel`

### AGENT\_OCCUPANCY
<a name="MetricCondition-AGENT_OCCUPANCY"></a>

For more information about the AGENT\_OCCUPANCY metric, see [GetMetricDataV2](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetMetricDataV2.html). 

Rule: AGENT\_OCCUPANCY metric value, over the given duration of 28800 seconds (8 hours), filtered by listed queues and channels ≥ 80%, then perform a [RuleAction](https://docs.aws.amazon.com/connect/latest/APIReference/API_RuleAction.html).

```
{
    Operator: "NumberGreaterOrEqualTo", // also supports "NumberLessOrEqualTo"
    ComparisonValue: "$.MetricData.AGENT_OCCUPANCY",
    Operands: [80],
    FilterClause: {
      LogicOperator: "AND", // Always "AND"
      Filters: [
        {
          Type: "MetricDataFilterByAgent",
          Data: ["c04377e2-db01-4182-bc02-4285a66279e7", "1e5a6965-7b64-420d-88a8-a83d2a15081d"],
        },
        {
          Type: "MetricDataDurationSeconds",
          Data: { Past: 300 },
        },
      ],
    },
    Negate: false, // fixed value
  },
```

Supported End Dimensions (MetricDataGrouping): `AGENT` 

Required Filters: `MetricDataDurationSeconds`

Supported End Dimension filters: `MetricDataFilterByAgent`, `MetricDataFilterByAgentLevelX`, `MetricDataFilterByRoutingProfile`

### SERVICE\_LEVEL
<a name="MetricCondition-SERVICE_LEVEL"></a>

For more information about the SERVICE\_LEVEL metric, see [GetMetricDataV2](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetMetricDataV2.html). 

Rule: SERVICE\_LEVEL metric value, over the given duration of 600 (10 minutes) metric value, over the given duration of 28800 seconds (8 hours), filtered by listed queues and channels ≤ 50%, then perform a [RuleAction](https://docs.aws.amazon.com/connect/latest/APIReference/API_RuleAction.html).

```
{
    Operator: "NumberLessOrEqualTo", // also supports "NumberGreaterOrEqualTo"
    ComparisonValue: "$.MetricData.SERVICE_LEVEL",
    Operands: [50],
    FilterClause: {
      LogicOperator: "AND", // Always "AND"
      Filters: [
        {
          Type: "MetricDataFilterByQueue",
          Data: ["c04377e2-db01-4182-bc02-4285a66279e7", "1e5a6965-7b64-420d-88a8-a83d2a15081d"],
        },
        {
          Type: "MetricDataFilterByChannel",
          Data: ["CHAT"],
        },
        {
          Type: "MetricDataDurationSeconds",
          Data: { Past: 28800 },
        },
        {
          Type: "MetricDataThresholdSeconds",
          Data: { Comparison: MetricThresholdComparison.LT, ThresholdValue: 600},
        },
      ],
    },
    Negate: false, // fixed value
  },
```

Supported End Dimensions (MetricDataGrouping): `QUEUE` 

Required filters: `MetricDataDurationSeconds`, `MetricDataThresholdSeconds`

Supported End Dimension filters: `MetricDataFilterByQueue`, `MetricDataFilterByRoutingProfile`

Supported optional filters: `MetricDataFilterByChannel`

### FLOWS\_STARTED
<a name="FLOWSSTARTED"></a>

For more information about the FLOWS\_STARTED metric, see [GetMetricDataV2](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetMetricDataV2.html).

Rule : FLOWS\_STARTED metric value, over the given duration of 300 seconds (5 minutes), filtered by listed flows and channels 10, then perform a [RuleAction](https://docs.aws.amazon.com/connect/latest/APIReference/API_RuleAction.html). 

```
{
    Operator: "NumberGreaterOrEqualTo", // also supports "NumberLessOrEqualTo"
    ComparisonValue: "$.MetricData.FLOWS_STARTED",
    Operands: [10],
    FilterClause: {
      LogicOperator: "AND", // Always "AND"
      Filters: [
        {
          Type: "MetricDataFilterByFlow",
          Data: ["c04377e2-db01-4182-bc02-4285a66279e7", "1e5a6965-7b64-420d-88a8-a83d2a15081d"],
        },
        {
          Type: "MetricDataDurationSeconds",
          Data: { Past: 300 }
        },
        {
          Type: "MetricDataFilterByChannel",
          Data: ["CHAT"],
        },
      ],
    },
    Negate: false, // Fixed value
}
```

Supported End Dimensions (MetricDataGrouping): `FLOW`

Required Filters: `MetricDataDurationSeconds`

Supported End Dimension filters: `MetricDataFilterByFlow`, `MetricDataFilterByFlowModule`

Supported optional filters: `MetricDataFilterByChannel`

### AVG\_FLOW\_TIME
<a name="AVG_FLOW_TIME"></a>

For more information about the AVG\_FLOW\_TIME metric, see [GetMetricDataV2](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetMetricDataV2.html).

Rule : `AVG_FLOW_TIME` metric value, over the given duration of 300 seconds (5 minutes), filtered by listed flows, flow outcomes and channels >= 600 (10 minutes), then perform a [RuleAction](https://docs.aws.amazon.com/connect/latest/APIReference/API_RuleAction.html).

```
{
    Operator: "NumberGreaterOrEqualTo", // also supports "NumberLessOrEqualTo"
    ComparisonValue: "$.MetricData.AVG_FLOW_TIME",
    Operands: [600],
    FilterClause: {
      LogicOperator: "AND", // Always "AND"
      Filters: [
        {
          Type: "MetricDataFilterByFlow",
          Data: ["5f873afb-f359-4c54-b626-ecad1bd3f774"],
        },
        {
          Type: "MetricDataFilterByFlowOutcomeType",
          Data: ["DROPPED", "TRANSFERRED_TO_QUEUE"],
        },
        {
          Type: "MetricDataDurationSeconds",
          Data: {
            "Past": 300
          },
        },
        {
          Type: "MetricDataFilterByChannel",
          Data: ["CHAT"],
        },
      ],
    },
    Negate: false, // Fixed value
}
```

Supported End Dimensions (MetricDataGrouping): `FLOW`

Required Filters: `MetricDataDurationSeconds`

Supported End Dimension filters: `MetricDataFilterByFlow`, `MetricDataFilterByFlowModule`, `MetricDataFilterByFlowOutcomeType`

Supported optional filters: `MetricDataFilterByChannel`

### MAX\_FLOW\_TIME
<a name="MAX_FLOW_TIME"></a>

For more information about the MAX\_FLOW\_TIME metric, see [GetMetricDataV2](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetMetricDataV2.html).

Rule : `MAX_FLOW_TIME` metric value, over the given duration of 300 seconds (5 minutes), filtered by listed flows, flow outcomes and channels >= 600 (10 minutes), then perform a [RuleAction](https://docs.aws.amazon.com/connect/latest/APIReference/API_RuleAction.html).

```
{
    Operator: "NumberGreaterOrEqualTo", // also supports "NumberLessOrEqualTo"
    ComparisonValue: "$.MetricData.MAX_FLOW_TIME",
    Operands: [600],
    FilterClause: {
      LogicOperator: "AND", // Always "AND"
      Filters: [
        {
          Type: "MetricDataFilterByFlow",
          Data: ["5f873afb-f359-4c54-b626-ecad1bd3f774"],
        },
        {
          Type: "MetricDataFilterByFlowOutcomeType",
          Data: ["DROPPED", "TRANSFERRED_TO_QUEUE"],
        },
        {
          Type: "MetricDataDurationSeconds",
          Data: {
            "Past": 300
          },
        },
        {
          Type: "MetricDataFilterByChannel",
          Data: ["CHAT"],
        },
      ],
    },
    Negate: false, // Fixed value
}
```

Supported End Dimensions (MetricDataGrouping): `FLOW`

Required Filters: `MetricDataDurationSeconds`

Supported End Dimension filters: `MetricDataFilterByFlow`, `MetricDataFilterByFlowModule`, `MetricDataFilterByFlowOutcomeType`

Supported optional filters: `MetricDataFilterByChannel`

### MIN\_FLOW\_TIME
<a name="MIN_FLOW_TIME"></a>

For more information about the MIN\_FLOW\_TIME metric, see [GetMetricDataV2](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetMetricDataV2.html).

Rule : `MIN_FLOW_TIME` metric value, over the given duration of 300 seconds (5 minutes), filtered by listed flows, flow outcomes and channels >= 600 (10 minutes), then perform a [RuleAction](https://docs.aws.amazon.com/connect/latest/APIReference/API_RuleAction.html).

```
{
    Operator: "NumberGreaterOrEqualTo", // also supports "NumberLessOrEqualTo"
    ComparisonValue: "$.MetricData.MIN_FLOW_TIME",
    Operands: [600],
    FilterClause: {
      LogicOperator: "AND", // Always "AND"
      Filters: [
        {
          Type: "MetricDataFilterByFlow",
          Data: ["5f873afb-f359-4c54-b626-ecad1bd3f774"],
        },
        {
          Type: "MetricDataFilterByFlowOutcomeType",
          Data: ["DROPPED", "TRANSFERRED_TO_QUEUE"],
        },
        {
          Type: "MetricDataDurationSeconds",
          Data: {
            "Past": 300
          },
        },
        {
          Type: "MetricDataFilterByChannel",
          Data: ["CHAT"],
        },
      ],
    },
    Negate: false, // Fixed value
}
```

Supported End Dimensions (MetricDataGrouping): `FLOW`

Required Filters: `MetricDataDurationSeconds`

Supported End Dimension filters: `MetricDataFilterByFlow`, `MetricDataFilterByFlowModule`, `MetricDataFilterByFlowOutcomeType`

Supported optional filters: `MetricDataFilterByChannel`

### FLOWS\_OUTCOME
<a name="FLOWS_OUTCOME"></a>

For more information about the FLOWS\_OUTCOME metric, see [GetMetricDataV2](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetMetricDataV2.html).

Rule : `FLOWS_OUTCOME` metric value, over the given duration of 300 seconds (5 minutes), filtered by listed flows, flow outcomes and channels >= 10, then perform a [RuleAction](https://docs.aws.amazon.com/connect/latest/APIReference/API_RuleAction.html).

```
{
    Operator: "NumberGreaterOrEqualTo", // also supports "NumberLessOrEqualTo"
    ComparisonValue: "$.MetricData.FLOWS_OUTCOME",
    Operands: [10],
    FilterClause: {
      LogicOperator: "AND", // Always "AND"
      Filters: [
        {
          Type: "MetricDataFilterByFlow",
          Data: ["5f873afb-f359-4c54-b626-ecad1bd3f774"],
        },
        {
          Type: "MetricDataFilterByFlowOutcomeType",
          Data: ["DROPPED", "TRANSFERRED_TO_QUEUE"],
        },
        {
          Type: "MetricDataDurationSeconds",
          Data: {
            "Past": 300
          },
        },
        {
          Type: "MetricDataFilterByChannel",
          Data: ["CHAT"],
        },
      ],
    },
    Negate: false, // Fixed value
}
```

Supported End Dimensions (MetricDataGrouping): `FLOW`

Required Filters: `MetricDataDurationSeconds`

Supported End Dimension filters: `MetricDataFilterByFlow`, `MetricDataFilterByFlowModule`, `MetricDataFilterByFlowOutcomeType`

Supported optional filters: `MetricDataFilterByChannel`

### PERCENT\_FLOWS\_OUTCOME
<a name="PERCENT_FLOWS_OUTCOME"></a>

For more information about the PERCENT\_FLOWS\_OUTCOME metric, see [GetMetricDataV2](https://docs.aws.amazon.com/connect/latest/APIReference/API_GetMetricDataV2.html).

Rule : `PERCENT_FLOWS_OUTCOME` metric value, over the given duration of 300 seconds (5 minutes), filtered by listed flows, flow outcomes and channels >= 50%, then perform a [RuleAction](https://docs.aws.amazon.com/connect/latest/APIReference/API_RuleAction.html).

```
{
    Operator: "NumberGreaterOrEqualTo", // also supports "NumberLessOrEqualTo"
    ComparisonValue: "$.MetricData.PERCENT_FLOWS_OUTCOME",
    Operands: [50],
    FilterClause: {
      LogicOperator: "AND", // Always "AND"
      Filters: [
        {
          Type: "MetricDataFilterByFlow",
          Data: ["5f873afb-f359-4c54-b626-ecad1bd3f774"],
        },
        {
          Type: "MetricDataFilterByFlowOutcomeType",
          Data: ["DROPPED", "TRANSFERRED_TO_QUEUE"],
        },
        {
          Type: "MetricDataDurationSeconds",
          Data: {
            "Past": 300
          },
        },
        {
          Type: "MetricDataFilterByChannel",
          Data: ["CHAT"],
        },
      ],
    },
    Negate: false, // Fixed value
}
```

Supported End Dimensions (MetricDataGrouping): `FLOW`

Required Filters: `MetricDataDurationSeconds`

Supported End Dimension filters: `MetricDataFilterByFlow`, `MetricDataFilterByFlowModule`, `MetricDataFilterByFlowOutcomeType`

Supported optional filters: `MetricDataFilterByChannel`

## Full examples
<a name="MetricCondition-examples"></a>

### Example 1
<a name="MetricCondition-example1"></a>

A rule with `AGENTS_AVAILABLE`, `OLDEST_CONTACT_AGE`, `CONTACTS_IN_QUEUE` in MetricGroup 1 and `AVG_QUEUE_ANSWER_TIME`, `AVG_HOLD_TIME`, `AVG_INTERACTION_TIME`, `AVG_HANDLE_TIME`, and `SERVICE_LEVEL` in Metric Group 2, both of which have End Dimension = `QUEUE`.

```
{
    "Operator": "OR",
    "Operands": [{
        "Operator": "AND",
        "Operands": [{
            "Operator": "NumberGreaterOrEqualTo",
            "ComparisonValue": "$.MetricData.AGENTS_AVAILABLE",
            "Operands": [0],
            "FilterClause": {
                "LogicOperator": "AND",
                "Filters": [{
                    "Type": "MetricDataFilterByQueue",
                    "Data": ["e7a11ddd-041d-449a-ab1e-6a493cb83626", "26b9c7f4-ed5c-4cd1-b751-2cbfb4c54ea2"]
                }, {
                    "Type": "MetricDataFilterByChannel",
                    "Data": ["VOICE"]
                }]
            },
            "Negate": false
        }, {
            "Operator": "NumberGreaterOrEqualTo",
            "ComparisonValue": "$.MetricData.CONTACTS_IN_QUEUE",
            "Operands": [0],
            "FilterClause": {
                "LogicOperator": "AND",
                "Filters": [{
                    "Type": "MetricDataFilterByQueue",
                    "Data": ["e7a11ddd-041d-449a-ab1e-6a493cb83626", "26b9c7f4-ed5c-4cd1-b751-2cbfb4c54ea2"]
                }, {
                    "Type": "MetricDataFilterByChannel",
                    "Data": ["VOICE"]
                }]
            },
            "Negate": false
        }, {
            "Operator": "NumberGreaterOrEqualTo",
            "ComparisonValue": "$.MetricData.OLDEST_CONTACT_AGE",
            "Operands": [0],
            "FilterClause": {
                "LogicOperator": "AND",
                "Filters": [{
                    "Type": "MetricDataFilterByQueue",
                    "Data": ["e7a11ddd-041d-449a-ab1e-6a493cb83626", "26b9c7f4-ed5c-4cd1-b751-2cbfb4c54ea2"]
                }, {
                    "Type": "MetricDataFilterByChannel",
                    "Data": ["VOICE"]
                }]
            },
            "Negate": false
        }]
    }, {
        "Operator": "OR",
        "Operands": [{
            "Operator": "NumberGreaterOrEqualTo",
            "ComparisonValue": "$.MetricData.AVG_HANDLE_TIME",
            "Operands": [0],
            "FilterClause": {
                "LogicOperator": "AND",
                "Filters": [{
                    "Type": "MetricDataFilterByQueue",
                    "Data": ["e7a11ddd-041d-449a-ab1e-6a493cb83626", "26b9c7f4-ed5c-4cd1-b751-2cbfb4c54ea2"]
                }, {
                    "Type": "MetricDataDurationSeconds",
                    "Data": {
                        "Past": 300
                    }
                }, {
                    "Type": "MetricDataFilterByChannel",
                    "Data": ["VOICE"]
                }]
            },
            "Negate": false
        }, {
            "Operator": "NumberGreaterOrEqualTo",
            "ComparisonValue": "$.MetricData.AVG_QUEUE_ANSWER_TIME",
            "Operands": [0],
            "FilterClause": {
                "LogicOperator": "AND",
                "Filters": [{
                    "Type": "MetricDataFilterByQueue",
                    "Data": ["e7a11ddd-041d-449a-ab1e-6a493cb83626", "26b9c7f4-ed5c-4cd1-b751-2cbfb4c54ea2"]
                }, {
                    "Type": "MetricDataDurationSeconds",
                    "Data": {
                        "Past": 300
                    }
                }, {
                    "Type": "MetricDataFilterByChannel",
                    "Data": ["VOICE"]
                }]
            },
            "Negate": false
        }, {
            "Operator": "NumberGreaterOrEqualTo",
            "ComparisonValue": "$.MetricData.AVG_INTERACTION_TIME",
            "Operands": [0],
            "FilterClause": {
                "LogicOperator": "AND",
                "Filters": [{
                    "Type": "MetricDataFilterByQueue",
                    "Data": ["e7a11ddd-041d-449a-ab1e-6a493cb83626", "26b9c7f4-ed5c-4cd1-b751-2cbfb4c54ea2"]
                }, {
                    "Type": "MetricDataDurationSeconds",
                    "Data": {
                        "Past": 300
                    }
                }, {
                    "Type": "MetricDataFilterByChannel",
                    "Data": ["VOICE"]
                }]
            },
            "Negate": false
        }, {
            "Operator": "NumberGreaterOrEqualTo",
            "ComparisonValue": "$.MetricData.AVG_HOLD_TIME",
            "Operands": [0],
            "FilterClause": {
                "LogicOperator": "AND",
                "Filters": [{
                    "Type": "MetricDataFilterByQueue",
                    "Data": ["e7a11ddd-041d-449a-ab1e-6a493cb83626", "26b9c7f4-ed5c-4cd1-b751-2cbfb4c54ea2"]
                }, {
                    "Type": "MetricDataDurationSeconds",
                    "Data": {
                        "Past": 300
                    }
                }, {
                    "Type": "MetricDataFilterByChannel",
                    "Data": ["VOICE"]
                }]
            },
            "Negate": false
        }, {
            "Operator": "NumberGreaterOrEqualTo",
            "ComparisonValue": "$.MetricData.SERVICE_LEVEL",
            "Operands": [0],
            "FilterClause": {
                "LogicOperator": "AND",
                "Filters": [{
                    "Type": "MetricDataFilterByQueue",
                    "Data": ["e7a11ddd-041d-449a-ab1e-6a493cb83626", "26b9c7f4-ed5c-4cd1-b751-2cbfb4c54ea2"]
                }, {
                    "Type": "MetricDataDurationSeconds",
                    "Data": {
                        "Past": 300
                    }
                }, {
                    "Type": "MetricDataThresholdSeconds",
                    "Data": {
                        "Comparison": "LT",
                        "ThresholdValue": 60
                    }
                }, {
                    "Type": "MetricDataFilterByChannel",
                    "Data": ["VOICE"]
                }]
            },
            "Negate": false
        }]
    }],
    "FilterClause": {
        "LogicOperator": "AND",
        "Filters": [{
            "Type": "MetricDataGrouping",
            "Data": ["QUEUE"]
        }]
    }
}
```

### Example 2
<a name="MetricCondition-example2"></a>

A rule with `AGENT_OCCUPANCY` in MetricGroup 1 and ` AGENT_ACTIVITY` and MetricGroup 2, with End Dimension = `AGENT`.

```
{
    "Operator": "OR",
    "Operands": [{
        "Operator": "AND",
        "Operands": [{
            "Operator": "NumberGreaterOrEqualTo",
            "ComparisonValue": "$.MetricData.AGENT_OCCUPANCY",
            "Operands": [0],
            "FilterClause": {
                "LogicOperator": "AND",
                "Filters": [{
                    "Type": "MetricDataFilterByAgent",
                    "Data": ["e7a11ddd-041d-449a-ab1e-6a493cb83626", "26b9c7f4-ed5c-4cd1-b751-2cbfb4c54ea2"]
                }, {
                    "Type": "MetricDataDurationSeconds",
                    "Data": {
                        "Past": 100
                    }
                }]
            },
            "Negate": false
        }]
    }, {
        "Operator": "AND",
        "Operands": [{
            "Operator": "EQUALS",
            "ComparisonValue": "$.MetricData.AGENT_ACTIVITY",
            "Operands": ["ee8c71b9-49c2-4d00-ab6d-244f2d9a5c58"],
            "FilterClause": {
                "LogicOperator": "AND",
                "Filters": [{
                    "Type": "MetricDataFilterByAgentHierarchyLevelOne",
                    "Data": ["b99ba702-b84b-4279-abad-5ceda9ff2640"]
                }, {
                    "Type": "MetricDataDurationSeconds",
                    "Data": {
                        "Past":600
                    }
                }]
            },
            "Negate": false
        }]
    }],
    "FilterClause": {
        "LogicOperator": "AND",
        "Filters": [{
            "Type": "MetricDataGrouping",
            "Data": ["AGENT"]
        }]
    }
}
```

### Example 3
<a name="MetricCondition-example3"></a>

A rule with `FLOWS_STARTED`, `AVG_FLOW_TIME`, `MAX_FLOW_TIME` in MetricGroup 1 and `FLOWS_OUTCOME`, `PERCENT_FLOWS_OUTCOME` and `MIN_FLOW_TIME` in Metric Group 2, both of which have End Dimension = `FLOW`.

```
{
  "Operator": "OR",
  "Operands": [
    {
      "Operator": "AND",
      "Operands": [
        {
          "Operator": "NumberGreaterOrEqualTo",
          "ComparisonValue": "$.MetricData.FLOWS_STARTED",
          "Operands": [
            10
          ],
          "FilterClause": {
            "LogicOperator": "AND",
            "Filters": [
              {
                "Type": "MetricDataFilterByFlow",
                "Data": [
                  "z2a11ddd-041d-449a-ab1e-6a493cb83621",
                  "y1b9c7f4-ed5c-4cd1-b751-2cbfb4c54ea3"
                ]
              },
              {
                "Type": "MetricDataFilterByChannel",
                "Data": [
                  "VOICE"
                ]
              },
              {
                "Type": "MetricDataDurationSeconds",
                "Data": {
                  "Past": 300
                }
              }
            ]
          },
          "Negate": false
        },
        {
          "Operator": "NumberGreaterOrEqualTo",
          "ComparisonValue": "$.MetricData.AVG_FLOW_TIME",
          "Operands": [
            600
          ],
          "FilterClause": {
            "LogicOperator": "AND",
            "Filters": [
              {
                "Type": "MetricDataFilterByFlow",
                "Data": [
                  "z2a11ddd-041d-449a-ab1e-6a493cb83621",
                  "y1b9c7f4-ed5c-4cd1-b751-2cbfb4c54ea3"
                ]
              },
              {
                "Type": "MetricDataFilterByFlowOutcomeType",
                "Data": [
                  "DROPPED",
                  "TRANSFERRED_TO_QUEUE"
                ]
              },
              {
                "Type": "MetricDataFilterByChannel",
                "Data": [
                  "VOICE"
                ]
              },
              {
                "Type": "MetricDataDurationSeconds",
                "Data": {
                  "Past": 300
                }
              }
            ]
          },
          "Negate": false
        },
        {
          "Operator": "NumberGreaterOrEqualTo",
          "ComparisonValue": "$.MetricData.MAX_FLOW_TIME",
          "Operands": [
            600
          ],
          "FilterClause": {
            "LogicOperator": "AND",
            "Filters": [
              {
                "Type": "MetricDataFilterByFlow",
                "Data": [
                  "z2a11ddd-041d-449a-ab1e-6a493cb83621",
                  "y1b9c7f4-ed5c-4cd1-b751-2cbfb4c54ea3"
                ]
              },
              {
                "Type": "MetricDataFilterByFlowOutcomeType",
                "Data": [
                  "DROPPED",
                  "TRANSFERRED_TO_QUEUE"
                ]
              },
              {
                "Type": "MetricDataFilterByChannel",
                "Data": [
                  "VOICE"
                ]
              },
              {
                "Type": "MetricDataDurationSeconds",
                "Data": {
                  "Past": 300
                }
              }
            ]
          },
          "Negate": false
        }
      ]
    },
    {
      "Operator": "OR",
      "Operands": [
        {
          "Operator": "NumberGreaterOrEqualTo",
          "ComparisonValue": "$.MetricData.FLOWS_OUTCOME",
          "Operands": [
            10
          ],
          "FilterClause": {
            "LogicOperator": "AND",
            "Filters": [
              {
                "Type": "MetricDataFilterByFlow",
                "Data": [
                  "z2a11ddd-041d-449a-ab1e-6a493cb83621",
                  "y1b9c7f4-ed5c-4cd1-b751-2cbfb4c54ea3"
                ]
              },
              {
                "Type": "MetricDataFilterByFlowOutcomeType",
                "Data": [
                  "DROPPED",
                  "TRANSFERRED_TO_QUEUE"
                ]
              },
              {
                "Type": "MetricDataFilterByChannel",
                "Data": [
                  "VOICE"
                ]
              },
              {
                "Type": "MetricDataDurationSeconds",
                "Data": {
                  "Past": 300
                }
              }
            ]
          },
          "Negate": false
        },
        {
          "Operator": "NumberGreaterOrEqualTo",
          "ComparisonValue": "$.MetricData.PERCENT_FLOWS_OUTCOME",
          "Operands": [
            50
          ],
          "FilterClause": {
            "LogicOperator": "AND",
            "Filters": [
              {
                "Type": "MetricDataFilterByFlow",
                "Data": [
                  "z2a11ddd-041d-449a-ab1e-6a493cb83621",
                  "y1b9c7f4-ed5c-4cd1-b751-2cbfb4c54ea3"
                ]
              },
              {
                "Type": "MetricDataFilterByFlowOutcomeType",
                "Data": [
                  "DROPPED",
                  "TRANSFERRED_TO_QUEUE"
                ]
              },
              {
                "Type": "MetricDataFilterByChannel",
                "Data": [
                  "VOICE"
                ]
              },
              {
                "Type": "MetricDataDurationSeconds",
                "Data": {
                  "Past": 300
                }
              }
            ]
          },
          "Negate": false
        },
        {
          "Operator": "NumberGreaterOrEqualTo",
          "ComparisonValue": "$.MetricData.MIN_FLOW_TIME",
          "Operands": [
            600
          ],
          "FilterClause": {
            "LogicOperator": "AND",
            "Filters": [
              {
                "Type": "MetricDataFilterByFlow",
                "Data": [
                  "z2a11ddd-041d-449a-ab1e-6a493cb83621",
                  "y1b9c7f4-ed5c-4cd1-b751-2cbfb4c54ea3"
                ]
              },
              {
                "Type": "MetricDataFilterByFlowOutcomeType",
                "Data": [
                  "DROPPED",
                  "TRANSFERRED_TO_QUEUE"
                ]
              },
              {
                "Type": "MetricDataFilterByChannel",
                "Data": [
                  "VOICE"
                ]
              },
              {
                "Type": "MetricDataDurationSeconds",
                "Data": {
                  "Past": 300
                }
              }
            ]
          },
          "Negate": false
        }
      ]
    }
  ],
  "FilterClause": {
    "LogicOperator": "AND",
    "Filters": [
      {
        "Type": "MetricDataGrouping",
        "Data": [
          "FLOW"
        ]
      }
    ]
  }
}
```

<!-- END AWS SOURCE PAGE 0110 -->

<!-- BEGIN AWS SOURCE PAGE 0111 -->
<!-- Navigation title: OnContactEvaluationSubmit -->
<!-- Navigation path: 5.3.2 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/OnContactEvaluationSubmit.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/OnContactEvaluationSubmit.md -->
<!-- Raw bytes: 9958 -->
<!-- Raw SHA-256: 38488d8a7e5165571c1b97523d962199a7f319f07892c4c0b9a07936bc95953c -->



# OnContactEvaluationSubmit
<a name="OnContactEvaluationSubmit"></a>

## Agent Hierarchy
<a name="agent-hierarchy-contact"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - Agent hierarchy ARNs.
+ ComparisonValue - "$.ContactLens.ContactEvaluation.Agent.HierarchyGroup.ARN"
+ Negate - false

## Initiation Method
<a name="initiation-method-contact"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - A validated enum set of possible values. Possible values are as follows:
  + 'INBOUND'
  + 'OUTBOUND'
  + 'TRANSFER'
  + 'QUEUE\_TRANSFER'
  + 'CALLBACK'
  + 'API'
  + 'DISCONNECT'
+ ComparisonValue - "$.ContactLens.ContactEvaluation.InitiationMethod"
+ Negate - false

## DisconnectReason
<a name="disconnect-reason-contact"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - A validated enum set of possible values. Possible values are as follows:
  + 'TELECOM\_BUSY'
  + 'TELECOM\_NUMBER\_INVALID'
  + 'TELECOM\_POTENTIAL\_BLOCKING'
  + 'TELECOM\_UNANSWERED'
  + 'TELECOM\_TIMEOUT'
  + 'TELECOM\_ORIGINATOR\_CANCEL'
  + 'TELECOM\_PROBLEM'
  + 'CUSTOMER\_NEVER\_ARRIVED'
  + 'THIRD\_PARTY\_DISCONNECT'
  + 'CUSTOMER\_DISCONNECT'
  + 'AGENT\_DISCONNECT'
  + 'BARGED'
  + 'CONTACT\_FLOW\_DISCONNECT'
  + 'OTHER'
  + 'OUTBOUND\_DESTINATION\_ENDPOINT\_ERROR'
  + 'OUTBOUND\_RESOURCE\_ERROR'
  + 'OUTBOUND\_ATTEMPT\_FAILED'
  + 'EXPIRED'
  + 'AGENT\_NETWORK\_DISCONNECT'
  + 'CUSTOMER\_CONNECTION\_NOT\_ESTABLISHED'
  + 'API'
  + 'IDLE\_DISCONNECT'
  + 'SYSTEM\_ERROR'
  + 'AGENT\_COMPLETED'
  + 'TRANSFERRED'
  + 'DISCARDED'
+ ComparisonValue - "$.ContactLens.ContactEvaluation.DisconnectReason"
+ Negate - false

## Routing Profile
<a name="routing-profile-contact"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - Routing profile ARNs.
+ ComparisonValue - "$.ContactLens.ContactEvaluation.Agent.RoutingProfile"
+ Negate - false

## PotentialDisconnectIssue
<a name="potential-disconnect-issue-contact"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY" or "EQUALS"
+ Operands - A validated enum of possible values.
+ ComparisonValue - "$.ContactLens.ContactEvaluation.PotentialDisconnectIssue"
+ Negate - false

## Custom User-Defined Segment Attribute
<a name="custom-user-defined-segment-attribute-contact"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - A list of segment attribute values. The values must be a value in the pre-defined attribute resource.
+ ComparisonValue - "$.ContactLens.ContactEvaluation.SegmentAttributes.UserDefined.[KEY]"

  The KEY must be an instance pre-defined attribute resource.
+ Negate - false or true

## ContactEvaluation - Results available condition
<a name="ContactEvaluation-results"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is the evaluation form ID. 
+ ComparisonValue – "$.ContactLens.ContactEvaluation.Form.FormId"
+ Negate - false

## ContactEvaluation - Form score condition
<a name="ContactEvaluation-formscore"></a>

ContactEvaluation form score condition has a compound condition format where Operator is an AND condition and its operands consist of two conditions that represent the form and the form score. 

**Parameters that represent the form**: See [ContactEvaluation - Results available condition](https://docs.aws.amazon.com/connect/latest/APIReference/OnContactEvaluationSubmit.html#ContactEvaluation-results)

**Parameters that represent the form score:**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is the form score. 
+ ComparisonValue – "$.ContactLens.ContactEvaluation.Form.Score"
+ Negate - false

Following is an example.

```
{
    "Operator": "AND",
    "Operands": [
        {
            "Operator": "EQUALS",
            "Operands": ["11111111-1234-5678-9123-12345678012"],
            "ComparisonValue": "$.ContactLens.ContactEvaluation.Form.FormId",
            "Negate": false
        },
        {
            "Operator": "NumberLessOrEqualTo",
            "Operands": [50],
            "ComparisonValue": "$.ContactLens.ContactEvaluation.Form.Score",
            "Negate":false
        },
    ]
}
```

## ContactEvaluation - Section Score
<a name="ContactEvaluation-sectionscore"></a>

ContactEvaluation section score condition has a compound condition format where Operator is an AND condition and its operands consist of three conditions that represent the form, section, and section score respectively.

**Parameters that represent the form**: See [ContactEvaluation - Results available condition](https://docs.aws.amazon.com/connect/latest/APIReference/OnContactEvaluationSubmit.html#ContactEvaluation-results)

**Parameters that represent the section:**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is the section reference ID. 
+ ComparisonValue – "$.ContactLens.ContactEvaluation.Section.SectionRefId"
+ Negate - false

**Parameters that represent the section score:**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is the section score. 
+ ComparisonValue – "$.ContactLens.ContactEvaluation.Section.Score"
+ Negate - false

Following is an example.

```
{
    "Operator": "AND",
    "Operands": [
        {
            "Operator": "EQUALS",
            "Operands": ["11111111-1234-5678-9123-12345678012"],
            "ComparisonValue": "$.ContactLens.ContactEvaluation.Form.FormId",
            "Negate": false
        },
        {
            "Operator": "EQUALS",
            "Operands": ["s12345678"],
            "ComparisonValue": "$.ContactLens.ContactEvaluation.Section.SectionRefId",
            "Negate":false
        },
        {
            "Operator": "NumberLessOrEqualTo",
            "Operands": [50],
            "ComparisonValue": "$.ContactLens.ContactEvaluation.Section.Score",
            "Negate":false
        },
    ]
}
```

## ContactEvaluation - Question and Answer
<a name="ContactEvaluation-qa"></a>

ContactEvaluation question and answer condition has a compound condition format where Operator is an AND condition and its operands consist of three conditions that represent the form, question, and answer value respectively.

**Parameters that represent the form**: See [ContactEvaluation - Results available condition](https://docs.aws.amazon.com/connect/latest/APIReference/OnContactEvaluationSubmit.html#ContactEvaluation-results)

**Parameters that represent the question:**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is the question reference ID. 
+ ComparisonValue – "$.ContactLens.ContactEvaluation.Question.QuestionRefId"
+ Negate - false

**Parameters that represent a numeric answer:**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is the answer value. 
+ ComparisonValue – "$.ContactLens.ContactEvaluation.Question.Answer.Value"
+ Negate - false

Following is an example for a numeric question type.

```
{
    "Operator": "AND",
    "Operands": [
        {
            "Operator": "EQUALS",
            "Operands": ["11111111-1234-5678-9123-12345678012"],
            "ComparisonValue": "$.ContactLens.ContactEvaluation.Form.FormId",
            "Negate": false
        },
        {
            "Operator": "EQUALS",
            "Operands": ["s12345678"],
            "ComparisonValue": "$.ContactLens.ContactEvaluation.Question.QuestionRefId",
            "Negate":false
        },
        {
            "Operator": "NumberLessOrEqualTo",
            "Operands": [5],
            "ComparisonValue": "$.ContactLens.ContactEvaluation.Question.Answer.Value",
            "Negate":false
        }
    ]
}
```

**Parameters that represent a single select answer:**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is the answer reference ID.
+ ComparisonValue – "$.ContactLens.ContactEvaluation.Question.Answer.ValueRefId"
+ Negate - true/false. If set to true, it means *The answer is not equal to the answer reference ID specified in the Operands*.

Following is an example for single select question type.

```
{
    "Operator": "AND",
    "Operands": [
        {
            "Operator": "EQUALS",
            "Operands": ["11111111-1234-5678-9123-12345678012"],
            "ComparisonValue": "$.ContactLens.ContactEvaluation.Form.FormId",
            "Negate": false
        },
        {
            "Operator": "EQUALS",
            "Operands": ["q12345678"],
            "ComparisonValue": "$.ContactLens.ContactEvaluation.Question.QuestionRefId",
            "Negate":false
        },
        { // for single select question type
            "Operator": "EQUALS",
            "Operands": ["o12345678"],
            "ComparisonValue": "$.ContactLens.ContactEvaluation.Question.Answer.ValueRefId",
            "Negate":false
       },
    ]
}
```

## ContactEvaluation - agent condition
<a name="ContactEvaluation-ac"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of agent IDs. 
+ ComparisonValue – "$.ContactLens.ContactEvaluation.Agent.AgentId"
+ Negate - false

## ContactEvaluation - queue condition
<a name="ContactEvaluation-qc"></a>

**Parameters**
+ Operator – "EQUALS"
+ Operands – No value 
+ ComparisonValue – "$.ContactLens.ContactEvaluation.Queue.QueueId"
+ Negate - false

## ContactEvaluation - contact attributes condition
<a name="ContactEvaluation-cac"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is the contact attribute value.
+ ComparisonValue – "$.ContactLens.ContactEvaluation.ContactAttribute.{{YOUR\_ATTRIBUTE\_KEY}}"
+ Negate - true/false. If set to true, it means {{YOUR\_ATTRIBUTE\_KEY}} does not equal to the attribute value specified in the Operands.

<!-- END AWS SOURCE PAGE 0111 -->

<!-- BEGIN AWS SOURCE PAGE 0112 -->
<!-- Navigation title: OnPostCallAnalysisAvailable -->
<!-- Navigation path: 5.3.3 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/OnPostCallAnalysisAvailable.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/OnPostCallAnalysisAvailable.md -->
<!-- Raw bytes: 17068 -->
<!-- Raw SHA-256: 4e90407a119c73ff05b40e863f8412f2a2fc74c09a38df990de7385b695a9bd4 -->



# OnPostCallAnalysisAvailable
<a name="OnPostCallAnalysisAvailable"></a>

## Agent Hierarchy
<a name="agent-hierarchy"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - Agent hierarchy ARNs.
+ ComparisonValue - "$.ContactLens.PostCall.Agent.HierarchyGroup.ARN"
+ Negate - false

## NonTalkTimePct
<a name="non-talk-time-pct"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands - An array of numbers, array length can only be 1. Value is an integer between 0 and 100.
+ ComparisonValue - "$.ContactLens.PostCall.Agent.NonTalkTimePct"
+ Negate - false

## Customer Hold Duration Pct
<a name="customer-hold-duration-pct"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands - An array of number, array length can only be 1. Value is an integer between 0 and 100.
+ ComparisonValue - "$.ContactLens.PostCall.Agent.CustomerHoldDurationPct"
+ Negate - false

## Initiation Method
<a name="initiation-method"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - A validated enum set of possible values. Possible values are as follows:
  + 'INBOUND'
  + 'OUTBOUND'
  + 'TRANSFER'
  + 'QUEUE\_TRANSFER'
  + 'CALLBACK'
  + 'API'
  + 'DISCONNECT'
+ ComparisonValue - "$.ContactLens.PostCall.InitiationMethod"
+ Negate - false

## DisconnectReason
<a name="disconnect-reason"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - A validated enum set of possible values. Possible values are as follows:
  + 'TELECOM\_BUSY'
  + 'TELECOM\_NUMBER\_INVALID'
  + 'TELECOM\_POTENTIAL\_BLOCKING'
  + 'TELECOM\_UNANSWERED'
  + 'TELECOM\_TIMEOUT'
  + 'TELECOM\_ORIGINATOR\_CANCEL'
  + 'TELECOM\_PROBLEM'
  + 'CUSTOMER\_NEVER\_ARRIVED'
  + 'THIRD\_PARTY\_DISCONNECT'
  + 'CUSTOMER\_DISCONNECT'
  + 'AGENT\_DISCONNECT'
  + 'BARGED'
  + 'CONTACT\_FLOW\_DISCONNECT'
  + 'OTHER'
  + 'OUTBOUND\_DESTINATION\_ENDPOINT\_ERROR'
  + 'OUTBOUND\_RESOURCE\_ERROR'
  + 'OUTBOUND\_ATTEMPT\_FAILED'
  + 'EXPIRED'
  + 'AGENT\_NETWORK\_DISCONNECT'
  + 'CUSTOMER\_CONNECTION\_NOT\_ESTABLISHED'
  + 'API'
  + 'IDLE\_DISCONNECT'
  + 'SYSTEM\_ERROR'
  + 'AGENT\_COMPLETED'
  + 'TRANSFERRED'
  + 'DISCARDED'
+ ComparisonValue - "$.ContactLens.PostCall.DisconnectReason"
+ Negate - false

## Absolute Talk Time
<a name="absolute-talk-time"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands - An integer.
+ ComparisonValue - "$.ContactLens.PostCall.TalkTime.TotalTimeSecs"
+ FilterClause - 

  ```
  { // required!!
          LogicOperator: 'AND', // has to be 'AND'
          Filters: [ // only allows one of the object
            {
              Type: 'ParticipantRole',
              Data: 'AGENT', // 'AGENT' or 'CUSTOMER'
            },
          ],
        },
  ```
+ Negate - false

## Maximum (Highest) Loudness Score
<a name="max-loudness-score"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands - an integer (decibels). 
+ ComparisonValue - "$.ContactLens.PostCall.Loudness.HighestLoudnessScore"
+ FilterClause - 

  ```
  {
          LogicOperator: 'AND', // has to be AND
          Filters: [ // only one object
            {
              Type: 'ParticipantRole',
              Data: 'CUSTOMER', // or 'AGENT'
            },
          ],
        },
  ```
+ Negate - false

## After Contact Work Duration
<a name="after-contact-work-duration"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands - A positive integer or zero.
+ ComparisonValue - "$.ContactLens.PostCall.Agent.AfterContactWorkDurationSecs"
+ Negate - false

## Routing profile
<a name="routing-profile"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - Routing profile ARNs:
+ ComparisonValue - "$.ContactLens.PostCall.Agent.RoutingProfile"
+ Negate - false

## PotentialDisconnectIssue
<a name="potential-disconnect-issue"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY" \| "EQUALS"
+ Operands - A validated enum of possible values.
+ ComparisonValue - "$.ContactLens.PostCall.PotentialDisconnectIssue"
+ Negate - false

## Custom User-Defined Segment Attribute
<a name="custom-user-defined-segment-attribute"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - A list of segment attribute values. The values must be a value in the pre-defined attribute resource.
+ ComparisonValue - "$.ContactLens.PostCall.SegmentAttributes.UserDefined.[KEY]"

  The KEY must be an instance pre-defined attribute resource.
+ Negate - false or true

## Connect AI Agent
<a name="connect-ai-agent"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - A list of strings. Strings are either a list of different UUIDs by themselves or a list of strings prefixed with the same UUID, with different possible version numbers uuid:2 and uuid:3. For example:
  + Different UUIDs by themselves: ['30682191-2312-4c27-9fc1-752e7a399d52', '2b81c7d5-85bc-459f-b605-0f5280a4301e']
  + Prefixed with the same UUID with different possible version numbers: ['30682191-2312-4c27-9fc1-752e7a399d52:1', '30682191-2312-4c27-9fc1-752e7a399d52:2']
+ ComparisonValue - "$.ContactLens.PostCall.AiAgent.IdWithVersion"
+ FilterClause - 

  ```
  [
            { // REQUIRED filter 
              Type: 'AiAgentUseCase',
              Data: {
                Value: 'SelfService', // or 'AgentAssistance'
              },
            },
            { // OPTIONAL filter
              Type: 'AiAgentEscalatedToHuman',
              Data: 'TRUE', // or 'FALSE'
            },
          ],
        },
  ```
+ Negate - false

## PostCall words or phrases - Exact match
<a name="postcall-exactmatch"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of strings
+ ComparisonValue – "$.ContactLens.PostCall.ExactMatch.Transcript"
+ FilterClause –

  ```
  {
      "LogicOperator": "AND", // Only "AND" is supported
      "Filters": [
          {
              "Type": "PostCallContactPeriodSeconds", // Optional filter type. If omitted, the rule applies to the full contact
              "Data": { // Either "First" or "Last" needs to be specified. 
                  "First": number
               }
          },
          {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER" | "AGENT" | "ANY"
          }
      ]
  }
  ```
+ Negate - true or false. If set to true, it means *If transcript does not contain any of the words mentioned in the Operands*.

## PostCall words or phrases - Semantic match
<a name="postcall-semanticmatch"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of strings
+ ComparisonValue – "$.ContactLens.PostCall.SemanticMatch.Transcript"
+ FilterClause –

  ```
  {
      "LogicOperator": "AND", // Only "AND" is supported
      "Filters": [
          {
              "Type": "PostCallContactPeriodSeconds", // Optional filter type. If omitted, the rule applies to the full contact
              "Data": { // Either "First" or "Last" needs to be specified. 
                  "First": number
               }
          },
          {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER" | "AGENT" | "ANY"
          }
      ]
  }
  ```
+ Negate - true or false. If set to true, it means *If transcript does not contain any of the words mentioned in the Operands*.

## PostCall natural language - Semantic match
<a name="postcall-semanticmatch-nl"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – A list with a single string
+ ComparisonValue – "$.ContactLens.PostCall.SemanticMatch.Phrase"
+ FilterClause –

  ```
  {
       Operator: "EQUALS",
       Operands: [
            "Customer called to change their address and agent proceeded with the address change during the call."
       ],
       ComparisonValue: "$.ContactLens.PostCall.SemanticMatch.Phrase",
       Negate: true or false
  },
  ```
+ Negate - true or false. If set to true, it means *If transcript does not contain any of the words mentioned in the Operands*.

## PostCall words or phrases - Pattern match
<a name="postcall-patternmatch"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of pattern match objects. See [PatternMatch Operands](https://docs.aws.amazon.com/connect/latest/adminguide/patternmatch-operands.html). 
+ ComparisonValue – "$.ContactLens.PostCall.PatternMatch.Transcript"
+ FilterClause –

  ```
  {
      "LogicOperator": "AND", // Only "AND" is supported
      "Filters": [
          {
              "Type": "PostCallContactPeriodSeconds", // Optional filter type. If omitted, the rule applies to the full contact
              "Data": { // Either "First" or "Last" needs to be specified. 
                  "First": number
               }
          },
          {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER" | "AGENT" | "ANY"
          },
          {
              "Type": "PatternMatchLanguageFilter",
              "Data": "EN"|"ES"|"AR"|"DE"|"FR"|"HI"|"IT"|"PT"|"KO"|"JA"|"ZH"
          }
      ]
  }
  ```
+ Negate - true or false. If set to true, it means *If transcript does not contain any of the words mentioned in the Operands*.

## PostCall agent condition
<a name="postcall-agentcondition"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of agent IDs
+ ComparisonValue – "$.ContactLens.PostCall.Agent.AgentId"
+ Negate - false

## PostCall queue condition
<a name="postcall-queuecondition"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of queue IDs.
+ ComparisonValue – "$.ContactLens.PostCall.Queue.QueueId"
+ Negate - false

## PostCall no queue condition
<a name="postcall-noqueuecondition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – No value.
+ ComparisonValue – "$.ContactLens.PostCall.Queue.QueueId"
+ Negate - false

## PostCall contact attributes condition
<a name="postcall-attributescondition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is the contact attribute value. 
+ ComparisonValue – "$.ContactLens.PostCall.ContactAttribute.{{YOUR\_ATTRIBUTE\_KEY}}"
+ Negate - true/false. If set to true, it means *{{YOUR\_ATTRIBUTE\_KEY}} does not equal to the attribute value specified in the Operands. *.

## PostCall sentiment state condition
<a name="postcall-sentimentstatecondition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is one of "POSITIVE", "NEGATIVE", "NEUTRAL". 
+ ComparisonValue – "$.ContactLens.PostCall.Sentiment.State"
+ FilterClause – 

  ```
  {
      "LogicOperator": "AND", // Only "AND" is supported
      "Filters": [
          {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER" | "AGENT" | "ANY"
          },
      ]
  }
  ```
+ Negate - false

## PostCall sentiment overall score condition
<a name="postcall-sentimentoverallscorecondition"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer between -5 and 5, inclusive. 
+ ComparisonValue – "$.ContactLens.PostCall.Sentiment.OverallScore"
+ FilterClause – 

  ```
  {
      "LogicOperator": "AND", // Only "AND" is supported
      "Filters": [
          {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER" | "AGENT" | "ANY"
          },
      ]
  }
  ```
+ Negate - false

## PostCall sentiment score shift condition
<a name="postcall-sentimentscoreshiftcondition"></a>

PostCall sentiment score shift condition has a compound condition format where Operator is an AND condition and its operands consist of two conditions that represent beginning and end score respectively. 

**Parameters that represent the beginning score**
+ Operator - "NumberLessOrEqualTo \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer between -5 and 5, inclusive. 
+ ComparisonValue – "$.ContactLens.PostCall.Sentiment.Score.Beginning"
+ FilterClause – 

  ```
  {
      "LogicOperator": "AND", // Only "AND" is supported
      "Filters": [
          {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER" | "AGENT" | "ANY"
          },
      ]
  }
  ```
+ Negate - false

**Parameters that represent the end score**
+ Operator - "NumberLessOrEqualTo \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer between -5 and 5, inclusive. 
+ ComparisonValue – "$.ContactLens.PostCall.Sentiment.Score.End"
+ FilterClause – 

  ```
  {
      "LogicOperator": "AND", // Only "AND" is supported
      "Filters": [
          {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER" | "AGENT" | "ANY"
          },
      ]
  }
  ```
+ Negate - false

Following is an example:

```
{
        "Operator": "AND",
        "Operands": [
          {
            "Operator": "NumberGreaterOrEqualTo",
            "Operands": [
              2
            ],
            "ComparisonValue": "$.ContactLens.PostCall.Sentiment.Score.Beginning",
            "FilterClause": {
              "LogicOperator": "AND",
              "Filters": [
                {
                  "Type": "ParticipantRole",
                  "Data": "AGENT"
                }
              ]
            },
            "Negate": false
          },
          {
            "Operator": "NumberGreaterOrEqualTo",
            "Operands": [
              3
            ],
            "ComparisonValue": "$.ContactLens.PostCall.Sentiment.Score.End",
            "FilterClause": {
              "LogicOperator": "AND",
              "Filters": [
                {
                  "Type": "ParticipantRole",
                  "Data": "AGENT"
                }
              ]
            },
            "Negate": false
          }
        ]
      }
```

**Parameters for overall score**
+ Operator - "NumberLessOrEqualTo \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer between -5 and 5, inclusive. 
+ ComparisonValue – "$.ContactLens.PostCall.Sentiment.OverallScore"
+ FilterClause – 

  ```
  {
      "LogicOperator": "AND", // Only "AND" is supported
      "Filters": [
          {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER" | "AGENT" | "ANY"
          },
      ]
  }
  ```
+ Negate - false

## PostCall total non-talk time condition
<a name="postcall-nontalktimecondition"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer with minimum value 1. 
+ ComparisonValue – "$.ContactLens.PostCall.NonTalkTime.TotalTimeSecs"
+ Negate - false

## PostCall longest non-talk time condition
<a name="postcall-longestnontalktimecondition"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer with minimum value 1. 
+ ComparisonValue – "$.ContactLens.PostCall.NonTalkTime.LongestTimeSecs"
+ Negate - false

## PostCall interruption condition
<a name="postcall-interruptioncondition"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer with minimum value 1. 
+ ComparisonValue – "$.ContactLens.PostCall.Interruptions.Instances"
+ Negate - false

## PostCall total hold time condition
<a name="postcall-holdtimecondition"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer with minimum value 1. 
+ ComparisonValue – "$.ContactLens.PostCall.Agent.CustomerHoldDurationSecs"
+ Negate - false

## PostCall longest hold time condition
<a name="postcall-longholdcondition"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer with minimum value 1. 
+ ComparisonValue – "$.ContactLens.PostCall.Agent.LongestHoldDurationSecs"
+ Negate - false

## PostCall number of holds condition
<a name="postcall-numberholdcondition"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer with minimum value 1. 
+ ComparisonValue – "$.ContactLens.PostCall.Agent.NumberOfHolds"
+ Negate - false

## PostCall agent interaction duration condition
<a name="postcall-agentinteractiondurationcondition"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer with minimum value 1. 
+ ComparisonValue – "$.ContactLens.PostCall.Agent.AgentInteractionDurationSecs"
+ Negate - false

<!-- END AWS SOURCE PAGE 0112 -->

<!-- BEGIN AWS SOURCE PAGE 0113 -->
<!-- Navigation title: OnRealTimeCallAnalysisAvailable -->
<!-- Navigation path: 5.3.4 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/OnRealTimeCallAnalysisAvailable.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/OnRealTimeCallAnalysisAvailable.md -->
<!-- Raw bytes: 3105 -->
<!-- Raw SHA-256: 0e7c249d380b44695205b398035c3a07701294cf6964cdedf46acadca5143beb -->



# OnRealTimeCallAnalysisAvailable
<a name="OnRealTimeCallAnalysisAvailable"></a>

## RealTimeCall words or phrases - Exact match
<a name="realtime-exactmatch"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of strings
+ ComparisonValue – "$.ContactLens.RealTimeCall.ExactMatch.Transcript"
+ FilterClause –

  ```
  {
      "LogicOperator": "AND", // Only "AND" is supported
      "Filters": [
          {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER" | "AGENT" | "ANY"
          }
      ]
  }
  ```
+ Negate - false.

## RealTimeCall words or phrases - Pattern match
<a name="realtime-patternmatch"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of pattern match objects. See [PatternMatch Operands](https://docs.aws.amazon.com/connect/latest/adminguide/patternmatch-operands.html). 
+ ComparisonValue – "$.ContactLens.RealTimeCall.PatternMatch.Transcript"
+ FilterClause –

  ```
  {
      "LogicOperator": "AND", // Only "AND" is supported
      "Filters": [
          {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER" | "AGENT" | "ANY"
          },
          {
              "Type": "PatternMatchLanguageFilter",
              "Data": "EN"|"ES"|"AR"|"DE"|"FR"|"HI"|"IT"|"PT"|"KO"|"JA"|"ZH"
          }
      ]
  }
  ```
+ Negate - false

## RealTimeCall agent condition
<a name="realtime-agentcondition"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of agent IDs 
+ ComparisonValue – "$.ContactLens.RealTimeCall.Agent.AgentId"
+ Negate - false

## RealTimeCall queue condition
<a name="realtime-queuecondition"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of queue IDs 
+ ComparisonValue – "$.ContactLens.RealTimeCall.Queue.QueueId"
+ Negate - true/false. If set to true, it means *If queue is not any of the queues mentioned in the Operands*.

## RealTimeCall contact attributes condition
<a name="realtime-attributescondition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is the contact attribute value. 
+ ComparisonValue – "$.ContactLens.RealTimeCall.ContactAttribute.{{YOUR\_ATTRIBUTE\_KEY}}"
+ Negate - true/false. If set to true, it means *{{YOUR\_ATTRIBUTE\_KEY}} does not equal to the attribute value specified in the Operands *.

## RealTimeCall sentiment state condition
<a name="realtime-sentimentstatecondition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is one of "POSITIVE", "NEGATIVE", "NEUTRAL". 
+ ComparisonValue – "$.ContactLens.RealTimeCall.Sentiment.State"
+ FilterClause – 

  ```
  {
      "LogicOperator": "AND", // Only "AND" is supported
      "Filters": [
          {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER" | "AGENT" | "ANY"
          },
          {
              "Type": "RealTimeCallContactPeriodSeconds",
              "Data": {
                  "Past": number
              }
          }
      ]
  }
  ```
+ Negate - false

<!-- END AWS SOURCE PAGE 0113 -->

<!-- BEGIN AWS SOURCE PAGE 0114 -->
<!-- Navigation title: OnPostChatAnalysisAvailable -->
<!-- Navigation path: 5.3.5 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/OnPostChatAnalysisAvailable.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/OnPostChatAnalysisAvailable.md -->
<!-- Raw bytes: 13982 -->
<!-- Raw SHA-256: 0f49e08008eb4406f04f3e20796e0239db1544c5aad866dd5241c5f5d32d509d -->



# OnPostChatAnalysisAvailable
<a name="OnPostChatAnalysisAvailable"></a>

## Agent Hierarchy
<a name="agent-hierarchy-chat"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - Agent hierarchy ARNs.
+ ComparisonValue - "$.ContactLens.PostChat.Agent.HierarchyGroup.ARN"
+ Negate - false

## Initiation Method
<a name="initiation-method-chat"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - A validated enum set of possible values. Possible values are as follows:
  + 'INBOUND'
  + 'OUTBOUND'
  + 'TRANSFER'
  + 'QUEUE\_TRANSFER'
  + 'CALLBACK'
  + 'API'
  + 'DISCONNECT'
+ ComparisonValue - "$.ContactLens.PostChat.InitiationMethod"
+ Negate - false

## DisconnectReason
<a name="disconnect-reason-chat"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - A validated enum set of possible values. Possible values are as follows:
  + 'TELECOM\_BUSY'
  + 'TELECOM\_NUMBER\_INVALID'
  + 'TELECOM\_POTENTIAL\_BLOCKING'
  + 'TELECOM\_UNANSWERED'
  + 'TELECOM\_TIMEOUT'
  + 'TELECOM\_ORIGINATOR\_CANCEL'
  + 'TELECOM\_PROBLEM'
  + 'CUSTOMER\_NEVER\_ARRIVED'
  + 'THIRD\_PARTY\_DISCONNECT'
  + 'CUSTOMER\_DISCONNECT'
  + 'AGENT\_DISCONNECT'
  + 'BARGED'
  + 'CONTACT\_FLOW\_DISCONNECT'
  + 'OTHER'
  + 'OUTBOUND\_DESTINATION\_ENDPOINT\_ERROR'
  + 'OUTBOUND\_RESOURCE\_ERROR'
  + 'OUTBOUND\_ATTEMPT\_FAILED'
  + 'EXPIRED'
  + 'AGENT\_NETWORK\_DISCONNECT'
  + 'CUSTOMER\_CONNECTION\_NOT\_ESTABLISHED'
  + 'API'
  + 'IDLE\_DISCONNECT'
  + 'SYSTEM\_ERROR'
  + 'AGENT\_COMPLETED'
  + 'TRANSFERRED'
  + 'DISCARDED'
+ ComparisonValue - "$.ContactLens.PostChat.DisconnectReason"
+ Negate - false

## After Contact Work Duration
<a name="after-contact-work-duration-chat"></a>

**Parameters**
+ Operator - "NumberGreaterOrEqualTo" \| "NumberLessOrEqualTo"
+ Operands - A positive integer or zero.
+ ComparisonValue - "$.ContactLens.PostChat.Agent.AfterContactWorkDurationSecs"
+ Negate - false

## Routing Profile
<a name="routing-profile-chat"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - Routing profile ARNs.
+ ComparisonValue - "$.ContactLens.PostChat.Agent.RoutingProfile"
+ Negate - false

## PotentialDisconnectIssue
<a name="potential-disconnect-issue-chat"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY" where it is matched by a possible operand or "EQUALS" where the operand has to have no value.
+ Operands - A validated enum of possible values or no value.
+ ComparisonValue - "$.ContactLens.PostChat.PotentialDisconnectIssue"
+ Negate - false

## Custom User-Defined Segment Attribute
<a name="custom-user-defined-segment-attribute-chat"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - A list of segment attribute values. The values must be a value in the pre-defined attribute resource.
+ ComparisonValue - "$.ContactLens.PostChat.SegmentAttributes.UserDefined.[KEY]"

  The KEY must be an instance pre-defined attribute resource.
+ Negate - false

## Connect AI Agent
<a name="connect-ai-agent-chat"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - A list of strings. Strings are either a list of different UUIDs by themselves or a list of strings prefixed with the same UUID, with different possible version numbers uuid:2 and uuid:3. For example:
  + Different UUIDs by themselves: ['30682191-2312-4c27-9fc1-752e7a399d52', '2b81c7d5-85bc-459f-b605-0f5280a4301e']
  + Prefixed with the same UUID with different possible version numbers: ['30682191-2312-4c27-9fc1-752e7a399d52:1', '30682191-2312-4c27-9fc1-752e7a399d52:2']
+ ComparisonValue - "$.ContactLens.PostChat.AiAgent.IdWithVersion"
+ FilterClause - 

  ```
  {
          LogicOperator: 'AND', // has to be 'AND'
          Filters: [
            { // REQUIRED filter 
              Type: 'AiAgentUseCase',
              Data: {
                Value: 'SelfService', // or 'AgentAssistance'
              },
            },
            { // OPTIONAL filter
              Type: 'AiAgentEscalatedToHuman',
              Data: 'TRUE', // or 'FALSE'
            },
          ],
        },
  ```
+ Negate - false

## PostChat words or phrases - Exact match
<a name="postchat-exactmatch"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of strings
+ ComparisonValue – "$.ContactLens.PostChat.ExactMatch.Transcript"
+ FilterClause –

  ```
  {
      "LogicOperator": "AND", // Only "AND" is supported
      "Filters": [
          {
              "Type": "PostChatContactPeriodSeconds", // Optional filter type. If omitted, the rule applies to the full contact
              "Data": { // Either "First" or "Last" needs to be specified. 
                  "First": number
               }
          },
          {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER" | "AGENT" | "ANY"
          }
      ]
  }
  ```
+ Negate - true or false. If set to true, it means *If transcript does not contain any of the words mentioned in the Operands*.

## PostChat words or phrases - Semantic match
<a name="postchat-semanticmatch"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of strings
+ ComparisonValue – "$.ContactLens.PostChat.SemanticMatch.Transcript"
+ FilterClause –

  ```
  {
      "LogicOperator": "AND", // Only "AND" is supported
      "Filters": [
          {
              "Type": "PostChatContactPeriodSeconds", // Optional filter type. If omitted, the rule applies to the full contact
              "Data": { // Either "First" or "Last" needs to be specified. 
                  "First": number
               }
          },
          {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER" | "AGENT" | "ANY"
          }
      ]
  }
  ```
+ Negate - true or false. If set to true, it means *If transcript does not contain any of the words mentioned in the Operands*.

## PostChat natural language - Semantic match
<a name="postchat-semanticmatch-nl"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – A list with a single string
+ ComparisonValue – "$.ContactLens.PostChat.SemanticMatch.Phrase"
+ FilterClause –

  ```
  {
       Operator: "EQUALS",
       Operands: [
            "Customer called to change their address and agent proceeded with the address change during the call."
       ],
       ComparisonValue: "$.ContactLens.PostChat.SemanticMatch.Phrase",
       Negate: true or false
  },
  ```
+ Negate - true or false. If set to true, it means *If transcript does not contain any of the words mentioned in the Operands*.

## PostChat words or phrases - Pattern match
<a name="postchat-patternmatch"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of pattern match objects. See [PatternMatch Operands](https://docs.aws.amazon.com/connect/latest/adminguide/patternmatch-operands.html).
+ ComparisonValue – "$.ContactLens.PostChat.PatternMatch.Transcript"
+ FilterClause –

  ```
  {
      "LogicOperator": "AND", // Only "AND" is supported
      "Filters": [
          {
              "Type": "PostChatContactPeriodSeconds", // Optional filter type. If omitted, the rule applies to the full contact
              "Data": { // Either "First" or "Last" needs to be specified. 
                  "First": number
               }
          },
          {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER" | "AGENT" | "ANY"
          },
          {
              "Type": "PatternMatchLanguageFilter",
              "Data": "EN"|"ES"|"AR"|"DE"|"FR"|"HI"|"IT"|"PT"|"KO"|"JA"|"ZH"
          }
      ]
  }
  ```
+ Negate - true or false. If set to true, it means *If the transcript does not contain any of the words mentioned in the Operands*.

## PostChat agent condition
<a name="postchat-agentcondition"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of agent IDs 
+ ComparisonValue – "$.ContactLens.PostChat.Agent.AgentId"
+ Negate - false

## PostChat queue condition
<a name="postchat-queuecondition"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of queue IDs.
+ ComparisonValue – "$.ContactLens.PostChat.Queue.QueueId"
+ Negate - false

## PostChat no queue condition
<a name="postchat-noqueuecondition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – No value.
+ ComparisonValue – "$.ContactLens.PostChat.Queue.QueueId"
+ Negate - false

## PostChat contact attributes condition
<a name="postchat-attributescondition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is the contact attribute value. 
+ ComparisonValue – "$.ContactLens.PostChat.ContactAttribute.{{YOUR\_ATTRIBUTE\_KEY}}"
+ Negate - true/false. If set to true, it means *{{YOUR\_ATTRIBUTE\_KEY}} does not equal to the attribute value specified in the Operands *.

## PostChat sentiment state condition
<a name="postchat-sentimentstatecondition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is one of "POSITIVE", "NEGATIVE", "NEUTRAL". 
+ ComparisonValue – "$.ContactLens.PostChat.Sentiment.State"
+ FilterClause – 

  ```
  {
      "LogicOperator": "AND", // Only "AND" is supported
      "Filters": [
          {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER" | "AGENT" | "ANY"
          },
      ]
  }
  ```
+ Negate - false

## PostChat sentiment overall score condition
<a name="postchat-sentimentoverallscorecondition"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer between -5 and 5, inclusive. 
+ ComparisonValue – "$.ContactLens.PostChat.Sentiment.OverallScore"
+ FilterClause – 

  ```
  {
      "LogicOperator": "AND", // Only "AND" is supported
      "Filters": [
          {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER" | "AGENT" | "ANY"
          },
      ]
  }
  ```
+ Negate - false

## Postchat sentiment score shift condition
<a name="postchat-sentimentscoreshiftcondition"></a>

PostChat sentiment score shift condition has a compound condition format where Operator is an AND condition and its operands consist of two conditions that represent beginning and end score respectively. 

**Parameters that represent the beginning score**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer between -5 and 5, inclusive. 
+ ComparisonValue – "$.ContactLens.PostChat.Sentiment.Score.Beginning"
+ FilterClause – 

  ```
  {
      "LogicOperator": "AND", // Only "AND" is supported
      "Filters": [
          {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER" | "AGENT" | "ANY"
          },
      ]
  }
  ```
+ Negate - false

**Parameters that represent the end score**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer between -5 and 5, inclusive. 
+ ComparisonValue – "$.ContactLens.PostChat.Sentiment.Score.End"
+ FilterClause – 

  ```
  {
      "LogicOperator": "AND", // Only "AND" is supported
      "Filters": [
          {
              "Type": "ParticipantRole",
              "Data": "CUSTOMER" | "AGENT" | "ANY"
          },
      ]
  }
  ```
+ Negate - false

Following is an example:

```
{
        "Operator": "AND",
        "Operands": [
          {
            "Operator": "NumberGreaterOrEqualTo",
            "Operands": [
              2
            ],
            "ComparisonValue": "$.ContactLens.PostChat.Sentiment.Score.Beginning",
            "FilterClause": {
              "LogicOperator": "AND",
              "Filters": [
                {
                  "Type": "ParticipantRole",
                  "Data": "AGENT"
                }
              ]
            },
            "Negate": false
          },
          {
            "Operator": "NumberGreaterOrEqualTo",
            "Operands": [
              3
            ],
            "ComparisonValue": "$.ContactLens.PostChat.Sentiment.Score.End",
            "FilterClause": {
              "LogicOperator": "AND",
              "Filters": [
                {
                  "Type": "ParticipantRole",
                  "Data": "AGENT"
                }
              ]
            },
            "Negate": false
          }
        ]
      }
```

## PostChat agent first response time condition
<a name="postchat-firstresponsecondition"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer with minimum value 1. 
+ ComparisonValue – "$.ContactLens.PostChat.ResponseTime.Agent.FirstResponseTimeSecs"
+ Negate - false

## PostChat agent average response time condition
<a name="postchat-agentavgresponsecondition"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer with minimum value 1. 
+ ComparisonValue – "$.ContactLens.PostChat.ResponseTime.Agent.AverageTimeSecs"
+ Negate - false

## PostChat agent longest response time condition
<a name="postchat-agentlongestresponsecondition"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer with minimum value 1. 
+ ComparisonValue – "$.ContactLens.PostChat.ResponseTime.Agent.LongestTimeSecs"
+ Negate - false

## PostChat agent interaction duration condition
<a name="postchat-agentinteractiondurationcondition"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer with minimum value 1. 
+ ComparisonValue – "$.ContactLens.PostChat.Agent.AgentInteractionDurationSecs"
+ Negate - false

<!-- END AWS SOURCE PAGE 0114 -->

<!-- BEGIN AWS SOURCE PAGE 0115 -->
<!-- Navigation title: OnEmailAnalysisAvailable -->
<!-- Navigation path: 5.3.6 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/OnEmailAnalysisAvailable.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/OnEmailAnalysisAvailable.md -->
<!-- Raw bytes: 3419 -->
<!-- Raw SHA-256: da80f63ac6590ba9ee6b852348d0ad2bea6bd3bc563c823cdc04d461529f0a91 -->



# OnEmailAnalysisAvailable
<a name="OnEmailAnalysisAvailable"></a>

## Agent Hierarchy
<a name="agent-hierarchy-email"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - Agent hierarchy ARNs.
+ ComparisonValue - "$.ContactLens.Email.Agent.HierarchyGroup.ARN"
+ Negate - false

## Initiation Method
<a name="initiation-method-email"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - A validated enum set of possible values. Possible values are as follows:
  + 'INBOUND'
  + 'OUTBOUND'
  + 'AGENT\_REPLY'
  + 'FLOW'
+ ComparisonValue - "$.ContactLens.Email.InitiationMethod"
+ Negate - false

## DisconnectReason
<a name="disconnect-reason-email"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - A validated enum set of possible values. Possible values are as follows:
  + 'AGENT\_DISCONNECT'
  + 'CONTACT\_FLOW\_DISCONNECT'
  + 'EXPIRED'
  + 'DISCARDED'
  + 'OTHER'
  + 'API'
  + 'TRANSFERRED'
+ ComparisonValue - "$.ContactLens.Email.DisconnectReason"
+ Negate - false

## After Contact Work Duration
<a name="after-contact-work-duration-email"></a>

**Parameters**
+ Operator - "NumberGreaterOrEqualTo" \| "NumberLessOrEqualTo"
+ Operands - A positive integer or zero.
+ ComparisonValue - "$.ContactLens.Email.Agent.AfterContactWorkDurationSecs"
+ Negate - false

## Routing Profile
<a name="routing-profile-email"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - Routing profile ARNs.
+ ComparisonValue - "$.ContactLens.Email.Agent.RoutingProfile"
+ Negate - false

## Custom User-Defined Segment Attribute
<a name="custom-user-defined-segment-attribute-email"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands - A list of segment attribute values. The values must be a value in the pre-defined attribute resource.
+ ComparisonValue - "$.ContactLens.Email.SegmentAttributes.UserDefined.[KEY]"

  The KEY must be an instance pre-defined attribute resource.
+ Negate - false or true

## Email agent condition
<a name="email-agentcondition"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of agent IDs 
+ ComparisonValue – "$.ContactLens.Email.Agent.AgentId"
+ Negate - false

## Email queue condition
<a name="email-queuecondition"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of queue IDs.
+ ComparisonValue – "$.ContactLens.Email.Queue.QueueId"
+ Negate - false

## Email no queue condition
<a name="email-noqueuecondition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – No value.
+ ComparisonValue – "$.ContactLens.Email.Queue.QueueId"
+ Negate - false

## Email contact attributes condition
<a name="email-attributescondition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is the contact attribute value. 
+ ComparisonValue – "$.ContactLens.Email.ContactAttribute.{{YOUR\_ATTRIBUTE\_KEY}}"
+ Negate - true/false. If set to true, it means *{{YOUR\_ATTRIBUTE\_KEY}} does not equal to the attribute value specified in the Operands *.

## Email agent interaction duration condition
<a name="email-agentinteractiondurationcondition"></a>

**Parameters**
+ Operator - "NumberLessOrEqualTo" \| "NumberGreaterOrEqualTo"
+ Operands – An array of number, array length can only be 1. Value is an integer with minimum value 1. 
+ ComparisonValue – "$.ContactLens.Email.Agent.AgentInteractionDurationSecs"
+ Negate - false

<!-- END AWS SOURCE PAGE 0115 -->

<!-- BEGIN AWS SOURCE PAGE 0116 -->
<!-- Navigation title: OnZendeskTicketCreate -->
<!-- Navigation path: 5.3.7 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/OnZendeskTicketCreate.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/OnZendeskTicketCreate.md -->
<!-- Raw bytes: 4703 -->
<!-- Raw SHA-256: ed80e060055337d6750cfd61e5038366f4892f466ca910404bac959368a9f1ed -->



# OnZendeskTicketCreate
<a name="OnZendeskTicketCreate"></a>

## Type condition
<a name="type-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is one of "question", "incident", "problem", "task"
+ ComparisonValue – "$.ThirdParty.Zendesk.TicketCreate.Type"
+ Negate - true or false. If set to true, it means *If ticket type does not equal to the type specified in the Operands*.

## Priority condition
<a name="priority-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is one of "low", "normal", "high", "urgent"
+ ComparisonValue – "$.ThirdParty.Zendesk.TicketCreate.Priority"
+ Negate - true or false. If set to true, it means *If ticket priority does not equal to the priority specified in the Operands*.

## Status condition
<a name="status-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is one of "open", "pending", "solved", "close", "hold"
+ ComparisonValue – "$.ThirdParty.Zendesk.TicketCreate.Status"
+ Negate - true or false. If set to true, it means *If ticket status does not equal to the status specified in the Operands.*.

## RequesterId condition
<a name="requesterid-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is a requester id.
+ ComparisonValue – "$.ThirdParty.Zendesk.TicketCreate.RequesterId"
+ Negate - true or false. If set to true, it means *If requester id does not equal to the requester id specified in the Operands.*.

## SubmitterId condition
<a name="submitterid-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is a submitter id.
+ ComparisonValue – "$.ThirdParty.Zendesk.TicketCreate.SubmitterId"
+ Negate - true or false. If set to true, it means *If submitter id does not equal to the submitter id specified in the Operands.*.

## AssigneeId condition
<a name="assigneeid-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is an assignee id.
+ ComparisonValue – "$.ThirdParty.Zendesk.TicketCreate.AssigneeId"
+ Negate - true or false. If set to true, it means *If assignee id does not equal to the assignee id specified in the Operands.*.

## OrganizationId condition
<a name="organizationid-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is an organization id.
+ ComparisonValue – "$.ThirdParty.Zendesk.TicketCreate.OrganizationId"
+ Negate - true or false. If set to true, it means *If organization id does not equal to the organization id specified in the Operands.*.

## BrandId condition
<a name="brandid-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is a brand id.
+ ComparisonValue – "$.ThirdParty.Zendesk.TicketCreate.BrandId"
+ Negate - true or false. If set to true, it means *If brand id does not equal to the brand id specified in the Operands*.

## FormId condition
<a name="formid-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is a form id.
+ ComparisonValue – "$.ThirdParty.Zendesk.TicketCreate.FormId"
+ Negate - true or false. If set to true, it means *If form id does not equal to the form id specified in the Operands*.

## ExternalId condition
<a name="externalid-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is an external id.
+ ComparisonValue – "$.ThirdParty.Zendesk.TicketCreate.ExternalId"
+ Negate - true or false. If set to true, it means *If external id does not equal to the external id specified in the Operands*.

## Channel condition
<a name="channel-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is a channel string.
+ ComparisonValue – "$.ThirdParty.Zendesk.TicketCreate.Channel"
+ Negate - true or false. If set to true, it means *If channel value does not equal to the channel string specified in the Operands*.

## Tags condition
<a name="tags-condition"></a>

**Parameters**
+ Operator - "CONTAINS"
+ Operands – An array of string, array length can only be 1. Value is a tag string.
+ ComparisonValue – "$.ThirdParty.Zendesk.TicketCreate.Tags"
+ Negate - true or false. If set to true, it means *If tag value does not equal to the tag string specified in the Operands*.

<!-- END AWS SOURCE PAGE 0116 -->

<!-- BEGIN AWS SOURCE PAGE 0117 -->
<!-- Navigation title: OnZendeskTicketStatusUpdate -->
<!-- Navigation path: 5.3.8 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/OnZendeskTicketStatusUpdate.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/OnZendeskTicketStatusUpdate.md -->
<!-- Raw bytes: 4727 -->
<!-- Raw SHA-256: dd7645c4a67d128608ef9de6c6b62aa46f278e9d17c17d4fb00e2e2803cba48a -->



# OnZendeskTicketStatusUpdate
<a name="OnZendeskTicketStatusUpdate"></a>

## Type condition
<a name="typeu-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is one of "question", "incident", "problem", "task"
+ ComparisonValue – "$.ThirdParty.Zendesk.StatusUpdate.Type"
+ Negate - true or false. If set to true, it means *If ticket type does not equal to the type specified in the Operands*.

## Priority condition
<a name="priorityu-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is one of "low", "normal", "high", "urgent"
+ ComparisonValue – "$.ThirdParty.Zendesk.StatusUpdate.Priority"
+ Negate - true or false. If set to true, it means *If ticket priority does not equal to the priority specified in the Operands*.

## Status condition
<a name="statusu-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is one of "open", "pending", "solved", "close", "hold"
+ ComparisonValue – "$.ThirdParty.Zendesk.StatusUpdate.Status"
+ Negate - true or false. If set to true, it means *If ticket status does not equal to the status specified in the Operands.*.

## RequesterId condition
<a name="requesteridu-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is a requester id.
+ ComparisonValue – "$.ThirdParty.Zendesk.StatusUpdate.RequesterId"
+ Negate - true or false. If set to true, it means *If requester id does not equal to the requester id specified in the Operands.*.

## SubmitterId condition
<a name="submitteridu-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is a submitter id.
+ ComparisonValue – "$.ThirdParty.Zendesk.StatusUpdate.SubmitterId"
+ Negate - true or false. If set to true, it means *If submitter id does not equal to the submitter id specified in the Operands.*.

## AssigneeId condition
<a name="assigneeidu-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is an assignee id.
+ ComparisonValue – "$.ThirdParty.Zendesk.StatusUpdate.AssigneeId"
+ Negate - true or false. If set to true, it means *If assignee id does not equal to the assignee id specified in the Operands.*.

## OrganizationId condition
<a name="organizationidu-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is an organization id.
+ ComparisonValue – "$.ThirdParty.Zendesk.StatusUpdate.OrganizationId"
+ Negate - true or false. If set to true, it means *If organization id does not equal to the organization id specified in the Operands.*.

## BrandId condition
<a name="brandidu-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is a brand id.
+ ComparisonValue – "$.ThirdParty.Zendesk.StatusUpdate.BrandId"
+ Negate - true or false. If set to true, it means *If brand id does not equal to the brand id specified in the Operands*.

## FormId condition
<a name="formidu-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is a form id.
+ ComparisonValue – "$.ThirdParty.Zendesk.StatusUpdate.FormId"
+ Negate - true or false. If set to true, it means *If form id does not equal to the form id specified in the Operands*.

## ExternalId condition
<a name="externalidu-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is an external id.
+ ComparisonValue – "$.ThirdParty.Zendesk.StatusUpdate.ExternalId"
+ Negate - true or false. If set to true, it means *If external id does not equal to the external id specified in the Operands*.

## Channel condition
<a name="channelu-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is a channel string.
+ ComparisonValue – "$.ThirdParty.Zendesk.StatusUpdate.Channel"
+ Negate - true or false. If set to true, it means *If channel value does not equal to the channel string specified in the Operands*.

## Tags condition
<a name="tagsu-condition"></a>

**Parameters**
+ Operator - "CONTAINS"
+ Operands – An array of string, array length can only be 1. Value is a tag string.
+ ComparisonValue – "$.ThirdParty.Zendesk.StatusUpdate.Tags"
+ Negate - true or false. If set to true, it means *If tag value does not equal to the tag string specified in the Operands*.

<!-- END AWS SOURCE PAGE 0117 -->

<!-- BEGIN AWS SOURCE PAGE 0118 -->
<!-- Navigation title: OnSalesforceCaseCreate -->
<!-- Navigation path: 5.3.9 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/OnSalesforceCaseCreate.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/OnSalesforceCaseCreate.md -->
<!-- Raw bytes: 4798 -->
<!-- Raw SHA-256: 033b8f52b05e18ccda55cf38ab763d0966fc84a8e82ed80ba1945bbf33536e4d -->



# OnSalesforceCaseCreate
<a name="OnSalesforceCaseCreate"></a>

## AccountId condition
<a name="AccountId-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is an account Id string. 
+ ComparisonValue – "$.ThirdParty.Salesforce.CaseCreate.AccountId"
+ Negate - true or false. If set to true, it means *If account id does not equal to the account id specified in the Operands*.

## Name condition
<a name="name-condition"></a>

**Parameters**
+ Operator - "EQUALS" or "CONTAINS"
+ Operands – An array of string, array length can only be 1. Value is an account Id string. 
+ ComparisonValue – "$.ThirdParty.Salesforce.CaseCreate.Name"
+ Negate - true or false. If set to true, it means *If name does not equal to or does not contain the priority specified in the Operands*.

## Email condition
<a name="email-condition"></a>

**Parameters**
+ Operator - "EQUALS" or "CONTAINS"
+ Operands – An array of string, array length can only be 1. Value is an email string. 
+ ComparisonValue – "$.ThirdParty.Salesforce.CaseCreate.Email"
+ Negate - true or false. If set to true, it means *If email does not equal to or does not contain the email specified in the Operands*.

## Phone condition
<a name="phone-condition"></a>

**Parameters**
+ Operator - "EQUALS" or "CONTAINS"
+ Operands – An array of string, array length can only be 1. Value is a phone string. 
+ ComparisonValue – "$.ThirdParty.Salesforce.CaseCreate.Phone"
+ Negate - true or false. If set to true, it means *If phone does not equal to or does not contain the phone specified in the Operands*.

## Company condition
<a name="company-condition"></a>

**Parameters**
+ Operator - "EQUALS" or "CONTAINS"
+ Operands – An array of string, array length can only be 1. Value is a company string. 
+ ComparisonValue – "$.ThirdParty.Salesforce.CaseCreate.Company"
+ Negate - true or false. If set to true, it means *If company does not equal to or does not contain the company specified in the Operands*.

## Type condition
<a name="stype-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is a type string. 
+ ComparisonValue – "$.ThirdParty.Salesforce.CaseCreate.Type"
+ Negate - true or false. If set to true, it means *If type does not equal to the type specified in the Operands*.

## Reason condition
<a name="reason-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is a reason string. 
+ ComparisonValue – "$.ThirdParty.Salesforce.CaseCreate.Reason"
+ Negate - true or false. If set to true, it means *If reason does not equal to the reason specified in the Operands*.

## Origin condition
<a name="origin-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is an origin string. 
+ ComparisonValue – "$.ThirdParty.Salesforce.CaseCreate.Origin"
+ Negate - true or false. If set to true, it means *If origin does not equal to the origin specified in the Operands*.

## Subject condition
<a name="subject-condition"></a>

**Parameters**
+ Operator - "EQUALS" or "CONTAINS"
+ Operands – An array of string, array length can only be 1. Value is a subject string. 
+ ComparisonValue – "$.ThirdParty.Salesforce.CaseCreate.Subject"
+ Negate - true or false. If set to true, it means *If subject does not equal to or does not contain the subject specified in the Operands*.

## Priority condition
<a name="spriority-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is a priority string. 
+ ComparisonValue – "$.ThirdParty.Salesforce.CaseCreate.Priority"
+ Negate - true or false. If set to true, it means *If priority does not equal to the priority specified in the Operands*.

## Description condition
<a name="description-condition"></a>

**Parameters**
+ Operator - "EQUALS" or "CONTAINS"
+ Operands – An array of string, array length can only be 1. Value is a description string. 
+ ComparisonValue – "$.ThirdParty.Salesforce.CaseCreate.Description"
+ Negate - true or false. If set to true, it means *If description does not equal to or does not contain the description specified in the Operands*.

## CustomAttribute condition
<a name="customattribute-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of string, array length can only be 1. Value is the custom attribute value. 
+ ComparisonValue – "$.ThirdParty.Salesforce.CaseCreate.CustomAttribute.{{YOUR\_ATTRIBUTE\_KEY}}"
+ Negate - true or false. If set to true, it means *If custom attribute does not equal to the custom attribute specified in the Operands*.

<!-- END AWS SOURCE PAGE 0118 -->

<!-- BEGIN AWS SOURCE PAGE 0119 -->
<!-- Navigation title: OnCaseCreate -->
<!-- Navigation path: 5.3.10 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/OnCaseCreate.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/OnCaseCreate.md -->
<!-- Raw bytes: 4966 -->
<!-- Raw SHA-256: f09f7c7a9808e9cea6210fb2b8af1d193869b6c442dc023a3e6090a39541da49 -->



# OnCaseCreate
<a name="OnCaseCreate"></a>

## Assigned queue condition
<a name="OnCaseCreate-aq-condition"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of queue ids
+ ComparisonValue – "$.Case.Fields.assigned\_queue"
+ Negate - false

```
{
    "Operator": "CONTAINS_ANY",
    "Operands": ["queueId"], 
    "ComparisonValue": "$.Case.Fields.assigned_queue",
    "Negate": false
}
```

## Assigned user condition
<a name="OnCaseCreate-au-condition"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of queue ids
+ ComparisonValue – "$.Case.Fields.assigned\_user"
+ Negate - false

```
{
    "Operator": "CONTAINS_ANY",
    "Operands": ["userId1, userId2"], 
    "ComparisonValue": "$.Case.Fields.assigned_user",
    "Negate": false
}
```

## Case reason condition
<a name="OnCaseCreate-cr-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of strings in which the array length can only be 1. The value is a case reason.
+ ComparisonValue – "$.Case.Fields.case\_reason"
+ Negate - true/false

```
{
    "Operator": "EQUALS",
    "Operands": ["Refund"], 
    "ComparisonValue": "$.Case.Fields.case_reason",
    "Negate": false
}
```

## Case status condition
<a name="OnCaseCreate-cs-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of strings in which the array length can only be 1. The value is a case status.
+ ComparisonValue – "$.Case.Fields.status"
+ Negate - false

```
{
    "Operator": "EQUALS",
    "Operands": ["open"], 
    "ComparisonValue": "$.Case.Fields.status",
    "Negate": false
}
```

## Case summary condition
<a name="OnCaseCreate-csu-condition"></a>

**Parameters**
+ Operator - “CONTAINS” \| “EQUALS”
+ Operands – An array of strings in which the array length can only be 1. The value is a case summary.
+ ComparisonValue – "$.Case.Fields.summary"
+ Negate - false

```
{
    "Operator": "EQUALS",
    "Operands": ["open"], 
    "ComparisonValue": "$.Case.Fields.summary",
    "Negate": false
}
```

## Case date/time last closed condition
<a name="OnCaseCreate-cdtlc-condition"></a>

**Parameters**
+ Operator - “NumberLessOrEqualTo” \| “NumberGreaterOrEqualTo”
+ Operands – An array of strings in which the array length can only be 1. The value is interpreted as a numeric value.
+ ComparisonValue – "$.Case.Fields.last\_closed\_datetime"
+ Negate - false

```
{
    "Operator": "NumberLessOrEqualTo",
    "Operands": ["2023-11-11T11:11:11.111111Z"], 
    "ComparisonValue": "$.Case.Fields.last_closed_datetime",
    "Negate": false
}
```

## Case date/time updated condition
<a name="OnCaseCreate-cdtu-condition"></a>

**Parameters**
+ Operator - “NumberLessOrEqualTo” \| “NumberGreaterOrEqualTo”
+ Operands – An array of strings in which the array length can only be 1. The value is interpreted as a numeric value.
+ ComparisonValue – "$.Case.Fields.last\_updated\_datetime"
+ Negate - false

```
{
    "Operator": "NumberLessOrEqualTo",
    "Operands": ["2023-11-11T11:11:11.111111Z"], 
    "ComparisonValue": "$.Case.Fields.last_updated_datetime",
    "Negate": false
}
```

## Case date/time opened condition
<a name="OnCaseCreate-cdto-condition"></a>

**Parameters**
+ Operator - “NumberLessOrEqualTo” \| “NumberGreaterOrEqualTo”
+ Operands – An array of strings in which the array length can only be 1. The value is interpreted as a numeric value.
+ ComparisonValue – "$.Case.Fields.created\_datetime"
+ Negate - true/false

```
{
    "Operator": "NumberLessOrEqualTo",
    "Operands": ["2023-11-11T11:11:11.111111Z"], 
    "ComparisonValue": "$.Case.Fields.created_datetime",
    "Negate": false
}
```

## Case reference number condition
<a name="OnCaseCreate-rn-condition"></a>

**Parameters**
+ Operator - “CONTAINS” \| “EQUALS”
+ Operands – An array of strings in which the array length can only be 1. The value is interpreted as a numeric value.
+ ComparisonValue – "$.Case.Fields.reference\_number"
+ Negate - true

```
{
    "Operator": "CONTAINS",
    "Operands": ["11111111"], 
    "ComparisonValue": "$.Case.Fields.reference_number",
    "Negate": false
}
```

## Case customer fields condition
<a name="OnCaseCreate-cf-condition"></a>

**Parameters**
+ Operator - “CONTAINS” \| “EQUALS”
+ Operands – An array of strings in which the array length can only be 1.
+ ComparisonValue – "$.Case.Fields.custom\_case\_field\_id"
+ Negate - true/false

```
{
    "Operator": "EQUALS",
    "Operands": ["vip"], 
    "ComparisonValue": "$.Case.Fields.custom_case_field_id",
    "Negate": false
}
```

## Case template condition
<a name="OnCaseCreate-ctc-condition"></a>

**Parameters**
+ Operator - “CONTAINS\_ANY”
+ Operands – A list of template ids.
+ ComparisonValue – "$.Case.TemplateId"
+ Negate - true/false

```
{
"Operator": "CONTAINS_ANY",
"Operands": ["templateId"],
"ComparisonValue": "$.Case.TemplateId",
"Negate": false
}
```

<!-- END AWS SOURCE PAGE 0119 -->

<!-- BEGIN AWS SOURCE PAGE 0120 -->
<!-- Navigation title: OnCaseUpdate -->
<!-- Navigation path: 5.3.11 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/OnCaseUpdate.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/OnCaseUpdate.md -->
<!-- Raw bytes: 4967 -->
<!-- Raw SHA-256: a009556c0e90f78580e072c64001d5c91c0bcc10eef870c0ada740d57cab4729 -->



# OnCaseUpdate
<a name="OnCaseUpdate"></a>

## Assigned queue condition
<a name="OnCaseUpdate-aq-condition"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of queue ids
+ ComparisonValue – "$.Case.Fields.assigned\_queue"
+ Negate - false

```
{
    "Operator": "CONTAINS_ANY",
    "Operands": ["queueId"], 
    "ComparisonValue": "$.Case.Fields.assigned_queue",
    "Negate": false
}
```

## Assigned user condition
<a name="OnCaseUpdate-au-condition"></a>

**Parameters**
+ Operator - "CONTAINS\_ANY"
+ Operands – A list of queue ids
+ ComparisonValue – "$.Case.Fields.assigned\_user"
+ Negate - false

```
{
    "Operator": "CONTAINS_ANY",
    "Operands": ["userId1, userId2"], 
    "ComparisonValue": "$.Case.Fields.assigned_user",
    "Negate": false
}
```

## Case reason condition
<a name="OnCaseUpdate-cr-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of strings in which the array length can only be 1. The value is a case reason.
+ ComparisonValue – "$.Case.Fields.case\_reason"
+ Negate - true/false

```
{
    "Operator": "EQUALS",
    "Operands": ["Refund"], 
    "ComparisonValue": "$.Case.Fields.case_reason",
    "Negate": false
}
```

## Case status condition
<a name="OnCaseUpdate-cs-condition"></a>

**Parameters**
+ Operator - "EQUALS"
+ Operands – An array of strings in which the array length can only be 1. The value is a case status.
+ ComparisonValue – "$.Case.Fields.status"
+ Negate - false

```
{
    "Operator": "EQUALS",
    "Operands": ["open"], 
    "ComparisonValue": "$.Case.Fields.status",
    "Negate": false
}
```

## Case summary condition
<a name="OnCaseUpdate-csu-condition"></a>

**Parameters**
+ Operator - “CONTAINS” \| “EQUALS”
+ Operands – An array of strings in which the array length can only be 1. The value is a case summary.
+ ComparisonValue – "$.Case.Fields.summary"
+ Negate - false

```
{
    "Operator": "EQUALS",
    "Operands": ["open"], 
    "ComparisonValue": "$.Case.Fields.summary",
    "Negate": false
}
```

## Case date/time last closed condition
<a name="OnCaseUpdate-cdtlc-condition"></a>

**Parameters**
+ Operator - “NumberLessOrEqualTo” \| “NumberGreaterOrEqualTo”
+ Operands – An array of strings in which the array length can only be 1. The value is interpreted as a numeric value.
+ ComparisonValue – "$.Case.Fields.last\_closed\_datetime"
+ Negate - false

```
{
    "Operator": "NumberLessOrEqualTo",
    "Operands": ["2023-11-11T11:11:11.111111Z"], 
    "ComparisonValue": "$.Case.Fields.last_closed_datetime",
    "Negate": false
}
```

## Case date/time updated condition
<a name="OnCaseUpdate-cdtu-condition"></a>

**Parameters**
+ Operator - “NumberLessOrEqualTo” \| “NumberGreaterOrEqualTo”
+ Operands – An array of strings in which the array length can only be 1. The value is interpreted as a numeric value.
+ ComparisonValue – "$.Case.Fields.last\_updated\_datetime"
+ Negate - false

```
{
    "Operator": "NumberLessOrEqualTo",
    "Operands": ["2023-11-11T11:11:11.111111Z"], 
    "ComparisonValue": "$.Case.Fields.last_updated_datetime",
    "Negate": false
}
```

## Case date/time opened condition
<a name="OnCaseUpdate-cdto-condition"></a>

**Parameters**
+ Operator - “NumberLessOrEqualTo” \| “NumberGreaterOrEqualTo”
+ Operands – An array of strings in which the array length can only be 1. The value is interpreted as a numeric value.
+ ComparisonValue – "$.Case.Fields.created\_datetime"
+ Negate - true/false

```
{
    "Operator": "NumberLessOrEqualTo",
    "Operands": ["2023-11-11T11:11:11.111111Z"], 
    "ComparisonValue": "$.Case.Fields.created_datetime",
    "Negate": false
}
```

## Case reference number condition
<a name="OnCaseUpdate-rn-condition"></a>

**Parameters**
+ Operator - “CONTAINS” \| “EQUALS”
+ Operands – An array of strings in which the array length can only be 1. The value is interpreted as a numeric value.
+ ComparisonValue – "$.Case.Fields.reference\_number"
+ Negate - true

```
{
    "Operator": "CONTAINS",
    "Operands": ["11111111"], 
    "ComparisonValue": "$.Case.Fields.reference_number",
    "Negate": false
}
```

## Case customer fields condition
<a name="OnCaseUpdate-cf-condition"></a>

**Parameters**
+ Operator - “CONTAINS” \| “EQUALS”
+ Operands – An array of strings in which the array length can only be 1.
+ ComparisonValue – "$.Case.Fields.custom\_case\_field\_id"
+ Negate - true/false

```
{
    "Operator": "EQUALS",
    "Operands": ["vip"], 
    "ComparisonValue": "$.Case.Fields.custom_case_field_id",
    "Negate": false
}
```

## Case template condition
<a name="OnCaseCreate-ctcu-condition"></a>

**Parameters**
+ Operator - “CONTAINS\_ANY”
+ Operands – A list of template ids.
+ ComparisonValue – "$.Case.TemplateId"
+ Negate - true/false

```
{
"Operator": "CONTAINS_ANY",
"Operands": ["templateId"],
"ComparisonValue": "$.Case.TemplateId",
"Negate": false
}
```

<!-- END AWS SOURCE PAGE 0120 -->

<!-- BEGIN AWS SOURCE PAGE 0121 -->
<!-- Navigation title: OnSlaBreach -->
<!-- Navigation path: 5.3.12 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/OnSlaBreach.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/OnSlaBreach.md -->
<!-- Raw bytes: 423 -->
<!-- Raw SHA-256: 86e9e688d1815e8437c918068c65428d450c5192c3f653018aa7028fcc671ab2 -->



# OnSlaBreach
<a name="OnSlaBreach"></a>

## Cases SLA name condition
<a name="OnSlaBreach-csnc-condition"></a>

**Parameters**
+ Operator - “CONTAINS\_ANY”
+ Operands – A list of SLA names.
+ ComparisonValue – "$.RelatedItem.SlaConfiguration.Name"
+ Negate - false

```
{
"Operator": "CONTAINS_ANY",
"Operands": ["highPrioritySla"],
"ComparisonValue": "$.RelatedItem.SlaConfiguration.Name",
"Negate": false
}
```

<!-- END AWS SOURCE PAGE 0121 -->

<!-- BEGIN AWS SOURCE PAGE 0122 -->
<!-- Navigation title: PatternMatch Operands -->
<!-- Navigation path: 5.3.13 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/patternmatch-operands.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/patternmatch-operands.md -->
<!-- Raw bytes: 773 -->
<!-- Raw SHA-256: 8c94d1a60011e175285e7905d7b750c3f494d0be8df250590422a1adcfc12908 -->



# PatternMatch Operands
<a name="patternmatch-operands"></a>

Each operand is an array of Pattern match objects.

## PatternMatch Object
<a name="patternmatch-object"></a>

**Type**
+ Description: The type of the pattern match object. 
+ Type: String
+ Valid values: `PLAIN` \| `LIST` \| `PROXIMITY` \| `NUMERICAL`
+ Required: Yes

**Value**
+ Description: Depending on the type, value type varies. 
  + If type is `PLAIN`, Value is a string. 
  + If type is `LIST`, Value is an array of `PLAIN` PatternMatch object. 
  + If type is `PROXIMITY`, Value is an object for format.

    ```
    {
      "Distance": number,
      "IsWithin": boolean
    }
    ```
  + If type is `NUMERICAL`, Value is an object for format. 

    ```
    {
      "Decimal": boolean
    }
    ```

<!-- END AWS SOURCE PAGE 0122 -->

<!-- BEGIN AWS SOURCE PAGE 0123 -->
<!-- Navigation title: Testing language -->
<!-- Navigation path: 6 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/testing-language.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/testing-language.md -->
<!-- Raw bytes: 396 -->
<!-- Raw SHA-256: 28b0144cadf62eeedfc66a565a8688131bdccbc62b5fc492a2aea52cbdcc2fc3 -->



# Connect Customer testing language
<a name="testing-language"></a>

This section describes the Connect Customer Testing language and how to use it. The Testing language is a JSON-based representation of testing observation, events and, actions.

Use the Testing language to do the following:
+ Create test cases for simulating your flows.
+ Write test cases instead of using the test designer.

<!-- END AWS SOURCE PAGE 0123 -->

<!-- BEGIN AWS SOURCE PAGE 0124 -->
<!-- Navigation title: Concepts -->
<!-- Navigation path: 6.1 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-concepts.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-concepts.md -->
<!-- Raw bytes: 1233 -->
<!-- Raw SHA-256: 5a6fc279f5c247adc57bc2ddb0006643115483d177e5ccfb6b4d962c3f1d2fa3 -->



# Connect Customer Testing language concepts
<a name="testing-language-concepts"></a>

The following terms are used in the Testing language.

## Observations
<a name="testing-language-concepts-observations"></a>

Observations represent each complete interaction that includes one observed event expected from the system and many actions to validate or simulate system behaviors.

## Events
<a name="testing-language-concepts-events"></a>

Events represent expected behaviors that would come from the system, such as a prompt, a bot message, or a Lambda call.

## Actions
<a name="testing-language-concepts-actions"></a>

Actions represent what the testing framework should do in response to an event, such as sending DTMF, responding with text, asserting attribute values, or ending the test.

## Actors
<a name="testing-language-concepts-actors"></a>

Actors represent roles to be played in the testing framework. When observing events, actors can be the system or agent, such as a play prompt coming from the system or an agent accepting the call. When simulating actions, actors can be the customer, system, or agent, such as simulating a customer input DTMF or utterance, or simulating a system response from a Lambda function.

<!-- END AWS SOURCE PAGE 0124 -->

<!-- BEGIN AWS SOURCE PAGE 0125 -->
<!-- Navigation title: Example test -->
<!-- Navigation path: 6.2 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-example.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-example.md -->
<!-- Raw bytes: 4853 -->
<!-- Raw SHA-256: de7e6ad88939ac225632fb505830e8ed850631547e7500c7a26393925905bc21 -->



# Example test
<a name="testing-language-example"></a>

The following example demonstrates a JSON string representing the content of a test case configuration. It illustrates a simple test case that mocks the hours of operation when the test is initiated and then validates that a welcome prompt is played. Additionally, it simulates a contact's DTMF input to be placed in a queue and connected to an agent. The test will then verify if the queue placement is correct before concluding the test case. Overall, this test case configuration consists of three interactions with three simulated actions. Following is an example of the JSON representation for this test case.

```
{
    "Version": "2019-10-30",
    "Metadata": {},
    "Observations": [
        {
            "Identifier": "TriggerHoursCheck",
            "Event": {
                "Identifier": "evt-hours",
                "Type": "TestInitiated",
                "Actor": "System",
                "Properties": {}
            },
            "Actions": [
                {
                    "Identifier": "ActionId",
                    "Type": "OverrideSystemBehavior",
                    "Parameters": {
                        "ActionType": "OverrideSystemBehavior",
                        "Behavior": {
                            "Type": "FlowAction",
                            "Properties": {
                                "ActionType": "CheckHoursOfOperation",
                                "ActionParameters": {
                                    "HoursOfOperationId": "arn:aws:connect:us-west-2:123456789012:instance/abc123/flow/BasicHours"
                                },
                                "Strategy": {
                                    "Type": "SubstituteResource",
                                    "SubstituteArn": "arn:aws:connect:us-west-2:123456789012:instance/abc123/flow/AlwaysOnHours"
                                }
                            }
                        }
                    },
                    "Transitions": {}
                }
            ],
            "Transitions": {
                "NextObservations": [
                    "Welcome Message"
                ]
            }
        },
        {
            "Identifier": "Welcome Message",
            "Event": {
                "Identifier": "evt-welcome",
                "Type": "MessageReceived",
                "Actor": "System",
                "Properties": {
                    "Text": "Press 1 to be connected to an agent",
                    "MatchingCriteria": { "Type": "Similarity" }
                }
            },
            "Actions": [
                {
                    "Identifier": "Send dtmf input",
                    "Type": "SendInstruction",
                    "Parameters": {
                        "ActionType": "SendInstruction",
                        "Actor": "Customer",
                        "Instruction": {
                            "Type": "DtmfInput",
                            "Properties": {
                                "Value": "1"
                            }
                        }
                    },
                    "Transitions": {}
                }
            ],
            "Transitions": {
                "NextObservations": [
                    "Trigger Queue Announcement"
                ]
            }
        },
        {
            "Identifier": "Trigger Queue Announcement",
            "Event": {
                "Identifier": "evt-queue",
                "Type": "MessageReceived",
                "Actor": "System",
                "Properties": {
                    "Text": "Thank you for calling. Your call is very important to us and will be answered in the order it was received.",
                    "MatchingCriteria": { "Type": "Similarity" }
                }
            },
            "Actions": [
                {
                    "Identifier": "assertqueue",
                    "Type": "Assert",
                    "Parameters": {
                        "Namespace": "$.Queue.Name",
                        "Operator": "Equals",
                        "Operand": "Basic Queue"
                    },
                    "Transitions": {
                        "NextAction": "endthetest"
                    }
                },
                {
                    "Identifier": "endthetest",
                    "Type": "TestControl",
                    "Parameters": {
                        "ActionType": "TestControl",
                        "Command": {
                            "Type": "EndTest"
                        }
                    },
                    "Transitions": {}
                }
            ],
            "Transitions": {
                "NextObservations": []
            }
        }
    ]
}
```

<!-- END AWS SOURCE PAGE 0125 -->

<!-- BEGIN AWS SOURCE PAGE 0126 -->
<!-- Navigation title: Observations -->
<!-- Navigation path: 6.3 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-observations.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-observations.md -->
<!-- Raw bytes: 2184 -->
<!-- Raw SHA-256: 24f81e0cc36b4d70168a3255cd643c8bb71537648c6c16b384f2c437e5506b68 -->



# Observations in the Connect Customer Testing language
<a name="testing-language-observations"></a>

Observations represent each complete interaction that includes one observed event expected from the system and many actions to validate or simulate system behaviors.

## Parameters
<a name="testing-language-observations-parameters"></a>
+ Version - The API version for the testing language, such as 2019-10-30.
+ Metadata - Optional object containing UI-specific or non-functional data
+ Observations - An array of observation objects that define the test flow

## Observation object
<a name="testing-language-observations-object"></a>

Each observation consists of an event to observe and actions to execute when that event occurs.
+ Identifier - Unique identifier for the observation
+ Event - Defines the expected event from the system to observe
+ Actions - Array of actions to execute when the event is observed
+ Usage - Defines how many times this observation should be matched
  + Type: Specifies how many times the observation must match. Valid values are `Exactly`, `AtLeast`, `AtMost`, or `Always` (case-sensitive).
  + Times: An integer value for the count. This field is required for all types except `Always`.
+ Transitions - Optional object defining flow control to next observations
  + NextObservations: Array of observation IDs to transition to

```
{
  "Version": "2019-10-30",
  "Metadata": { ... }, // Metadata to be used for data which is used for UI or any non-runtime impacting data as required.
  "Observations": [
    {
      "Identifier": "unique identifier",
      "Event": { ... },
      "Actions": [ 
            {
                "Identifier": "ActionId", 
                "Type": "ActionType", // Action type could be of any type mentioned in recap (ObserveEvent, SendInstruction, Assertion, OverrideSystemBehavior, EndTest)
                "Parameters": {...},
                "Transitions" : {...}
            },
            ...
        ],
      "Usage": { "Type": "Exactly", "Times": 1 },
      "Transitions" : {
        "NextObservations": ["string-id", "string-id", "string-id"]
      }      
    },
    // Additional observations...
  ]
}
```

<!-- END AWS SOURCE PAGE 0126 -->

<!-- BEGIN AWS SOURCE PAGE 0127 -->
<!-- Navigation title: Events -->
<!-- Navigation path: 6.4 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-events.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-events.md -->
<!-- Raw bytes: 451 -->
<!-- Raw SHA-256: d46dcd064cce4e64cb002b987db72b45b4077e8bd8c4e1045b70c107035fec47 -->



# Events in the Connect Customer Testing language
<a name="testing-language-events"></a>

Events represent expected behaviors from the system that the test framework observes.

**Topics**
+ [Test initiated](testing-language-events-test-initiated.md)
+ [Test completed](testing-language-events-test-completed.md)
+ [Message received](testing-language-events-message-received.md)
+ [Flow action started](testing-language-events-flow-action-started.md)

<!-- END AWS SOURCE PAGE 0127 -->

<!-- BEGIN AWS SOURCE PAGE 0128 -->
<!-- Navigation title: Test initiated -->
<!-- Navigation path: 6.4.1 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-events-test-initiated.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-events-test-initiated.md -->
<!-- Raw bytes: 772 -->
<!-- Raw SHA-256: 6124442e5c6af4f739e63fba845ad610403052bfc872fe2bb0ab164741ed2af7 -->



# Test initiated
<a name="testing-language-events-test-initiated"></a>

Triggered when the test execution begins. This is typically used to set up initial conditions such as override system behaviors before the actual flow execution starts.

## Parameters
<a name="testing-language-events-test-parameters"></a>
+ Identifier - Unique identifier for the event. (API need to specify this identifier in order for the UI to render properly)
+ Type - Must always be `TestInitiated`.
+ Actor - Must always be `System`. This indicates that the event originates from the testing system.
+ Properties - Empty object. No additional properties are required.

```
{
    "Identifier": "unique identifier",
    "Type": "TestInitiated",
    "Actor": "System",
    "Properties": {}
}
```

<!-- END AWS SOURCE PAGE 0128 -->

<!-- BEGIN AWS SOURCE PAGE 0129 -->
<!-- Navigation title: Test completed -->
<!-- Navigation path: 6.4.2 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-events-test-completed.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-events-test-completed.md -->
<!-- Raw bytes: 580 -->
<!-- Raw SHA-256: 13aa11302dc09e47147e59ff718880d6d40bfdb3a00e24fdfd2a8bbd04c34e72 -->



# Test completed
<a name="testing-language-events-test-completed"></a>

Triggered when the test execution ends. This event is observed when the test is terminated.

## Parameters
<a name="testing-language-events-test-completed-parameters"></a>
+ Type - Must always be `TestCompleted`.
+ Actor - Must always be `System`. This indicates that the event originates from the testing system.
+ Properties - Empty object. No additional properties are required.

```
{
    "Identifier": "unique identifier",
    "Type": "TestCompleted",
    "Actor": "System",
    "Properties": {}
}
```

<!-- END AWS SOURCE PAGE 0129 -->

<!-- BEGIN AWS SOURCE PAGE 0130 -->
<!-- Navigation title: Message received -->
<!-- Navigation path: 6.4.3 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-events-message-received.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-events-message-received.md -->
<!-- Raw bytes: 2516 -->
<!-- Raw SHA-256: 287b4278e5cc4bfb4da28142ae144f52e98ccbe9634013102f93a240e818e845 -->



# Message received
<a name="testing-language-events-message-received"></a>

Observes when the system plays a prompt or send any voice response to the simulated customer. This event can match messages using different criteria.

## Parameters
<a name="testing-language-events-message-received-parameters"></a>
+ Identifier - Unique identifier for the event (API need to specify this identifier in order for the UI to render properly)
+ Type - Must always be `MessageReceived`.
+ Actor - Must always be `System`. This indicates the event originate from the testing system.
+ Properties - Empty object. Object containing the following message details:
  + PromptId (Optional): Specific prompt ID or ARN to match
  + Text (Optional): Text content of the message to match
  + SSML (Optional): SSML content to match
  + Media (Optional): External media source details
    + Uri: Location of the media file
    + SourceType: Source from which media is fetched such as S3
    + MediaType: Type of media such as "audio/mpeg"
  + MatchingCriteria - Defines how to match the message:
    + Similarity: Uses semantic matching to find similar messages
    + Inclusion: Checks if the observed message contains the specified text

```
{
    "Identifier": "unique identifier",
    "Type": "MessageReceived",
    "Actor": "System",
    "Properties": {
        "PromptId": "string", // [Optional] A prompt ID or prompt ARN to play to the participant along with gathering input. May not be specified if Text or SSML is also specified. Must be specified either statically or as a single valid JSONPath identifier.
        "Text":  "string", // An optional string that defines text to send to the participant along with gathering input. May not be specified if PromptId or SSML is also specified. May be specified statically or dynamically.
        "SSML": "string", // An optional string that defines SSML to send to the participant along with gathering input. May not be specified if Text or PromptId is also specified May be specified statically or dynamically.
        "Media": { // An optional object that defines an external media source
            "Uri": "string", // Location of the message
            "SourceType": "string",// The source from which the message will be fetched. The only supported type is S3
            "MediaType": "string"// The type of the message to be played. The only supported type is Audio
        },
        "MatchingCriteria": { "Type": "Similarity" } // Alternatively, use "Inclusion".
    }
}
```

<!-- END AWS SOURCE PAGE 0130 -->

<!-- BEGIN AWS SOURCE PAGE 0131 -->
<!-- Navigation title: Flow action started -->
<!-- Navigation path: 6.4.4 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-events-flow-action-started.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-events-flow-action-started.md -->
<!-- Raw bytes: 4515 -->
<!-- Raw SHA-256: 04dc7ed053061eb1acaba5301b72ce96f5d6c84496e796512c0dbf40097108c3 -->



# Flow action started
<a name="testing-language-events-flow-action-started"></a>

Observes when a specific flow action begins execution. This allows you to detect when particular flow actions are executed during the simulation.

## Invoke Lambda function
<a name="testing-language-events-flow-action-started-invoke-lambda"></a>

Observes when a Lambda function invocation action starts.

### Parameters
<a name="testing-language-events-flow-action-started-invoke-lambda-parameters"></a>
+ Identifier - Unique identifier for the event (In preview, API need to specify this identifier in order for the UI to render properly)
+ Type - Must always be `FlowActionStarted`.
+ Actor - Must always be `System`. This indicates that the event originates from the testing system.
+ Properties:
  + ActionType - Must always be `InvokeLambdaFunction`.
  + ActionParameters:
    + LambdaFunctionARN: The ARN of the Lambda function being invoked

```
{
    "Identifier": "unique identifier",  
    "Type": "FlowActionStarted",  
    "Actor": "System", 
    "Properties": { 
        "ActionType": "InvokeLambdaFunction", // V2 JSON action type.
        "ActionParameters": { // V2 JSON action parameters.
            "LambdaFunctionARN": "string"
        }
    }
}
```

## Check hours of operation
<a name="testing-language-events-flow-action-started-check-hours-of-operation"></a>

Observes when the flow checks hours of operation.

### Parameters
<a name="testing-language-events-flow-action-started-check-hours-of-operation-parameters"></a>
+ Identifier - Unique identifier for the event (API need to specify this identifier in order for the UI to render properly)
+ Type - Must always be `FlowActionStarted`.
+ Actor - Must always be `System`. This indicates that the event originates from the testing system.
+ Properties:
  + ActionType - Must always be `CheckHoursOfOperation`.
  + ActionParameters:
    + HoursOfOperationId: The ID or ARN of the hours of operation resource being checked

```
{
    "Identifier": "unique identifier",  
    "Type": "FlowActionStarted",  
    "Actor": "System", 
    "Properties": { 
        "ActionType": "CheckHoursOfOperation", // V2 JSON action type.
        "ActionParameters": { // V2 JSON action parameters.
            "HoursOfOperationId": "string"
        }
    }
}
```

## Transfer contact to queue
<a name="testing-language-events-flow-action-started-transfer-to-contact-queue"></a>

Observes when a contact is being transferred to a queue.

### Parameters
<a name="testing-language-events-flow-action-started-transfer-to-contact-queue-parameters"></a>
+ Identifier - Unique identifier for the event (API need to specify this identifier in order for the UI to render properly)
+ Type - Must always be `FlowActionStarted`.
+ Actor - Must always be `System`. This indicates that the event originates from the testing system.
+ Properties:
  + ActionType - Must always be `TransferContactToQueue`.
  + ActionParameters:
    + QueueId: The ID or ARN of the target queue
    + AgentId (Optional): Specific agent ID if transferring to a particular agent

```
{
    "Identifier": "unique identifier",  
    "Type": "FlowActionStarted",  
    "Actor": "System", 
    "Properties": { 
        "ActionType": "TransferContactToQueue", // V2 JSON action type.
        "ActionParameters": { // V2 JSON action parameters.
            "QueueId": "string",
            "AgentId": "string"
        }
    }
}
```

## Connect participant with Lex bot
<a name="testing-language-events-flow-action-started-connect-participant-with-lex-bot"></a>

Observes when a participant is being connected to a Lex bot.

### Parameters
<a name="testing-language-events-flow-action-started-connect-participant-with-lex-bot-parameters"></a>
+ Identifier - Unique identifier for the event (API need to specify this identifier in order for the UI to render properly)
+ Type - Must always be `FlowActionStarted`.
+ Actor - Must always be `System`. This indicates that the event originates from the testing system.
+ Properties:
  + ActionType - Must always be `ConnectParticipantWithLexBot`.
  + ActionParameters:
    + LexV2Bot: Object containing bot details
      + AliasArn: The ARN of the Lex V2 bot alias

```
{
    "Identifier": "unique identifier",
    "Type": "FlowActionStarted",  
    "Actor": "System",
    "Properties": {
        "ActionType": "ConnectParticipantWithLexBot",
        "ActionParameters": {
            "LexV2Bot": {
                "AliasArn": "string"
            }
        }
    }
}
```

<!-- END AWS SOURCE PAGE 0131 -->

<!-- BEGIN AWS SOURCE PAGE 0132 -->
<!-- Navigation title: Actions -->
<!-- Navigation path: 6.5 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-actions.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-actions.md -->
<!-- Raw bytes: 179 -->
<!-- Raw SHA-256: a83ca4c04e5c919f24eca3e10ec3babb6eede35186044e2f9a65499bdd0f0e9a -->



# Actions in the Connect Customer Testing language
<a name="testing-language-actions"></a>

Actions represent what the testing framework executes in response to observed events.

<!-- END AWS SOURCE PAGE 0132 -->

<!-- BEGIN AWS SOURCE PAGE 0133 -->
<!-- Navigation title: Assertion -->
<!-- Navigation path: 6.5.1 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-actions-assertion.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-actions-assertion.md -->
<!-- Raw bytes: 1458 -->
<!-- Raw SHA-256: 9544d85a1539799a8890531539d5484454a6ccffeaa9d982b3c1b20816718e88 -->



# Assertion
<a name="testing-language-actions-assertion"></a>

Validates that a specific attribute or value in the flow matches expected criteria.

## Parameters
<a name="testing-language-actions-assertion-parameters"></a>
+ Identifier: Unique identifier for the action
+ Type: Must be `Assert`
+ Parameters:
  + Namespace: JSON path to the attribute value to check
  + Operator: Comparison operator to use (see [Supported operators](#testing-language-actions-assertion-operators))
  + Operand: Expected value to compare against
+ Transitions
  + NextAction: The unique identifier for the next action

## Supported operators
<a name="testing-language-actions-assertion-operators"></a>
+ Equals: Exact match
+ TextStartsWith: Text begins with the operand
+ TextEndsWith: Text ends with the operand
+ TextContains: Text contains the operand
+ NumberGreaterThan: Numeric value is greater than operand
+ NumberGreaterOrEqualTo: Numeric value is greater than or equal to operand
+ NumberLessThan: Numeric value is less than operand
+ NumberLessOrEqualTo: Numeric value is less than or equal to operand
+ Exists: Checks if the attribute exists (operand not required)

```
{
   "Identifier": "ActionId",
   "Type": "Assert",
   "Parameters": {
       "Namespace": "string", // Data path to fetch.
       "Operator": "string", // Comparison operator.
       "Operand": "string" // Expected value to compare.
   },
   "Transitions": { "NextAction": "string" }
}
```

<!-- END AWS SOURCE PAGE 0133 -->

<!-- BEGIN AWS SOURCE PAGE 0134 -->
<!-- Navigation title: Send Instruction -->
<!-- Navigation path: 6.5.2 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-actions-send-instruction.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-actions-send-instruction.md -->
<!-- Raw bytes: 3859 -->
<!-- Raw SHA-256: a1e31db33656478a9352882b0012d90d4a1f39a6a6372493c9b7afedc2e7f943 -->



# Send Instruction
<a name="testing-language-actions-send-instruction"></a>

Simulates customer input during the test execution. This action allows you to send DTMF tones or voice input as if a customer were interacting with the flow.

## DTMF input
<a name="testing-language-actions-send-instruction-dtmf"></a>

Simulates a customer pressing keys on their phone keypad.

### Parameters
<a name="testing-language-actions-send-instruction-dtmf-parameters"></a>
+ Identifier: Unique identifier for the action
+ Type: Must be `SendInstruction`
+ Parameters:
  + ActionType: Must be `SendInstruction`
  + Actor: `Customer` indicates this simulates customer behavior
  + Instruction: Object defining the instruction type
    + Type: Must be `DtmfInput`
    + Properties:
      + Value: String or number representing the DTMF input (e.g., "1", "\#", "\*")
+ Transitions:
  + NextAction: The unique identifier for the next action

```
{
    "Identifier": "ActionId",
    "Type": "SendInstruction",
    "Parameters": {
        "ActionType": "SendInstruction",
        "Actor" : "Customer",
        "Instruction": {
            "Type": "DtmfInput",
            "Properties": {
                "Value": "string"
            }
        }
    },
    "Transitions": { "NextAction": "string" }
}
```

## Text and Utterance Input
<a name="testing-language-actions-send-instruction-text-utterance"></a>

Simulates customer voice or text input. This is used for Lex bot or AI agent interactions.

### Parameters
<a name="testing-language-actions-send-instruction-text-utterance-parameters"></a>
+ Identifier: Unique identifier for the action
+ Type: Must be `SendInstruction`
+ Parameters:
  + ActionType: Must be `SendInstruction`
  + Actor: `Customer` indicates this simulates customer behavior
  + Instruction: Object defining the instruction
    + Type: Must be `Utterance`
    + Properties:
      + Text (Optional): Plain text input to send
      + SSML (Optional): SSML-formatted input to send
      + LanguageCode: Language code for the input (e.g., "en-US")
+ Transitions:
  + NextAction: The unique identifier for the next action

```
{
    "Identifier": "ActionId",
    "Type": "SendInstruction",
    "Parameters": {
        "ActionType": "SendInstruction",
        "Actor" : "Customer",
        "Instruction": {
            "Type": "Utterance",
            "Properties": {
                "Text":  "string", // An optional string that defines text to send to the participant along with gathering input. May not be specified if PromptId or SSML is also specified. May be specified statically or dynamically.
                "SSML": "string", // An optional string that defines SSML to send to the participant along with gathering input. May not be specified if Text or PromptId is also specified May be specified statically or dynamically.,
                "LanguageCode": "en-US"
            }
        }
    },
    "Transitions": { "NextAction": "string" }
}
```

## Disconnect
<a name="testing-language-actions-send-instruction-disconnect"></a>

Simulates customer ending the call.

### Parameters
<a name="testing-language-actions-send-instruction-disconnect-parameters"></a>
+ Identifier: Unique identifier for the action
+ Type: Must be `SendInstruction`
+ Parameters:
  + ActionType: Must be `SendInstruction`
  + Actor: `Customer` indicates this simulates customer behavior
  + Instruction: Object defining the instruction
    + ActionType: Must be `SendInstruction`
    + Type: Must be `Disconnect`
+ Transitions:
  + NextAction: The unique identifier for the next action

```
{
    "Identifier": "ActionId",
    "Type": "SendInstruction",
    "Parameters": {
        "ActionType": "SendInstruction",
        "Actor" : "Customer",
        "Instruction": {
            "Type": "Disconnect"
        }
    },
    "Transitions": { "NextAction": "string" }
}
```

<!-- END AWS SOURCE PAGE 0134 -->

<!-- BEGIN AWS SOURCE PAGE 0135 -->
<!-- Navigation title: Override system behavior -->
<!-- Navigation path: 6.5.3 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-actions-override-system-behavior.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-actions-override-system-behavior.md -->
<!-- Raw bytes: 16501 -->
<!-- Raw SHA-256: 725d3eafba117e754e383d066a814e6e573822b9382adb191e881e6394e73b71 -->



# Override system behavior
<a name="testing-language-actions-override-system-behavior"></a>

Modifies how specific flow actions behave during test execution. This allows you to mock external dependencies, substitute resources, or simulate specific scenarios without modifying the actual flow.

## InvokeLambdaFunction
<a name="testing-language-actions-override-lambda"></a>

Override Lambda function behavior by substituting with a different function or mocking the response.

### Substitute resource strategy
<a name="testing-language-actions-override-lambda-substitute"></a>

Redirects Lambda invocations to a different function ARN.

#### Parameters
<a name="testing-language-actions-override-lambda-substitute-parameters"></a>
+ Identifier: Unique identifier for the action
+ Type: Must be `OverrideSystemBehavior`
+ Parameters:
  + ActionType: Must be `OverrideSystemBehavior`
  + Behavior: Object defining the behavior to override
    + Type: Must be `FlowAction`
    + Properties:
      + ActionType: Must be `InvokeLambdaFunction`
      + ActionParameters:
        + LambdaFunctionARN: The ARN of the Lambda function to override
      + Strategy: Object defining the override strategy
        + Type: Must be `SubstituteResource`
        + SubstituteArn: ARN of the replacement Lambda function to use
+ Transitions:
  + NextAction: The unique identifier for the next action

```
{
    "Identifier": "ActionId",
    "Type": "OverrideSystemBehavior",
    "Parameters": {
        "ActionType": "OverrideSystemBehavior",
        "Behavior": {
            "Type": "FlowAction",
            "Properties": {
                "ActionType" : "InvokeLambdaFunction",
                "ActionParameters": { 
                    "LambdaFunctionARN" : "string"
                },
                "Strategy": { 
                    "Type": "SubstituteResource",
                    "SubstituteArn": "string"
                }
            }
        }
    },
    "Transitions": { "NextAction": "string" }
}
```

#### Mock response strategy - Success
<a name="testing-language-actions-override-lambda-mock-success"></a>

```
{
    "Identifier": "ActionId",
    "Type": "OverrideSystemBehavior",
    "Parameters": {
        "ActionType": "OverrideSystemBehavior",
        "Behavior": {
            "Type": "FlowAction",
            "Properties": {
                "ActionType" : "InvokeLambdaFunction",
                "ActionParameters": { 
                    "LambdaFunctionARN" : "string"
         
                },
                "Strategy": { 
                    "Type": "MockResponse",
                    "Response": {
                        "Type" : "ExecutionResult", 
                        "ExecutionResult" : {
                            "DelaySeconds" : Number,
                            "LoadedData" : "serialized JSON"
                        }
                    }
                }
            }
        }
    },
    "Transitions": { "NextAction": "string" }
}
```

#### Mock response strategy - Error
<a name="testing-language-actions-override-lambda-mock-error"></a>

Simulates a Lambda function error without actual invocation.

```
{
    "Identifier": "ActionId",
    "Type": "OverrideSystemBehavior",
    "Parameters": {
        "ActionType": "OverrideSystemBehavior",
        "Behavior": {
            "Type": "FlowAction",
            "Properties": {
                "ActionType" : "InvokeLambdaFunction",
                "ActionParameters": { 
                    "LambdaFunctionARN" : "lambda-arn-to-mock"
                },
                "Strategy": { 
                    "Type": "MockResponse",
                    "Response": {
                        "Type" : "Error", 
                        "Error" : {
                            "DelaySeconds" :  Number,
                            "Value" : "TimeLimitExceeded|NoMatchingError"
                        }
                    }
                }
            }
        }
    },
    "Transitions": { "NextAction": "string" }
}
```

## CheckHoursOfOperation
<a name="testing-language-actions-override-hours"></a>

Override hours of operation checks to test different time-based scenarios.

### Substitute resource strategy
<a name="testing-language-actions-override-hours-substitute"></a>

Redirects hours of operation checks to a different hours of operation configuration.

#### Parameters
<a name="testing-language-actions-override-hours-substitute-parameters"></a>
+ Identifier - Unique identifier for the action
+ Type - Must be `OverrideSystemBehavior`
+ Parameters:
  + ActionType: Must be `OverrideSystemBehavior`
  + Behavior: Object defining the behavior to override
    + Type: Must be `FlowAction`
    + Properties
      + ActionType: Must be `CheckHoursOfOperation`
      + ActionParameters:
        + HoursOfOperationId: The ID/ARN of the hours of operation to override
      + Strategy:
        + Type: Must be `SubstituteResource`
        + SubstituteArn: ARN of the replacement hours of operation resource
+ Transitions:
  + NextAction: The unique identifier for the next action

```
{
    "Identifier": "ActionId",
    "Type": "OverrideSystemBehavior",
    "Parameters": {
        "ActionType": "OverrideSystemBehavior",
        "Behavior": {
            "Type": "FlowAction",
            "Properties": {
                "ActionType" : "CheckHoursOfOperation",
                "ActionParameters": { 
                    "HoursOfOperationId" : "string"
                },
                "Strategy": { 
                    "Type": "SubstituteResource",
                    "SubstituteArn": "string"
                }
            }
        }
    },
    "Transitions": { "NextAction": "string" }
}
```

#### Mock response strategy - Success
<a name="testing-language-actions-override-hours-mock-success"></a>

Returns a predefined hours of operation check result.

```
{
    "Identifier": "ActionId",
    "Type": "OverrideSystemBehavior",
    "Parameters": {
        "ActionType": "OverrideSystemBehavior",
        "Behavior": {
            "Type": "FlowAction",
            "Properties": {
                "ActionType": "CheckHoursOfOperation",
                "ActionParameters": {
                    "HoursOfOperationId": "string"
                },
                "Strategy": {
                    "Type": "MockResponse",
                    "Response": {
                        "Type": "ExecutionResult",
                        "ExecutionResult": {
                            "Value": "InHours|OutOfHours"
                        }
                    }
                }
            }
        }
    },
    "Transitions": {
        "NextAction": "string"
    }
}
```

#### Mock response strategy - Error
<a name="testing-language-actions-override-hours-mock-error"></a>

Simulates an error during hours of operation check.

```
{
    "Identifier": "ActionId",
    "Type": "OverrideSystemBehavior",
    "Parameters": {
        "ActionType": "OverrideSystemBehavior",
        "Behavior": {
            "Type": "FlowAction",
            "Properties": {
                "ActionType": "CheckHoursOfOperation",
                "ActionParameters": {
                    "HoursOfOperationId": "arn:aws:connect:us-west-2:489887583805:instance/0b6b36d4-add8-4fc2-bb5b-72b8e4042838/operating-hours/90d61ae9-79b5-4940-91e5-3e38f8383958"
                },
                "Strategy": {
                    "Type": "MockResponse",
                    "Response": {
                        "Type": "Error",
                        "Error": {
                            "Value": "NoMatchingError"
                        }
                    }
                }
            }
        }
    },
    "Transitions": {
        "NextAction": "string"
    }
}
```

## ConnectParticipantWithLexBot
<a name="testing-language-actions-override-lex"></a>

Override Lex bot behaviors to use a different bot for testing or mock responses.

### Substitute resource strategy
<a name="testing-language-actions-override-lex-substitute"></a>

#### Parameters
<a name="testing-language-actions-override-lex-substitute-parameters"></a>
+ Identifier - Unique identifier for the action
+ Type - Must be `OverrideSystemBehavior`
+ Parameters
  + ActionType - Must be `OverrideSystemBehavior`
  + Behavior:
    + Type: Must be `FlowAction`
    + Properties:
      + ActionType - Must be `ConnectParticipantWithLexBot`
      + ActionParameters:
        + LexV2Bot: Object containing the bot to override
          + AliasArn: ARN of the Lex bot alias to override
      + Strategy:
        + Type: Must be `SubstituteResource`
        + SubstituteArn: ARN of the replacement Lex bot alias
+ Transitions:
  + NextAction: The unique identifier for the next action

```
{
    "Identifier": "ActionId",
    "Type": "OverrideSystemBehavior",
    "Parameters": {
        "ActionType": "OverrideSystemBehavior",
        "Behavior": {
            "Type": "FlowAction",
            "Properties": {
                "ActionType" : "ConnectParticipantWithLexBot",
                "ActionParameters" : {
                    "LexV2Bot": {
                       "AliasArn": "string"
                    }
                },
                "Strategy": {
                    "Type": "SubstituteResource",
                    "SubstituteArn": "string"
                }
             }
         }
    },
    "Transitions": { "NextAction": "string" }
}
```

#### Mock response strategy - Success
<a name="testing-language-actions-override-lex-mock-success"></a>

Returns a predefined successful response without invoking the actual Lex bot.

```
{
    "Identifier": "ActionId",
    "Type": "OverrideSystemBehavior",
    "Parameters": {
        "ActionType": "OverrideSystemBehavior",
        "Behavior": {
            "Type": "FlowAction",
            "Properties": {
                "ActionType": "ConnectParticipantWithLexBot",
                "ActionParameters": {
                    "LexV2Bot": {
                        "AliasArn": "string"
                    }
                },
                "Strategy": {
                    "Type": "MockResponse",
                    "Response": {
                        "Type": "ExecutionResult",
                        "ExecutionResult": {
                            "DelaySeconds": Number,
                            "LoadedData": "serialized JSON"
                        }
                    }
                }
            }
        }
    },
    "Transitions": { "NextAction": "string" }
}
```

#### Mock response strategy - Error
<a name="testing-language-actions-override-lex-mock-error"></a>

Simulates a Lex bot with error without actual invocation.

```
{
    "Identifier": "ActionId",
    "Type": "OverrideSystemBehavior",
    "Parameters": {
        "ActionType": "OverrideSystemBehavior",
        "Behavior": {
            "Type": "FlowAction",
            "Properties": {
                "ActionType": "ConnectParticipantWithLexBot",
                "ActionParameters": {
                    "LexV2Bot": {"AliasArn": "string"}
                },
                "Strategy": {
                    "Type": "MockResponse",
                    "Response": {
                        "Type": "Error",
                        "Error": {
                            "DelaySeconds": Number,
                            "Value": "TimeLimitExceeded|NoMatchingError"
                        }
                    }
                }
            }
        }
    },
    "Transitions": { "NextAction": "string" }
}
```

## TransferContactToQueue
<a name="testing-language-actions-override-transfer"></a>

Override queue transfer behavior to substitute queues or simulate transfer failures.

### Substitute resource strategy
<a name="testing-language-actions-override-transfer-substitute"></a>

Redirects queue transfers to a different queue.

#### Parameters
<a name="testing-language-actions-override-transfer-substitute-parameters"></a>
+ Identifier - Unique identifier for the action
+ Type - Must be `OverrideSystemBehavior`
+ Parameters
  + ActionType - Must be `OverrideSystemBehavior`
  + Behavior
    + Type: `FlowAction`
    + Properties
      + ActionType - Must be `TransferContactToQueue`
      + ActionParameters:
        + QueueId: ID/ARN of the queue to override
      + Strategy:
        + Type: Must be `SubstituteResource`
        + SubstituteArn: ARN of the replacement queue
+ Transitions:
  + NextAction: The unique identifier for the next action

```
{
    "Identifier": "ActionId",
    "Type": "OverrideSystemBehavior",
    "Parameters": {
        "ActionType": "OverrideSystemBehavior",
        "Behavior": {
            "Type": "FlowAction",
            "Properties": {
                "ActionType" : "TransferContactToQueue",
                "ActionParameters" : {
                    "QueueId": "string"
                },
                "Strategy": {
                    "Type": "SubstituteResource",
                    "SubstituteArn": "string"
                }
             }
         }
    },
    "Transitions": { "NextAction": "string" }
}
```

#### Mock response strategy - Error
<a name="testing-language-actions-override-transfer-mock-error"></a>

Simulates queue transfer failures for testing error paths.

```
{
    "Identifier": "ActionId",
    "Type": "OverrideSystemBehavior",
    "Parameters": {
        "ActionType": "OverrideSystemBehavior",
        "Behavior": {
            "Type": "FlowAction",
            "Properties": {
                "ActionType": "TransferContactToQueue",
                "ActionParameters": {
                    "QueueId": "string"
                },
                "Strategy": {
                    "Type": "MockResponse",
                    "Response": {
                        "Type": "Error",
                        "Error": {
                            "Value": "QueueAtCapacity|NoMatchingError"
                        }
                    }
                }
            }
        }
    },
    "Transitions": {
        "NextAction": "string"
    }
}
```

## DequeueAndTransferToQueue
<a name="testing-language-actions-override-dequeue"></a>

Override behavior when dequeuing a contact and transferring to another queue.

### Substitute resource strategy
<a name="testing-language-actions-override-dequeue-substitute"></a>

#### Parameters
<a name="testing-language-actions-override-dequeue-substitute-parameters"></a>
+ Identifier - Unique identifier for the action
+ Type - Must be `OverrideSystemBehavior`
+ Parameters
  + ActionType - Must be `OverrideSystemBehavior`
  + Behavior:
    + Type: `FlowAction`
    + Properties:
      + ActionType - Must be `DequeueAndTransferToQueue`
      + ActionParameters:
        + QueueId: ID/ARN of the queue to override
      + Strategy:
        + Type: Must be `SubstituteResource`
        + SubstituteArn: ARN of the replacement queue
+ Transitions
  + NextAction: The unique identifier for the next action

```
{
    "Identifier": "ActionId",
    "Type": "OverrideSystemBehavior",
    "Parameters": {
        "ActionType": "OverrideSystemBehavior",
        "Behavior": {
            "Type": "FlowAction",
            "Properties": {
                "ActionType" : "DequeueAndTransferToQueue",
                "ActionParameters" : {
                    "QueueId": "string"
                },
                "Strategy": {
                    "Type": "SubstituteResource",
                    "SubstituteArn": "string"
                }
             }
         }
    },
    "Transitions": { "NextAction": "string" }
}
```

#### Mock response strategy - Error
<a name="testing-language-actions-override-dequeue-mock-error"></a>

Simulates dequeue and transfer failures.

```
{
    "Identifier": "ActionId",
    "Type": "OverrideSystemBehavior",
    "Parameters": {
        "ActionType": "OverrideSystemBehavior",
        "Behavior": {
            "Type": "FlowAction",
            "Properties": {
                "ActionType": "DequeueAndTransferToQueue",
                "ActionParameters": {
                    "QueueId": "string"
                },
                "Strategy": {
                    "Type": "MockResponse",
                    "Response": {
                        "Type": "Error",
                        "Error": {
                            "Value": "QueueAtCapacity|NoMatchingError"
                        }
                    }
                }
            }
        }
    },
    "Transitions": {
        "NextAction": "string"
    }
}
```

<!-- END AWS SOURCE PAGE 0135 -->

<!-- BEGIN AWS SOURCE PAGE 0136 -->
<!-- Navigation title: Test Control Actions -->
<!-- Navigation path: 6.5.4 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-actions-test-control.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/testing-language-actions-test-control.md -->
<!-- Raw bytes: 2200 -->
<!-- Raw SHA-256: 35e5d8fbfa1ad9f00b4da9e271a06af600a4b26617cce1dc09b2ca80441ec0b8 -->



# Test Control Actions
<a name="testing-language-actions-test-control"></a>

Special actions that control test execution flow and debugging.

## End Test
<a name="testing-language-actions-test-control-end"></a>

Explicitly terminates the test execution. Use this when you want to end the test at a specific point rather than waiting for natural completion.

### Parameters
<a name="testing-language-actions-test-control-end-parameters"></a>
+ Identifier - Unique identifier for the action
+ Type - Must be `TestControl`
+ Parameters:
  + Action Type: Must be `TestControl`
  + Command: Object defining the control command
    + Type: Must be `EndTest`
+ Transitions
  + NextAction: The unique identifier for the next action

```
{
    "Identifier": "ActionId",
    "Type": "TestControl",
    "Parameters": {
        "ActionType": "TestControl",
        "Command": {
           "Type": "EndTest"
        }
    },
    "Transitions": { "NextAction": "string" }
}
```

## Log Data
<a name="testing-language-actions-test-control-log"></a>

Captures and logs specific attribute values during test execution for debugging and validation purposes. The logged data appears in the test execution results.

### Parameters
<a name="testing-language-actions-test-control-log-parameters"></a>
+ Identifier - Unique identifier for the action
+ Type - Must be `TestControl`
+ Parameters:
  + Action Type: Must be `TestControl`
  + Command: Object defining the control command
    + Type: Must be `LogData`
    + Properties:
      + Expressions: Object containing key-value pairs where:
        + Key: A descriptive label for the logged value
        + Value: JSON path to extract the attributes (e.g., "$.Queue.Name")
+ Transitions
  + NextAction: The unique identifier for the next action

```
{
    "Identifier": "ActionId",
    "Type": "TestControl",
    "Parameters": {
        "ActionType": "TestControl",
        "Command": {
            "Type": "LogData",
            "Properties": {
                "Expressions": {
                    "string":"string", //"myContactId": "$.ContactId"
                ...
                }
            }
        }
    },
    "Transitions": { "NextAction": "string" }
}
```

<!-- END AWS SOURCE PAGE 0136 -->

<!-- BEGIN AWS SOURCE PAGE 0137 -->
<!-- Navigation title: Document history -->
<!-- Navigation path: 7 -->
<!-- Source HTML: https://docs.aws.amazon.com/connect/latest/devguide/doc-history.html -->
<!-- Source Markdown: https://docs.aws.amazon.com/connect/latest/devguide/doc-history.md -->
<!-- Raw bytes: 475 -->
<!-- Raw SHA-256: 291f3a411f89720d955c1c62244da9ce3b793501776f025f1266d08eaa320db4 -->



# Document history for the Amazon Connect Developer Guide
<a name="doc-history"></a>

The following table describes the documentation releases for Amazon Connect.

| Change | Description | Date | 
| --- |--- |--- |
| [Initial release](#doc-history) | Initial release of the Amazon Connect Developer Guide. This guide provides developer-focused content including API best practices, the Connect flow language, rules function language, and testing language. | May 15, 2026 | 

<!-- END AWS SOURCE PAGE 0137 -->
