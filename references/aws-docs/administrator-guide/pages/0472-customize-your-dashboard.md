

# Customize your Connect Customer dashboard
<a name="dashboard-customize-widgets"></a>

You can customize specific widgets to create dashboards that best fit your business needs. For example, you can create a single line chart that combines contacts queued, average queue answer time, and abandoned contacts. You can apply filters to show your most important queues so you can quickly see how increasing contact volumes impact both wait time and customer abandonment rates.

You can delete or add new metrics, define widget level filters and groupings, re-order and re-size columns, and more. Additionally, you can add new custom metrics to specific widgets in your dashboards. For more information, see. [Custom metrics](custom-metrics-topic.md).

**Topics**
+ [Choose which metrics to display](#dashboard-changing-metrics)
+ [Select custom time thresholds](#select-time-thresholds)
+ [Re-order the metrics](#reorder-metrics)
+ [Re-size columns](#reorder-metrics)
+ [Add comparisons to the Trailing performance widgets](#add-comparisons)
+ [Configure groupings](#configure-groupings)
+ [Configure filters](#configure-filters)
+ [Filter by queue type](#filter-by-queue-type)
+ [Modify thresholds for summary widgets and tables](#dashboard-thresholds)
+ [Add or remove widgets](#dashboard-add-widgets)
+ [Move and resize widgets](#widgets-move-charts)
+ [Create custom dashboards](#dashboard-create-custom)
+ [Create custom calculations of service level metrics](#dashboard-custom-sl)

## Choose which metrics to display in a widget
<a name="dashboard-changing-metrics"></a>

1. In a widget, select the Actions icon and then choose **Edit**. The following image shows the Actions icon for the **Performance overview** widget.   
![The Edit option for the Performance overview widget.](http://docs.aws.amazon.com/connect/latest/adminguide/images/dashboard-changing-metrics-b.png)

1. In the widget's **Edit** pane choose the metric column you want to change; the available metrics for that column appear in the dropdown list. 

   The following image shows a widget **Edit** pane, the **Widget name** box (which you can edit), and the dropdown list available for the **Metric 1** column of the **Performance overview** widget.   
![The Edit pane, the Widget name box, the Metric 1 dropdown list.](http://docs.aws.amazon.com/connect/latest/adminguide/images/dashboard-metrics-list.png)
**Note**  
In only specific widgets you can select the following real-time queue, routing profile, and agent metrics. You cannot combine these metrics with trailing near real-time metrics or historical metrics.   
Agents online
Agents available
Agents in error
Agents in NPT
Agents staffed
Agents on contact
Agents online
Agents in ACW
Contacts active
Contact availability
Oldest contact
Contacts in queue

## Select custom time thresholds
<a name="select-time-thresholds"></a>

In the widget's **Edit** pane you can select custom time thresholds for metrics such as **Service level**, **Contacts answered in X**, and **Contacts abandoned in X**. To select a custom time threshold, choose **Add custom**, as shown in the following image.

![The Add custom option in the Edit pane for the widget.](http://docs.aws.amazon.com/connect/latest/adminguide/images/dashboard-changing-metrics-4.png)


You can then select and choose which time threshold you want. The limit is between one second and seven days. The following image shows the dialog box for adding custom values for the **Contacts resolved by X** metric.

![The Add custom option for Contacts resolved by X.](http://docs.aws.amazon.com/connect/latest/adminguide/images/dashboard-changing-metrics-5.png)


## Re-order the metrics
<a name="reorder-metrics"></a>

In the widget's **Edit** pane you can re-order the columns for the metrics by selecting the dots next to the metric and moving the metric up or down the Edit pane. 

![Use the icons to re-order the columns of metrics on the chart.](http://docs.aws.amazon.com/connect/latest/adminguide/images/dashboards-reorder-metric.png)


## Re-size columns
<a name="reorder-metrics"></a>

To re-size the columns in the dashboard, select the vertical bars in the column headers and drag left or right to re-size. You can also re-size the grouping column. The following image shows a vertical bar on a dashboard.

![An example of the vertical bar you use to resize a column.](http://docs.aws.amazon.com/connect/latest/adminguide/images/dashboard-resize-column.png)


## Add comparisons to the Trailing performance widgets
<a name="add-comparisons"></a>

In the widget's **Edit** pane you can choose to show the comparisons in your Trailing performance widgets by choosing the **Show comparison** option. This allows you to see how your performance compares to the previous time range. 

![The Show comparison option in the Edit pane, the Prior information on the chart.](http://docs.aws.amazon.com/connect/latest/adminguide/images/dashboard-add-comparisons.png)


## Configure groupings
<a name="configure-groupings"></a>

In the widget's **Edit** pane you can configure the groupings for tables. You can add up to three groupings. 

**Note**  
Groupings are available dynamically based on the metrics selected in the widgets to avoid incompatible metric/grouping combinations.
Groupings change the metrics that are available within the widgets.

The following image shows two groupings for the Contact categories widget in the **Edit** pane.

![An example of groupings in the Edit pane for the Contact categories widget.](http://docs.aws.amazon.com/connect/latest/adminguide/images/dashboard-groupings.png)


## Configure filters
<a name="configure-filters"></a>

In the widget you can select filters that apply to only to the widget you're on. These filters are dynamically included based on the metrics selected. 

The widget-level filters override any page-level filters.

The following image shows filters for the **Trailing agent performance** metrics.

![An example of filters you can add for a widget.](http://docs.aws.amazon.com/connect/latest/adminguide/images/dashboards-configurable-filters.png)


With the **Routing step** and **Proficiency** filters, you can filter metrics by proficiency. To build either filter, you add one or more groups of conditions and choose how each group is matched.

Within a group, choose **Match All** to include results that match all conditions. Choose **Match Any** to include results that match at least one condition. To add a condition, choose **Add condition**. To add another group, choose **Add group**. Groups are always combined using **AND**, so results must match all of the groups you add. You can add up to 20 conditions in total across all groups.

For example, set the first group to **Match Any** for Language: English or Language: Spanish, and set a second group for Skill: Finance. This returns metrics for queues whose routing step matches English or Spanish and requires the Finance skill.

### Routing step
<a name="configure-filters-routing-step"></a>

The Routing step filter is available on Current queue performance and trailing widgets. Each condition consists of a proficiency **key** and **value**, and matches the proficiency criteria used in routing steps.

![The Routing step filter showing two groups with proficiency key and value conditions.](http://docs.aws.amazon.com/connect/latest/adminguide/images/routing-step-filter-key-value.png)


### Proficiency
<a name="configure-filters-proficiency"></a>

The Proficiency filter is available on Current agent performance widgets. In addition to a proficiency key and value, each condition includes an optional **Operator** and **Level** that you can use to filter on an agent's proficiency level.

For example, you can filter for agents who have the Skill: Finance proficiency at a level greater than or equal to 3. If you leave the operator and level blank, the condition matches all agents who have that proficiency, regardless of level.

![The Proficiency filter showing a condition with Skill: Finance, operator greater than or equal to, and level 3.](http://docs.aws.amazon.com/connect/latest/adminguide/images/proficiency-filter-key-value-operator.png)


## Filter by queue type
<a name="filter-by-queue-type"></a>

You can filter dashboard widgets by agent queues to view performance data for specific agents or groups of agents organized by hierarchy. In Connect Customer, there are two types of queues:
+ **Standard queue** – Queues that route contacts to available agents. Examples include support queues, sales queues, or general inquiry queues.
+ **Agent queue** – Personal queues that route contacts directly to individual agents.

**Note**  
The **Agent queue** filter is different from the **Agent** filter available in the standard filter dropdown. The Agent filter shows metrics for contacts that specific agents handled, regardless of which queue routed the contact. The Agent queue filter shows metrics for contacts that agent queues (personal queues) routed, filtering by queue type rather than by who handled the contact.

### Filter Agent queue metrics by individual agents
<a name="filter-by-individual-agents"></a>

The following image shows the agent search dropdown in Agent queue mode.

![Screenshot of the agent queue filter panel in Agent queue mode, showing the agent search dropdown where you can search for and choose individual agents.](http://docs.aws.amazon.com/connect/latest/adminguide/images/agent-queue-filter-agent-search.png)


1. On a widget, choose the Queue filter chip (or add a Queue filter if one doesn't exist).

1. Choose **Agent queue** from the segmented control at the top of the filter panel.

1. From the dropdown, choose **Agent**.

1. Search for and choose one or more agents.

1. Choose **Apply**.

The filter chip updates to show your selection, as shown in the following image.

![Screenshot of an agent queue filter chip displaying a selected agent, showing the label Agent queue: Agent: John Doe.](http://docs.aws.amazon.com/connect/latest/adminguide/images/agent-queue-filter-chip-agent.png)


When no specific agents are selected, the chip indicates that metrics include all agent queues, as shown in the following image.

![Screenshot of an agent queue filter chip displaying Agent queue (All), indicating that no specific agents are selected and metrics include all agent queues.](http://docs.aws.amazon.com/connect/latest/adminguide/images/agent-queue-filter-chip-all.png)


### Filter Agent queue metrics by agent hierarchy (real-time contact widgets only)
<a name="filter-by-agent-hierarchy"></a>

The following image shows the Agent and Agent hierarchy options.

![Screenshot of the agent queue filter panel showing the Agent and Agent hierarchy dropdown options for filtering by agent queue mode.](http://docs.aws.amazon.com/connect/latest/adminguide/images/agent-queue-filter-hierarchy.png)


1. On a widget, choose the Queue filter chip.

1. Choose **Agent queue** from the segmented control.

1. From the dropdown, choose **Agent hierarchy**. (You can also choose **Agent** to filter by individual agents instead.)

1. Choose values at each hierarchy level to drill down into your organization structure (for example, by division, department, or team).

1. Choose **Apply**.

The filter chip updates to show the deepest hierarchy level selected, as shown in the following image.

![Screenshot of an agent queue filter chip displaying the agent hierarchy selection, showing the label Agent queue: Agent hierarchy: Canada (Level 1).](http://docs.aws.amazon.com/connect/latest/adminguide/images/agent-queue-filter-chip-hierarchy.png)


### Things to know
<a name="agent-queue-filter-things-to-know"></a>
+ When a widget is filtered for agent queues, table rows don't support the one-click drilldown feature.
+ The filter count badge on the widget counts the entire agent queue filter as a single filter, regardless of how many hierarchies are selected.
+ Historical widgets don't support agent hierarchy filtering when filtered for agent queues because they already support agent hierarchy filtering in the standard filters.

## Modify thresholds for summary widgets and tables
<a name="dashboard-thresholds"></a>

You can add color coded thresholds to summary widgets and tables by choosing the **Modify thresholds** option on the widget.

![The Modify threshold menu option.](http://docs.aws.amazon.com/connect/latest/adminguide/images/dashboard-thresholds-1.png)


You can add up to three thresholds per metric (red, yellow, green). You can define the thresholds that cause the metrics to change colors. Thresholds are evaluated in the order they are applied, which means that if you have overlapping thresholds, the first one that triggers, will color the respective metric. This means if you want to create a red/yellow/green configuration for greater than 90% green, between 90%-70% yellow, and less than 70% yellow, you should create three conditions in the following order:

1. Greater than or equal to 90% = Green

1. Greater than or equal to 70% = Yellow 

1. Less than 70% = Red

![The Modify threshold dialog box.](http://docs.aws.amazon.com/connect/latest/adminguide/images/dashboard-thresholds-2.png)


## Add or remove widgets on a dashboard
<a name="dashboard-add-widgets"></a>

You add widgets to a dashboard by choosing from a list of pre-configured widgets that is based on the dashboard you are using. You can have up to 10 widgets on each dashboard.

**To add a widget**

1. On the dashboard page, choose **Add widget**, as shown in the following image.   
![The Add widget button on the dashboards page.](http://docs.aws.amazon.com/connect/latest/adminguide/images/dashboard-add-widget.png)

1. On the **Add widget** page, select a widget from the list of pre-configured widgets based on the dashboard you are using. The widget is added to the bottom of the dashboard.

   The following example of an **Add widget** page shows five Contact widgets that you can add.  
![Five Contact widgets on the Add widget page.](http://docs.aws.amazon.com/connect/latest/adminguide/images/dashboards-widget-choose.png)

When you add a custom widget to the dashboard, you can apply both a widget-level filter and a page-level filter. 

The widget-level filters override any page-level filters. For example, you have two queues:
+ Queue1 is filtered at the page level.
+ Queue2 is filtered at the widget level.

In this example, the widget would filter by Queue 2 and other widgets on the dashboard would filter by Queue 1 at page level.

To remove a widget from your dashboard, choose the Actions icon and then choose **Remove**, as shown in the following image. 

![The Actions icon, the Remove option.](http://docs.aws.amazon.com/connect/latest/adminguide/images/dashboard-remove-widget.png)


## Move and resize widgets
<a name="widgets-move-charts"></a>

You can move charts around by choosing and holding the move icon with your mouse and then moving the widget. You can re-size widgets by choosing and dragging the resize icon with your mouse. These two controls are shown in the following image.

![The controls to move the widget around the page or resize it.](http://docs.aws.amazon.com/connect/latest/adminguide/images/conversational-analytics-dashboards-contact-categories-actions-view2.png)


## Create custom dashboards
<a name="dashboard-create-custom"></a>

To create a custom dashboard, on the **Dashboards** tab choose **Create custom**, as shown in the following image. 

![The Create custom button on the Saved dashboards page.](http://docs.aws.amazon.com/connect/latest/adminguide/images/dashboard-custom.png)


A new custom dashboard opens. Use the **Add widget** option to customize the dashboard. 

## Create custom calculations of service level metrics
<a name="dashboard-custom-sl"></a>

You can create custom calculations of service level metrics to measure the percentage of contacts handled within your specified time threshold. 

Complete the following steps to create a custom calculation.

1. Log in to Connect Customer admin website using an Admin account, or an account that has the following permissions in its security profile: 
   + **Analytics and Optimization - Access metrics** - Access permission or the **Dashboard - Access** permission.
   + **Analytics and Optimization - Custom metrics**: These permission enables users to view, create and manage custom metrics.

1. From any [dashboard widget](#dashboard-changing-metrics), select the **Actions** icon and then choose **Edit**.

1. In the metric selection dropdown, under **Custom metrics**, choose **Add custom service level calculation**, as shown in the following image.  
![The Add custom service level calculation option.](http://docs.aws.amazon.com/connect/latest/adminguide/images/dashboard-custom-sl-metrics.png)

1. In the **Add custom service level calculation** form, configure the following settings:
   + **Metric name**:- Enter a unique name (maximum 128 characters)
   + **Description (optional)**: Provide details about the metric's purpose (maximum 500 characters)
   + **Target time**: Specify the service level threshold.
     + **Length**: Enter a value between 1 second and 7 days
     + **Unit**: Select seconds, minutes, hours, or days
   + **Excluded contact outcomes**: Choose which types of contacts to exclude from the denominator:
     + **Contacts transferred**
     + **Contacts resulted in callbacks**
     + **Contacts abandoned in X seconds/minutes/hours/days**

1. The service level calculation preview updates automatically as you configure these settings.   
![The Add a custom service level definition page.](http://docs.aws.amazon.com/connect/latest/adminguide/images/dashboards-create-custom-sl-calc.png)

   The preview shows:
   + The calculation formula.
   + A plain language explanation of what the metric measures.
   + The percentage of contacts answered within your target time, excluding any contact types you specified.

### Limitations
<a name="limitations-custom-sl"></a>
+ You can add up to 10 custom metrics to a widget.

### Use custom service level metrics in dashboards
<a name="use-dashboard-custom-sl"></a>

After creating a custom service level metric, you can add it to any dashboard widget. Complete the following procedure. 

1. From any [dashboard widget](#dashboard-changing-metrics), select the **Actions** icon, and then choose **Edit**.

1. In the metric selection dropdown, locate your custom metric under the **Custom metrics** category.

1. Select your custom metric to add it to the widget.

1. Configure any additional widget settings like time range, comparisons, or filters.

1. Choose **Save** to apply your changes.