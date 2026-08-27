

# Edit a forecast in Connect Customer
<a name="edit-forecast"></a>

In the Connect Customer admin website, there are two ways you can edit a forecast at the queue channel level: you can make your edits directly in the user interface, or you can upload a CSV file that contains your edits. 

Editing the forecast allows you to modify the forecast values to better reflect changes in contact patterns, such as a special event that could increase volume by 10 percent during a specific week. If the edited forecast is no longer applicable, you can also remove the changes.

**Important**  
Editing a forecast is not available when viewing data at the demand group level. However, edits that you make at the queue level do impact demand group level forecasts.

**Topics**
+ [How to edit a forecast](#howto-edit-forecast)
+ [Important things to know about using a CSV file to edit forecasts](#important-things-to-know-edit-forecast)
+ [How to edit a forecast using a CSV upload](#howto-edit-forecast-csv)
+ [How to remove your forecast edits](#howto-remove-forecast-edits)

## How to edit a forecast
<a name="howto-edit-forecast"></a>

1. Log in to the Connect Customer admin website with an account that has security profile permissions for **Analytics and Optimization**, **Forecasting - Edit**. 

   For more information, see [Assign permissions](required-optimization-permissions.md). 

1. On the Connect Customer navigation menu, select **Analytics and optimization**, **Forecasting**, and then choose the **Forecast** tab.

1. Choose the forecast to edit, and then choose **Actions**, **Edit forecast**.

1. The **Edit forecast** pane opens. It displays pre-filled values based on your selections from the currently selected forecast, as shown in the following image.  
![A long-term forecast for the BasicQueue, Voice and Chat channels.](http://docs.aws.amazon.com/connect/latest/adminguide/images/forecasts-edit1.png)

   For example, the preceding image shows a long-term forecast selected with **BasicQueue** and the **Voice** and **Chat** channels. The **Edit forecast** pane is automatically populated with these selections. 

1. You can further configure the date range, queues, channels, and metrics, depending on the type of operation you want to use for editing the forecast:

   1. **Date range**:
      + For short-term forecasts, you can select a 31-day range for editing at a time. The changes are applied to each interval (either 15 minutes or 30 minutes, depending on your default settings) within the selected date range. 

        You can also limit the edits to a specific time range by clearing **All day** and instead selecting a start and end time. This feature allows you to adjust the forecast for a specific time window. 

        The following image shows the **Data range** section of the **Edit forecast - Short term** pane.   
![The Edit forecast pane, the Date range section.](http://docs.aws.amazon.com/connect/latest/adminguide/images/forecasts-edit2.png)
      + For long-term forecasts, you can select a date range of up to 64 weeks. Edits are applied at a daily granularity.

   1. **Queues and channels**: You can choose **All queues** or search and add individual queues one by one. You also have the option of removing any selected queues. Similarly, you can select channels such as **Voice** or **Chat** as needed.

   1. **Metrics**: Metrics allow you to apply specific operations to your selection based on the type of edit you want to make. You can apply these operations to either [Contact volume](metrics-definitions.md#contact-volume), [Average handle time](metrics-definitions.md#average-handle-time), or both, depending on your needs. 

      The following image shows the location of **Metrics** on the page, and the dropdown list of options.  
![The dropdown list of Metrics options.](http://docs.aws.amazon.com/connect/latest/adminguide/images/forecasts-edit3.png)

      Choose from the following operation types:
      + **Decrease by percentage**: The percentage decrease is applied based on the distribution of the last computed forecast value across the selected time range intervals. 

         For example, if you have 100 contacts in a 15-minute interval and apply a 10% decrease, the new value will be 90 contacts.
      + **Increase by percentage**: The percentage increase is applied based on the distribution of the last computed forecast value across the selected time range intervals. 

         For example, if you have 100 contacts in a 15-minute interval and apply a 10% increase, the new value will be 110 contacts.
      + **Decrease by value**: The decrease is applied based on the distribution of the last computed values across the selected time range intervals. 

         For example, if you're editing a long-term forecast spanning two days with intervals showing 40 contacts on day 1 and 60 contacts on day 2, and you want to decrease the value by 10, the decrease will be proportionally distributed across both days. For interval 1, the decrease would be 10 \* (40 / (40\+60)) = 4, resulting in a final value of 36. Similarly for interval 2, the final value would be 54.
      + **Increase by value**: The increase is applied based on the distribution of the last computed values across the selected time range intervals, similar to the decrease by value operation.

        For example, Interval 1 will increase to 44, and Interval 2 will increase to 66.
      + **Set by value**: The selected value is applied based on the distribution of contact volume or average handle time across intervals, similar to the decrease by value operation. 

        For example, in this case, Interval 1 will be set to 4, and Interval 2 will be set to 6.
**Note**  
Any operation resulting in a value of less than 0 will automatically set the value to 0.

1. After you've made your selection, choose **Preview** to view the changes on your screen, as shown in the following image  
![A preview of the forecast changes.](http://docs.aws.amazon.com/connect/latest/adminguide/images/forecasts-edit4.png)

1. Choose **Save** to apply your changes. Your edits are reflected as overrides. You can make edits as many times as needed. 
   + For overlapping intervals, the most recent edit persists. 
   + For non-overlapping intervals, all interval edits persist.

   The following image shows an example of edits saved to the UAT-FG forecast.   
![A forecast after edits have been saved.](http://docs.aws.amazon.com/connect/latest/adminguide/images/forecasts-edit5.png)

## Important things to know about using a CSV file to edit forecasts
<a name="important-things-to-know-edit-forecast"></a>
+ The override data file be must a CSV file and it must be in the required format. If the file format and data don't meet the requirements, the upload does not work. We recommend downloading and using the template provided to help you prepare the historical data. 

  The following image shows an example CSV file with data in it.   
![CSV file opened in Excel, historical data that is properly formatted.](http://docs.aws.amazon.com/connect/latest/adminguide/images/wfm-forecasting-override-table.png)

  Following are the requirements for imported data: 
  + `QueueName`: Enter the Connect Customer queue name.
  + `QueueId`: Enter the Connect Customer queue ID. To find the queue ID in the Connect Customer admin website, on the left navigation, go to **Routing**, **Queues**, choose the queue, select **Show additional queue information**. The queue ID is the last number after `/queue/`.
  + `ChannelType`: Enter `VOICE`, `CHAT`, `TASK`, or `EMAIL`.
  + `TimeStamp`: Enter the timestamp in ISO8601 format. For long-term forecast overrides, the time value must be midnight in the [selected time zone](set-forecast-timezone.md). 
  + `IntervalDuration`: Enter `15mins` or `30mins` for short-term forecast, depending on your forecast and schedule interval. Enter `daily` for long-term forecast.
  + `IncomingContactVolume`: Enter the number of inbound, transfer, and callback contacts as an integer.
  + `AverageHandleTime`: Enter the amount of average handle time (in seconds) as type double/decimal.
+ You can upload only one override file for a forecast group.
  + This means if you previously uploaded an override file (for example, with 120 lines of overrides), you must add new overrides to this override file (for example, add 50 new lines of overrides) and re-upload the file that now has 170 lines of overrides. 
  + This also means you need to include overrides for both short-term and long-term forecasts in one file.
+ Both [Contact volume](metrics-definitions.md#contact-volume) and [Average handle time](metrics-definitions.md#average-handle-time) are included in one override file. Both columns must be populated in the override file. 
+ The following special characters are allowed in the CSV file: -, \_, ., (, and ). Space is allowed.

## How to edit a forecast using a CSV upload
<a name="howto-edit-forecast-csv"></a>

1. Review [Important things to know about using CSV upload to edit forecasts](#important-things-to-know-edit-forecast) if you have not yet already done so.

1. On the **Forecasts** page, choose the forecast you want to edit, and then choose **Actions**, **Edit forecast**.

1. In the **Edit forecast** pane, choose the **Upload CSV** tab.

1. Choose **Download the .csv template for override data**.
**Note**  
Connect Customer supports one, which would be the latest, override file per forecast group.   
When you choose to download a template, your template will contain headings but no data.
When you choose to download forecast edits, you will receive the file that was previously uploaded. This option is only visible if a file has been uploaded.

   If you need to make changes later on to the same forecast, you must download the last uploaded file, make your changes, and then upload the file. Connect Customer retains only the last uploaded file.

1. Add override data, and then choose **Upload CSV** to upload it. Choose **Save** to confirm forecast override.

## How to remove your forecast edits
<a name="howto-remove-forecast-edits"></a>

1. On the **Forecasts** page, choose the forecast you want to change, and then choose **Actions**, **Remove forecast edits**.

1. In the **Remove forecast** pane, select a date range, queues, channels, and metrics (Contact volume and Average handle time) from which to remove your edits. 
   +  The **Date range** works the same way as when you [edit a forecast](#howto-edit-forecast). 
   + You can apply multiple edits across different time ranges, and all changes will be applied.

   The following image shows an example **Remove forecasts** pane. Edits made between 2025/06/06 and 2026/08/30 for all queues, for the voice and chat channels, and for only the **Contact volume** metric will be removed.  
![The Remove forecasts pane.](http://docs.aws.amazon.com/connect/latest/adminguide/images/forecasts-edit6.png)

1. Choose **Remove** to apply the changes.