# Parts of a whole

Made by `docs/make_ai_files.py`. Do not edit.

These charts show what a total is made of.

In the examples, `orders` has one row per order, `viz` is a `Visualizer`.

## plot_waffle: waffle

Shows the share of each category, where one square is 1%. Best with five categories or fewer. Without
`y_col`, it counts rows.

**Data:** One row per observation or per category. Rows of the same category are added up for you.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot
- `x_col` (str, required): Column name for categories
- `y_col` (str, default `None`): Column name for values to sum per category. If None, counts rows
- `title` (str, default `'What share does each category have?'`): Main title of plot
- `subtitle` (str, default `'One square is 1% of the total'`): Subtitle shown below main title
- `footer` (str, default `None`): Text to show at bottom of plot
- `num_cols` (int, default `None`): Number of waffles per row. If None, uses up to 5

```python
fig = viz.plot_waffle(orders, x_col='category', y_col='sales', title='Where do sales come from?')
```

## plot_sunburst: sunburst

Shows a hierarchy as rings, from the center outwards. In the interactive version, click a wedge to zoom
in.

**Data:** One row per observation, with one column per level. Rows are added up for you.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot
- `path_cols` (list of str, required): Column names of the hierarchy, from the center outwards
- `value_col` (str, default `None`): Column name for values to sum per wedge. If None, counts rows
- `title` (str, default `'What is each level made of?'`): Main title of plot
- `subtitle` (str, default `'Share of parent, from the center outwards'`): Subtitle shown below main title
- `footer` (str, default `None`): Text to show at bottom of plot

```python
fig = viz.plot_sunburst(
    orders, path_cols=['category', 'sub_category'], value_col='sales', title='What is each category made of?',
)
```

## plot_treemap_bar: treemap bar

Shows the total per bar, the share of each category and the mix inside it, all in one chart.

**Data:** One row per observation, with a column each for the bar, the category and the tile. Rows are added up for you.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot
- `bar_col` (str, required): Column name for the bars, such as a year
- `category_col` (str, required): Column name for the stacked categories
- `tile_col` (str, required): Column name for the tiles inside each category
- `value_col` (str, required): Column name for values to sum per tile
- `title` (str, default `'How do the totals break down?'`): Main title of plot
- `subtitle` (str, default `'Bar length is the total, tiles show what it is made of'`): Subtitle shown below main title
- `footer` (str, default `None`): Text to show at bottom of plot
- `order` (list, default `None`): Bars to show, in order from the top. If None, shows all, sorted

```python
fig = viz.plot_treemap_bar(
    orders, bar_col='year', category_col='category', tile_col='sub_category', value_col='sales',
    title='How did sales and their mix change?',
)
```
