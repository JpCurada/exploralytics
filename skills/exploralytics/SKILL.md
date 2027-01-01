---
name: exploralytics
description: Read this before writing any code that uses the exploralytics Python library, even if help() is available. Tells which of its 25 Plotly charts answers a question, how to shape the DataFrame and which mistakes give wrong numbers. Use when a request, file or requirement names exploralytics, or asks for a dumbbell, raincloud, tornado, waffle, stream, word cloud or map chart, or a first look at a dataset.
---

# Exploralytics

One class, `Visualizer`, with one `plot_*` method per chart. Each takes a DataFrame and returns a normal Plotly figure.

```python
from exploralytics import Visualizer

viz = Visualizer(width=900, height=520)
fig = viz.plot_dumbbell(df, x_col='product', start_col='2023', end_col='2024', title='Which products grew?')
fig.write_html('growth.html')
```

## Steps

1. **Look at the data:** `df.dtypes`, `df.head()` and the number of rows. Do not guess column names.
2. **Pick the chart** by the question it answers, in the table below. For a dataset nobody knows yet, start with `explore`.
3. **Read the section of that method** in the linked file before you call it. It has the exact parameters, the shape of the data and an example. Do not guess parameters: `plot_hbar` has no `color`, `orientation` or `sort`, for instance.
4. **Shape the data** as that section says.
5. **Draw, save and look.** Save a PNG and open it, as you cannot see an interactive figure. Check that labels are readable and that the chart answers the question.

If a method or parameter is missing, the installed version may be older than this guide. Compare `exploralytics.__version__` with the "New in version" notes, and read `help(Visualizer.plot_hbar)`, which is always right for that version.

## Which chart

| Question | Methods | Details |
| --- | --- | --- |
| What is in this data? | `explore` (several charts at once), `plot_missing_values`, `plot_histograms` | [overview](references/overview.md) |
| How are values spread? | `plot_raincloud` (every point per category), `plot_split_violin` (exactly two groups), `plot_scatter_density` (thousands of points) | [distributions](references/distributions.md) |
| Which is bigger? | `plot_hbar` (ranking), `plot_dot` (ranking with a target line) | [comparisons](references/comparisons.md) |
| What changed, or could change? | `plot_dumbbell` (two dates or values), `plot_tornado` (which assumption matters most) | [comparisons](references/comparisons.md) |
| What is it made of? | `plot_waffle` (up to five categories), `plot_sunburst` (levels), `plot_treemap_bar` (totals and their mix) | [parts](references/parts.md) |
| When, and what goes together? | `plot_stream` (categories over time), `plot_heatmap_with_totals` (two categories), `plot_correlation_map`, `plot_correlation_with_target` | [patterns](references/patterns.md) |
| Where? | `plot_region_map` (rates), `plot_landscape_map` (totals), `plot_bubble_map` (latitude and longitude) | [maps](references/maps.md) |
| What do people say? | `plot_top_words`, `plot_word_comparison` (two groups), `plot_word_pairs`, `plot_word_spread`, `plot_word_cloud`, `plot_embeddings` (your own vectors) | [text](references/text.md) |

Draw one chart per question, and do not copy its traces into `make_subplots`, which loses the layout. If none fits, such as a plain line chart, use Plotly directly and say so.

## Data shapes that go wrong

- **`x_col` is the category**, also in `plot_hbar`, where the bars are horizontal. `y_col` is the number.
- **Not added up for you:** `plot_hbar` with `y_col`, `plot_dot`, `plot_dumbbell`, `plot_tornado` and all maps need one row per category. Use `groupby(..., as_index=False)` first. `plot_hbar` without `y_col` counts rows.
- **Added up for you:** waffle, sunburst, treemap bar, stream and heatmap take one row per observation. Do not summarize first.
- **Years in rows:** for the dumbbell, `pivot_table(index=..., columns='year', values=..., aggfunc='sum')`, then turn the column names into text with `.astype(str)`, and `reset_index()`.
- **Years in columns:** for stream, waffle and treemap bar, use `melt`.
- **Dates and numbers read as text:** use `pd.to_datetime`, and remove commas and currency signs before `pd.to_numeric`.
- **Text columns** need no cleaning. Pass each text whole, one row per person: the charts count rows, so splitting texts changes every percentage. Common English and Filipino words, links and numbers are left out already.
- **Maps** need a GeoJSON from the user or a source such as [geoBoundaries](https://www.geoboundaries.org). Never make up outlines or coordinates.

Errors name the wrong column and the closest match, or what the data needs. Read the message before you try something else.

## Style and output

- All charts take `title`, `subtitle` and `footer`. Write a title that asks or answers the question, and put the data source in `footer` if you know it.
- Set `color`, `width`, `height`, `template`, `texts_font_style` and `title_bold` once, in `Visualizer(...)`. The default size is 1366 by 768.
- Highlight bars and dots with a number and a color: `highlight_top_n=(3, '#2E75B6')`.
- Change anything else on the figure, such as `fig.update_xaxes(title='Sales')`.
- Methods do not show or save anything. In a notebook, end the cell with `fig`. In a script, save it: `fig.show()` opens a browser.
- `fig.write_image('chart.png', scale=2)` needs `kaleido` and Chrome. With Plotly older than 6.1.1, it needs `kaleido==0.2.1`. If you cannot install it, save HTML and tell the user that you have not seen the chart.
- `explore(df)` returns a dictionary of figures. `.skipped` lists the columns without a chart, and `.write_html('report.html')` saves one page.

Tell the user what the chart shows, and what it leaves out, such as rows without a value or categories folded into "Other". A correlation is not a cause.
