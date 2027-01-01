# First look

Made by `docs/make_ai_files.py`. Do not edit.

These show what a dataset holds.

In the examples, `orders` has one row per order, `viz` is a `Visualizer`.

## Explore

`explore` looks at the columns of a DataFrame and draws the charts that suit them: missing values,
distributions, common categories, top words and correlations. It also points out the strongest
correlation and the biggest difference between groups.

```python
charts = viz.explore(orders)

charts.show()                      # Every chart. In a notebook, `charts` is enough
charts['histograms']               # One of the figures
charts.skipped                     # Columns without a chart, and why
charts.write_html('report.html')   # All charts as one page
```

Columns that look like IDs, dates and columns with a single value get no chart of their own. For
millions of rows, pass a sample such as `orders.sample(100_000)` to keep the charts light.

explore() lists every option.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to explore, one row per observation
- `footer` (str, default `None`): Text to show at bottom of every plot
- `max_bar_charts` (int, default `8`): Number of category columns to show

## plot_missing_values: missing values

Shows the share of missing values per column, with the most incomplete one at the top. Columns without
any are left out. Empty text does not count as missing, because pandas does not treat it that way.

**Data:** Any table. All columns are checked.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to check
- `title` (str, default `'Which columns have missing values?'`): Main title of plot
- `subtitle` (str, default `None`): Subtitle shown below main title. If None, counts the columns with missing values
- `footer` (str, default `None`): Text to show at bottom of plot
- `top_n` (int, default `None`): Number of columns to show. If None, shows all

```python
incomplete = orders.copy()
for column, share in {'discount': 0.35, 'ship_mode': 0.12, 'profit': 0.04}.items():
    incomplete.loc[rng.random(n) < share, column] = np.nan
fig = viz.plot_missing_values(incomplete, title='How complete are the orders?')
```

## plot_histograms: histograms

Shows the shape of several number columns at once. Pick columns with `specific_cols`, and mark the
averages with `show_mean` and `show_median`.

**Data:** One row per observation, in columns of numbers.

**Parameters:**

- `df` (pandas.DataFrame, required): Input dataframe containing the data to plot
- `specific_cols` (list, default `[]`): Columns to plot. If not given, plots all numerical columns
- `num_cols` (int, default `1`): Number of columns in the subplot grid
- `title` (str, default `'How distributed the numerical values are?'`): Main title of the plot
- `subtitle` (str, default `'Histogram of each column with numerical data type'`): Subtitle of the plot
- `footer` (str, default `None`): Text to show at bottom of plot
- `show_mean` (bool, default `False`): Whether to show mean line on histograms
- `show_median` (bool, default `False`): Whether to show median line on histograms

```python
fig = viz.plot_histograms(
    orders, specific_cols=['days_to_ship', 'quantity', 'discount', 'hour'], num_cols=2,
    title='How are the order details distributed?', subtitle='Solid line: mean', show_mean=True,
)
```
