# Patterns and relationships

Made by `docs/make_ai_files.py`. Do not edit.

These charts show when things happen, and which values move together.

In the examples, `orders` has one row per order, `viz` is a `Visualizer`.

## plot_stream: stream

Shows how categories rise and fall over time. Read the overall flow from the shape, and hover for exact
values. `freq` sets the period: `'MS'` is a month and `'W'` a week.

**Data:** One row per observation, with a real date column. Convert text with `pd.to_datetime`. Rows are added up per period for you.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot
- `date_col` (str, required): Column name for dates
- `category_col` (str, required): Column name for categories, one layer each
- `value_col` (str, required): Column name for values to sum per period and category
- `title` (str, default `'How do the categories change over time?'`): Main title of plot
- `subtitle` (str, default `'Layer thickness is the value of each category'`): Subtitle shown below main title
- `footer` (str, default `None`): Text to show at bottom of plot
- `freq` (str, default `'MS'`): Pandas frequency of the periods

```python
fig = viz.plot_stream(
    orders, date_col='order_date', category_col='category', value_col='sales',
    title='When do we sell the most?', subtitle='Monthly sales by category',
)
```

## plot_heatmap_with_totals: heatmap with totals

Shows where values are concentrated, with the totals of each column and row along the sides. Without
`value_col`, it counts rows.

**Data:** One row per observation, with two categories. Rows are counted for you.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot
- `x_col` (str, required): Column name for categories on x-axis
- `y_col` (str, required): Column name for categories on y-axis
- `value_col` (str, default `None`): Column name for values to sum per cell. If None, counts rows
- `title` (str, default `'Where are the values concentrated?'`): Main title of plot
- `subtitle` (str, default `'Heatmap with row and column totals'`): Subtitle shown below main title
- `footer` (str, default `None`): Text to show at bottom of plot
- `x_order` (list, default `None`): Categories to show, in order, such as the days of the week. If None, shows all, sorted
- `y_order` (list, default `None`): Categories to show, in order, such as the days of the week. If None, shows all, sorted
- `colorscale` (str or list, default `'Viridis'`): Colorscale of the cells. A sequential one suits totals, so this does not default to the diverging colorscale of the Visualizer

```python
fig = viz.plot_heatmap_with_totals(
    orders, x_col='hour', y_col='weekday', y_order=['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
    title='When do orders come in?', subtitle='Number of orders by weekday and hour',
)
```

## plot_correlation_map: correlation map

Shows how every pair of number columns moves together, from -1 to 1. Each pair appears once. Colors
always cover the full range, so you can compare one map with another.

**Data:** One row per observation, in columns of numbers. Other columns are left out.

**Parameters:**

- `df` (pandas.DataFrame, required): Input dataframe containing the numerical columns to correlate
- `title` (str, default `'How correlated the numerical values are?'`): Main title for the plot
- `subtitle` (str, default `'Correlation matrix of columns with numerical data type'`): Subtitle to display below main title
- `footer` (str, default `None`): Text to show at bottom of plot

```python
numbers = orders[['price', 'quantity', 'discount', 'sales', 'profit', 'days_to_ship']]
fig = viz.plot_correlation_map(numbers, title='What moves together?')
```

## plot_correlation_with_target: correlation with a target

Shows the same for one column you care about. Change the colors with `positive_color`, which also
covers zero, and `negative_color`.

A correlation tells that two values move together, not that one causes the other.

**Data:** One row per observation, in columns of numbers. One of them is the target.

**Parameters:**

- `df` (pandas.DataFrame, required): Input dataframe containing numerical columns to analyze
- `target_column` (str, required): Name of the column to compare other features against
- `title` (str, default `'How correlated the features are with the target?'`): Main title for the plot
- `subtitle` (str, default `'Correlation coefficient of each feature'`): Subtitle to display below main title
- `footer` (str, default `None`): Text to show at bottom of plot
- `positive_color` (str, default `'#2E75B6'`): Bar color for positive and zero correlations. New in version 1.4.0
- `negative_color` (str, default `'#FF9999'`): Bar color for negative correlations. New in version 1.4.0

```python
numbers = orders[['price', 'quantity', 'discount', 'sales', 'profit', 'days_to_ship']]
fig = viz.plot_correlation_with_target(numbers, target_column='profit', title='What goes along with profit?')
```
