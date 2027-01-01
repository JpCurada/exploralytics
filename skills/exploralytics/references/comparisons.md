# Comparisons

Made by `docs/make_ai_files.py`. Do not edit.

These charts rank categories or compare two values of each.

In the examples, `orders` has one row per order, `viz` is a `Visualizer`.

## plot_hbar: horizontal bars

Ranks categories. Without `y_col`, it counts rows. Highlight the highest and lowest bars with
`highlight_top_n` and `highlight_low_n`, and mark the average with `add_hline`.

**Data:** One row per category, with its total. If you have one row per sale, add them up first, as the code does. To count rows, skip this and leave out `y_col`.

**Parameters:**

- `df` (pandas.DataFrame, required): The data to plot
- `x_col` (str, required): Name of column to show on y-axis of plot
- `y_col` (str, default `None`): Name of column for bar lengths, with one row per category. If None, counts the rows of x_col
- `title` (str, default `'How distributed are the categories?'`): Main title of plot
- `subtitle` (str, default `'Horizontal bar plot of categories'`): Subtitle shown below main title
- `footer` (str, default `None`): Text to show at bottom of plot
- `add_hline` (bool, default `False`): Whether to add mean line
- `top_n` (int, default `None`): Number of bars to show. If None, shows all
- `highlight_top_n` (tuple, default `None`): Tuple of (n, hex color code) to highlight top n bars
- `highlight_low_n` (tuple, default `None`): Tuple of (n, hex color code) to highlight bottom n bars

```python
by_product = orders.groupby('sub_category', as_index=False)['sales'].sum()
fig = viz.plot_hbar(
    by_product, x_col='sub_category', y_col='sales', add_hline=True,
    highlight_top_n=(3, '#2E75B6'), highlight_low_n=(2, '#FF9999'),
    title='Which products sell the most?', subtitle='Dashed line: average',
)
```

## plot_dot: dot plot

A lighter alternative to bars. Draw a reference line, such as a target, with
`add_hline_at=('Target', 500)`.

**Data:** One row per category, with its value. Summarize first if a category has many rows, as the code does.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot
- `x_col` (str, required): Column name for categories on x-axis
- `y_col` (str, required): Column name for values shown as dot heights
- `title` (str, default `'How are the categories distributed?'`): Main title of plot
- `subtitle` (str, default `'Dot plot of categories'`): Subtitle shown below main title
- `footer` (str, default `None`): Text to show at bottom of plot
- `add_hline_at` (tuple[str, float], default `None`): Reference line (label, value) to add
- `top_n` (int, default `None`): Number of dots to show, ordered by value
- `highlight_top_n` (tuple[int, str], default `None`): (number, color) for highlighting highest values
- `highlight_low_n` (tuple[int, str], default `None`): (number, color) for highlighting lowest values

```python
average_order = orders.groupby('sub_category', as_index=False)['sales'].mean()
fig = viz.plot_dot(
    average_order, x_col='sub_category', y_col='sales', add_hline_at=('Goal', 2000),
    highlight_top_n=(1, '#2E75B6'),
    title='Which orders are worth the most?', subtitle='Average sales per order',
)
```

## plot_dumbbell: dumbbell

Compares two moments or values per category, such as before and after, or 2022 and 2024. The biggest
increase is at the top. `top_n` keeps the categories that changed the most, up or down.

**Data:** One row per category, with the start and the end in columns of their own. If the years are in rows, turn them into columns with `pivot_table`, as the code does.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot, one row per category
- `x_col` (str, required): Column name for categories, shown on y-axis of plot
- `start_col` (str, required): Column name for the start values, also used in the legend
- `end_col` (str, required): Column name for the end values, also used in the legend
- `title` (str, default `'What changed the most?'`): Main title of plot
- `subtitle` (str, default `'Change per category, biggest increase at the top'`): Subtitle shown below main title
- `footer` (str, default `None`): Text to show at bottom of plot
- `increase_color` (str, default `'#2A9D8F'`): Color of the line where the value grew
- `decrease_color` (str, default `'#E76F51'`): Color of the line where the value fell
- `top_n` (int, default `None`): Keep only the n categories whose value changed the most, up or down. If None, every category is drawn. New in version 1.4.0

```python
by_year = orders.pivot_table(index='sub_category', columns='year', values='sales', aggfunc='sum')
by_year.columns = by_year.columns.astype(str)
fig = viz.plot_dumbbell(
    by_year.reset_index(), x_col='sub_category', start_col='2022', end_col='2024',
    title='Which products grew?', subtitle='Yearly sales',
)
```

## plot_tornado: tornado

Shows how far each driver moves an outcome from its baseline, with the biggest swing at the top. Use it
to find the assumption that matters most. `top_n` keeps the drivers with the biggest swing.

**Data:** One row per driver, with the outcome when it is low and when it is high.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot, one row per driver
- `x_col` (str, required): Column name for drivers, shown on y-axis of plot
- `low_col` (str, required): Column name for the outcome when the driver is low
- `high_col` (str, required): Column name for the outcome when the driver is high
- `baseline` (float, required): Outcome when no driver changes
- `title` (str, default `'Which driver matters the most?'`): Main title of plot
- `subtitle` (str, default `'Outcome when each driver is low or high, one at a time'`): Subtitle shown below main title
- `footer` (str, default `None`): Text to show at bottom of plot
- `top_n` (int, default `None`): Keep only the n drivers with the biggest swing. If None, every driver is drawn. New in version 1.4.0

```python
def profit(volume=6000, price=150, unit_cost=95, shipping=12, fixed_cost=90000):
    return volume * (price - unit_cost - shipping) - fixed_cost

inputs = {'volume': 6000, 'price': 150, 'unit_cost': 95, 'shipping': 12, 'fixed_cost': 90000}
sensitivity = pd.DataFrame([
    {'driver': name, '20% lower': profit(**{name: value * 0.8}), '20% higher': profit(**{name: value * 1.2})}
    for name, value in inputs.items()
])
fig = viz.plot_tornado(
    sensitivity, x_col='driver', low_col='20% lower', high_col='20% higher', baseline=profit(),
    title='What should we worry about first?', subtitle='Profit when one input changes',
)
```
