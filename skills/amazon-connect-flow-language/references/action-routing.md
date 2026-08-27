# Flow action routing

Select the action class from runtime context, then open the linked local AWS page
for the exact schema. The action page is authoritative for parameters, results,
condition operators, error types, channel support, and supported flow types.

## Contact actions

Require contact context and generally mutate contact state.

| Action | Authoritative local page |
| --- | --- |
| `CompleteOutboundCall` | [0047](../../../references/aws-docs/developer-guide/pages/0047-contact-actions-completeoutboundcall.md) |
| `CreateCase` | [0048](../../../references/aws-docs/developer-guide/pages/0048-createcase.md) |
| `CreateTask` | [0049](../../../references/aws-docs/developer-guide/pages/0049-createtask.md) |
| `CreateWisdomSession` | [0050](../../../references/aws-docs/developer-guide/pages/0050-createwisdomsession.md) |
| `DequeueContactAndTransferToQueue` | [0051](../../../references/aws-docs/developer-guide/pages/0051-contact-actions-dequeuecontactandtransfertoqueue.md) |
| `EndFlowModuleExecution` | [0052](../../../references/aws-docs/developer-guide/pages/0052-endflowmoduleexecution.md) |
| `GetCase` | [0053](../../../references/aws-docs/developer-guide/pages/0053-getcase.md) |
| `InvokeFlowModule` | [0054](../../../references/aws-docs/developer-guide/pages/0054-flow-language-actions-invoke-flow-module.md) |
| `StartOutboundChatContact` | [0055](../../../references/aws-docs/developer-guide/pages/0055-contact-actions-startoutboundchatcontact.md) |
| `TagContact` | [0056](../../../references/aws-docs/developer-guide/pages/0056-contact-actions-tagcontact.md) |
| `TransferContactToAgent` | [0057](../../../references/aws-docs/developer-guide/pages/0057-contact-actions-transfercontacttoagent.md) |
| `TransferContactToQueue` | [0058](../../../references/aws-docs/developer-guide/pages/0058-contact-actions-transfercontacttoqueue.md) |
| `UnTagContact` | [0059](../../../references/aws-docs/developer-guide/pages/0059-contact-actions-untagcontact.md) |
| `UpdateCase` | [0060](../../../references/aws-docs/developer-guide/pages/0060-updatecase.md) |
| `UpdateContactAttributes` | [0061](../../../references/aws-docs/developer-guide/pages/0061-contact-actions-updatecontactattributes.md) |
| `UpdateContactCallbackNumber` | [0062](../../../references/aws-docs/developer-guide/pages/0062-contact-actions-updatecontactcallbacknumber.md) |
| `UpdateContactData` | [0063](../../../references/aws-docs/developer-guide/pages/0063-contact-actions-updatecontactdata.md) |
| `UpdateContactEventHooks` | [0064](../../../references/aws-docs/developer-guide/pages/0064-contact-actions-updatecontacteventhooks.md) |
| `UpdateContactMediaProcessing` | [0065](../../../references/aws-docs/developer-guide/pages/0065-contact-actions-updatecontactmediaprocessing.md) |
| `UpdateContactMediaStreamingBehavior` | [0066](../../../references/aws-docs/developer-guide/pages/0066-contact-actions-updatecontactmediastreamingbehavior.md) |
| `UpdateContactRecordingAndAnalyticsBehavior` | [0067](../../../references/aws-docs/developer-guide/pages/0067-contact-actions-updatecontactrecordingandanalyticsbehavior.md) |
| `UpdateContactRecordingBehavior` | [0068](../../../references/aws-docs/developer-guide/pages/0068-contact-actions-updatecontactrecordingbehavior.md) |
| `ResumeContact` | [0069](../../../references/aws-docs/developer-guide/pages/0069-contact-actions-updatecontactresumecontact.md) |
| `UpdateContactRoutingBehavior` | [0070](../../../references/aws-docs/developer-guide/pages/0070-contact-actions-updatecontactroutingbehavior.md) |
| `UpdateContactTargetQueue` | [0071](../../../references/aws-docs/developer-guide/pages/0071-contact-actions-updatecontacttargetqueue.md) |
| `UpdateContactTextToSpeechVoice` | [0072](../../../references/aws-docs/developer-guide/pages/0072-contact-actions-updatecontacttexttospeechvoice.md) |
| `UpdatePreviousContactParticipantState` | [0073](../../../references/aws-docs/developer-guide/pages/0073-contact-actions-updatepreviouscontactparticipantstate.md) |

## Flow-control actions

Choose paths without external side effects. A control action can still depend on
runtime data that is unavailable in a participant-less/contact-less context.

| Action | Authoritative local page |
| --- | --- |
| `CheckHoursOfOperation` | [0075](../../../references/aws-docs/developer-guide/pages/0075-flow-control-actions-checkhoursofoperation.md) |
| `CheckMetricData` | [0076](../../../references/aws-docs/developer-guide/pages/0076-flow-control-actions-checkmetricdata.md) |
| `CheckOutboundCallStatus` | [0077](../../../references/aws-docs/developer-guide/pages/0077-flow-control-actions-checkoutboundcallstatus.md) |
| `CheckVoiceId` | [0078](../../../references/aws-docs/developer-guide/pages/0078-flow-control-actions-checkvoiceid.md) |
| `Compare` | [0079](../../../references/aws-docs/developer-guide/pages/0079-flow-control-actions-compare.md) |
| `DistributeByPercentage` | [0080](../../../references/aws-docs/developer-guide/pages/0080-flow-control-actions-distributebypercentage.md) |
| `EndFlowExecution` | [0081](../../../references/aws-docs/developer-guide/pages/0081-flow-control-actions-endflowexecution.md) |
| `GetMetricData` | [0082](../../../references/aws-docs/developer-guide/pages/0082-flow-control-actions-getmetricdata.md) |
| `Loop` | [0083](../../../references/aws-docs/developer-guide/pages/0083-flow-control-actions-loop.md) |
| `StartVoiceIdStream` | [0084](../../../references/aws-docs/developer-guide/pages/0084-flow-control-actions-startvoiceidstream.md) |
| `TransferToFlow` | [0085](../../../references/aws-docs/developer-guide/pages/0085-flow-control-actions-transfertoflow.md) |
| `UpdateFlowAttributes` | [0086](../../../references/aws-docs/developer-guide/pages/0086-flow-control-actions-updateflowattributes.md) |
| `UpdateFlowLoggingBehavior` | [0087](../../../references/aws-docs/developer-guide/pages/0087-flow-control-actions-updateflowloggingbehavior.md) |
| `UpdateRoutingCriteria` | [0088](../../../references/aws-docs/developer-guide/pages/0088-flow-control-actions-updateroutingcriteria.md) |
| `Wait` | [0089](../../../references/aws-docs/developer-guide/pages/0089-flow-control-actions-wait.md) |

## Interactions

Have side effects but do not inherently require contact or participant context.

| Action | Authoritative local page |
| --- | --- |
| `AssociateContactToCustomerProfile` | [0091](../../../references/aws-docs/developer-guide/pages/0091-interactions-associatecontacttocustomerprofile.md) |
| `CreateCallbackContact` | [0092](../../../references/aws-docs/developer-guide/pages/0092-interactions-createcallbackcontact.md) |
| `CreateCustomerProfile` | [0093](../../../references/aws-docs/developer-guide/pages/0093-interactions-createcustomerprofile.md) |
| `InvokeLambdaFunction` | [0094](../../../references/aws-docs/developer-guide/pages/0094-interactions-invokelambdafunction.md) |
| `GetCustomerProfile` | [0095](../../../references/aws-docs/developer-guide/pages/0095-interactions-getcustomerprofile.md) |
| `GetCustomerProfileObject` | [0096](../../../references/aws-docs/developer-guide/pages/0096-interactions-getcustomerprofileobject.md) |
| `GetCalculatedAttributesForCustomerProfile` | [0097](../../../references/aws-docs/developer-guide/pages/0097-interactions-getcalculatedattributesforcustomerprofile.md) |
| `UpdateCustomerProfile` | [0098](../../../references/aws-docs/developer-guide/pages/0098-interactions-updatecustomerprofile.md) |

## Participant actions

Require participant context and produce participant-visible behavior.

| Action | Authoritative local page |
| --- | --- |
| `ConnectParticipantWithLexBot` | [0100](../../../references/aws-docs/developer-guide/pages/0100-participant-actions-connectparticipantwithlexbot.md) |
| `DisconnectParticipant` | [0101](../../../references/aws-docs/developer-guide/pages/0101-participant-actions-disconnectparticipant.md) |
| `GetParticipantInput` | [0102](../../../references/aws-docs/developer-guide/pages/0102-participant-actions-getparticipantinput.md) |
| `MessageParticipant` | [0103](../../../references/aws-docs/developer-guide/pages/0103-participant-actions-messageparticipant.md) |
| `MessageParticipantIteratively` | [0104](../../../references/aws-docs/developer-guide/pages/0104-participant-actions-messageparticipantiteratively.md) |
| `ShowView` | [0105](../../../references/aws-docs/developer-guide/pages/0105-participant-actions-showview.md) |

## Selection traps

- `TransferContactToQueue` transfers to the already configured `TargetQueue`; it
  does not accept the destination as an action parameter.
- `DequeueContactAndTransferToQueue` applies to a contact already queued and is
  not interchangeable with `TransferContactToQueue`.
- `EndFlowModuleExecution` terminates a module and returns control; use
  `EndFlowExecution` for the appropriate whole-flow termination semantics.
- `UpdateContactAttributes` and `UpdateFlowAttributes` write different
  namespaces/lifetimes.
- A `MessageParticipant` prompt is a flow action; a testing-language
  `MessageReceived` is an observation of that behavior.
- The testing override documentation spells one override action
  `DequeueAndTransferToQueue`; do not copy that testing-only discriminator into
  a Flow language action, whose documented type is
  `DequeueContactAndTransferToQueue`.
