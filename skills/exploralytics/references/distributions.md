# Distributions

Made by `docs/make_ai_files.py`. Do not edit.

These charts show how values are spread, which an average hides.

In the examples, `orders` has one row per order, `viz` is a `Visualizer`.

## plot_raincloud: raincloud

Shows the shape, a box plot and every data point of each category. Use it when you want to see the
raw data too. With thousands of rows, pass a sample.

**Data:** One row per observation, with a category and a number. Do not average first.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot, one row per observation
- `x_col` (str, required): Column name for categories, shown on y-axis of plot
- `y_col` (str, required): Column name for the numerical values, shown on x-axis of plot
- `title` (str, default `'How are the values distributed?'`): Main title of plot
- `subtitle` (str, default `'Shape, box plot and every data point'`): Subtitle shown below main title
- `footer` (str, default `None`): Text to show at bottom of plot
- `order` (list, default `None`): Categories to show, in order from the top. If None, shows all, sorted

```python
fig = viz.plot_raincloud(
    orders.sample(900, random_state=1), x_col='ship_mode', y_col='days_to_ship',
    order=['Same Day', 'First Class', 'Standard'],
    title='How long does shipping take?', subtitle='Days to ship, 900 random orders',
)
```

## plot_split_violin: split violin

Puts the distributions of two groups back to back, for each category. It needs exactly two groups.
Curves are smoothed estimates, so treat groups with few rows with care.

**Data:** One row per observation, with a category, a number, and a column with exactly two groups.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot, one row per observation
- `x_col` (str, required): Column name for categories on x-axis
- `y_col` (str, required): Column name for the numerical values
- `split_col` (str, required): Column name with exactly two groups
- `title` (str, default `'How do the two groups compare?'`): Main title of plot
- `subtitle` (str, default `'Distribution of each category, split by group'`): Subtitle shown below main title
- `footer` (str, default `None`): Text to show at bottom of plot
- `order` (list, default `None`): Categories to show, in order. If None, shows all, sorted

```python
fig = viz.plot_split_violin(
    orders, x_col='ship_mode', y_col='days_to_ship', split_col='segment',
    order=['Same Day', 'First Class', 'Standard'],
    title='Who gets orders faster?', subtitle='Days to ship, by segment',
)
```

## plot_scatter_density: scatter with density

Puts the points over hexagons that are darker where more points are. Use it for two number columns with
too many points to tell apart. The picture depends on the size of the hexagons, so compare a few values
of `num_hexes`.

**Data:** One row per point, with two columns of numbers.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot, one row per point
- `x_col` (str, required): Column name for values on x-axis
- `y_col` (str, required): Column name for values on y-axis
- `title` (str, default `'Where do the points concentrate?'`): Main title of plot
- `subtitle` (str, default `'Every point, over the number of points per hexagon'`): Subtitle shown below main title
- `footer` (str, default `None`): Text to show at bottom of plot
- `num_hexes` (int, default `40`): Number of hexagons across the plot
- `point_size` (int, default `3`): Size of the points in pixels
- `point_opacity` (float, default `0.05`): Opacity of the points. Raise it for smaller data, lower it if the points hide the hexagons

```python
fig = viz.plot_scatter_density(
    orders[orders['sales'] < 1500], x_col='sales', y_col='profit', num_hexes=35, point_opacity=0.15,
    title='Where do most orders sit?', subtitle='Sales and profit per order, below 1,500 in sales',
)
```
