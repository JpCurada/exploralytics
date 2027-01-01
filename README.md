# Exploralytics

[![PyPI](https://img.shields.io/pypi/v/exploralytics.svg)](https://pypi.org/project/exploralytics/)
[![Tests](https://github.com/JpCurada/exploralytics/actions/workflows/tests.yml/badge.svg)](https://github.com/JpCurada/exploralytics/actions/workflows/tests.yml)
[![Documentation](https://readthedocs.org/projects/exploralytics/badge/?version=latest)](https://exploralytics.readthedocs.io/en/latest/)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/JpCurada/exploralytics/blob/main/examples/tour.ipynb)

**Ask your data a question, and get a finished chart.** Exploralytics has 25 ready-made charts for pandas DataFrames, each from one method call. Every chart is an interactive Plotly figure with sorting, labels and layout already done.

```bash
pip install exploralytics
```

<table>
  <tr>
    <td align="center" width="33%"><a href="https://exploralytics.readthedocs.io/en/latest/charts/comparisons.html#chart-dumbbell"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/dumbbell.png" alt="Which products grew?"></a><br><b>Which products grew?</b><br><code>plot_dumbbell</code></td>
    <td align="center" width="33%"><a href="https://exploralytics.readthedocs.io/en/latest/charts/patterns.html#chart-stream"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/stream.png" alt="When do we sell the most?"></a><br><b>When do we sell the most?</b><br><code>plot_stream</code></td>
    <td align="center" width="33%"><a href="https://exploralytics.readthedocs.io/en/latest/charts/distributions.html#chart-raincloud"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/raincloud.png" alt="How long does shipping take?"></a><br><b>How long does shipping take?</b><br><code>plot_raincloud</code></td>
  </tr>
  <tr>
    <td align="center" width="33%"><a href="https://exploralytics.readthedocs.io/en/latest/charts/parts.html#chart-treemap_bar"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/treemap_bar.png" alt="How did sales and their mix change?"></a><br><b>How did sales and their mix change?</b><br><code>plot_treemap_bar</code></td>
    <td align="center" width="33%"><a href="https://exploralytics.readthedocs.io/en/latest/charts/comparisons.html#chart-tornado"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/tornado.png" alt="What should we worry about first?"></a><br><b>What should we worry about first?</b><br><code>plot_tornado</code></td>
    <td align="center" width="33%"><a href="https://exploralytics.readthedocs.io/en/latest/charts/text.html#chart-word_cloud"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/word_cloud.png" alt="What do customers talk about?"></a><br><b>What do customers talk about?</b><br><code>plot_word_cloud</code></td>
  </tr>
</table>

**[Read the documentation](https://exploralytics.readthedocs.io/en/latest/)** or **[try every chart in your browser](https://colab.research.google.com/github/JpCurada/exploralytics/blob/main/examples/tour.ipynb)**, with nothing to install.

## Start with one line

Not sure which chart to use? `explore` looks at your columns and picks them for you:

```python
import pandas as pd
from exploralytics import Visualizer

df = pd.read_csv('your_data.csv')
charts = Visualizer().explore(df)
charts                             # In a notebook, shows every chart
charts.write_html('report.html')   # Saves them as one page to share
```

It shows missing values, distributions, common categories, top words and correlations, then points out the strongest correlation and the biggest difference between groups. Columns it leaves out, such as IDs, are listed with the reason. Each chart is a normal figure that you can edit, such as `charts['histograms']`.

## Find a chart by question

| What do you want to know? | Charts |
| --- | --- |
| What is in this data? | [`plot_missing_values`](https://exploralytics.readthedocs.io/en/latest/charts/overview.html#chart-missing_values), [`plot_histograms`](https://exploralytics.readthedocs.io/en/latest/charts/overview.html#chart-histograms) |
| How are the values spread? | [`plot_raincloud`](https://exploralytics.readthedocs.io/en/latest/charts/distributions.html#chart-raincloud), [`plot_split_violin`](https://exploralytics.readthedocs.io/en/latest/charts/distributions.html#chart-split_violin), [`plot_scatter_density`](https://exploralytics.readthedocs.io/en/latest/charts/distributions.html#chart-scatter_density) |
| Which is bigger? | [`plot_hbar`](https://exploralytics.readthedocs.io/en/latest/charts/comparisons.html#chart-hbar), [`plot_dot`](https://exploralytics.readthedocs.io/en/latest/charts/comparisons.html#chart-dot) |
| What changed, or could change? | [`plot_dumbbell`](https://exploralytics.readthedocs.io/en/latest/charts/comparisons.html#chart-dumbbell), [`plot_tornado`](https://exploralytics.readthedocs.io/en/latest/charts/comparisons.html#chart-tornado) |
| What is it made of? | [`plot_waffle`](https://exploralytics.readthedocs.io/en/latest/charts/parts.html#chart-waffle), [`plot_sunburst`](https://exploralytics.readthedocs.io/en/latest/charts/parts.html#chart-sunburst), [`plot_treemap_bar`](https://exploralytics.readthedocs.io/en/latest/charts/parts.html#chart-treemap_bar) |
| When does it happen, and what goes together? | [`plot_stream`](https://exploralytics.readthedocs.io/en/latest/charts/patterns.html#chart-stream), [`plot_heatmap_with_totals`](https://exploralytics.readthedocs.io/en/latest/charts/patterns.html#chart-heatmap_with_totals), [`plot_correlation_map`](https://exploralytics.readthedocs.io/en/latest/charts/patterns.html#chart-correlation_map), [`plot_correlation_with_target`](https://exploralytics.readthedocs.io/en/latest/charts/patterns.html#chart-correlation_with_target) |
| Where does it happen? | [`plot_landscape_map`](https://exploralytics.readthedocs.io/en/latest/charts/maps.html#chart-landscape_map), [`plot_region_map`](https://exploralytics.readthedocs.io/en/latest/charts/maps.html#chart-region_map), [`plot_bubble_map`](https://exploralytics.readthedocs.io/en/latest/charts/maps.html#chart-bubble_map) |
| What are people saying? | [`plot_top_words`](https://exploralytics.readthedocs.io/en/latest/charts/text.html#chart-top_words), [`plot_word_comparison`](https://exploralytics.readthedocs.io/en/latest/charts/text.html#chart-word_comparison), [`plot_word_pairs`](https://exploralytics.readthedocs.io/en/latest/charts/text.html#chart-word_pairs), [`plot_word_spread`](https://exploralytics.readthedocs.io/en/latest/charts/text.html#chart-word_spread), [`plot_word_cloud`](https://exploralytics.readthedocs.io/en/latest/charts/text.html#chart-word_cloud), [`plot_embeddings`](https://exploralytics.readthedocs.io/en/latest/charts/text.html#chart-embeddings) |

[Choose a chart](https://exploralytics.readthedocs.io/en/latest/visualization.html) shows a picture of each. Every chart page has the data it needs, the code and all parameters. If your table has a different shape, see [Prepare your data](https://exploralytics.readthedocs.io/en/latest/data.html).

## Text, in English and Filipino

Reviews, comments and survey answers need no cleaning first. Common English and Filipino words are left out, so Taglish text works too. The word lists were [checked against NLTK and stopwords-iso](https://github.com/JpCurada/exploralytics/blob/main/src/exploralytics/visualize/_stopwords.py):

```python
reviews = pd.DataFrame({'review': [
    'Ang bilis ng delivery, sulit!',
    'Late delivery, hindi sumasagot ang seller',
    'Sulit at mabait ang seller',
]})
Visualizer().plot_top_words(reviews, 'review')   # delivery, seller, sulit
```

Use `ngram=2` for phrases, `plot_word_comparison` to see what two groups say differently, and `plot_word_pairs` for words that are used together. It works best for languages written in the Latin alphabet.

`plot_word_cloud` draws a word cloud where place and color mean something: words that are used together form an island.

Have embeddings from a model or an API? `plot_embeddings(df, vectors, text_col='review')` maps them, so that similar rows are close together.

## Maps of any country

Bring a GeoJSON file, such as one from [geoBoundaries](https://www.geoboundaries.org), and a table with one row per place:

```python
viz = Visualizer(width=760, height=760)
viz.plot_landscape_map(df, 'provinces.geojson', place_col='province', value_col='population')
```

<a href="https://exploralytics.readthedocs.io/en/latest/charts/maps.html#chart-landscape_map"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/landscape_map.png" alt="Map of the Philippines where every province rises with its population. Metro Manila is by far the highest" width="480"></a>

Names that are not on the map are listed with the closest match. `plot_region_map` colors a flat map, and `plot_bubble_map` shows positions.

## Why not just Plotly?

Plotly can draw all of these. Exploralytics saves you from building the less common ones by hand. Take a dumbbell chart:

```python
import pandas as pd
from exploralytics import Visualizer

sales = pd.DataFrame({
    'product': ['Phones', 'Chairs', 'Paper'],
    '2023': [120, 95, 60],
    '2024': [165, 80, 72],
})

viz = Visualizer()
viz.plot_dumbbell(sales, x_col='product', start_col='2023', end_col='2024')
```

<details>
<summary>A similar chart in plain Plotly</summary>

```python
import plotly.graph_objects as go

sales['change'] = sales['2024'] - sales['2023']
sales = sales.sort_values('change', ascending=False)

fig = go.Figure()
for _, row in sales.iterrows():
    fig.add_trace(go.Scatter(
        x=[row['2023'], row['2024']],
        y=[row['product']] * 2,
        mode='lines',
        line=dict(color='#2A9D8F' if row['change'] >= 0 else '#E76F51', width=5),
        showlegend=False,
    ))
for year, color in (('2023', '#7A8FA6'), ('2024', '#94C973')):
    fig.add_trace(go.Scatter(
        x=sales[year], y=sales['product'], mode='markers', marker=dict(size=14, color=color), name=year,
    ))
fig.add_trace(go.Scatter(
    x=sales[['2023', '2024']].max(axis=1), y=sales['product'], mode='text',
    text=[f'   {change:+}' for change in sales['change']], textposition='middle right', showlegend=False,
))
fig.update_layout(template='simple_white', yaxis_autorange='reversed')
```

</details>

Every method returns a normal Plotly figure, so you can keep customizing it with `fig.update_layout(...)`.

## One style for every chart

```python
import plotly.express as px

viz = Visualizer(
    color='#94C973',                       # Main color
    height=768,                            # Size in pixels
    width=1366,
    template='simple_white',               # Any Plotly template
    colorscale=px.colors.diverging.Earth,  # Colors of the correlation map
    texts_font_style='Arial',              # Font of all text
    title_bold=True,
)
```

All charts take a `title`, a `subtitle` and an optional `footer`, such as the data source. [Style and save](https://exploralytics.readthedocs.io/en/latest/customize.html) explains highlights and how to save charts as images.

Exploralytics needs Python 3.9 or newer, pandas 1.3, NumPy 1.20 and Plotly 5.23, or anything newer.

## Use it with an AI assistant

Coding agents such as Claude Code and Codex may not know Exploralytics well. This [skill](https://github.com/JpCurada/exploralytics/tree/main/skills/exploralytics) teaches them which chart answers which question, and the exact parameters. In the folder of your project, run:

```bash
npx skills add JpCurada/exploralytics
```

Then ask as usual, such as "Which products grew the most? Use exploralytics". [Use with AI](https://exploralytics.readthedocs.io/en/latest/ai.html) has the way without `npx`, a text for your `AGENTS.md` or `CLAUDE.md`, and files for other assistants.

## Contributing

Contributions are welcome, including your first one. [CONTRIBUTING.md](https://github.com/JpCurada/exploralytics/blob/main/CONTRIBUTING.md) explains the setup and how to add a chart. Good places to start:

- Look for issues labeled [good first issue](https://github.com/JpCurada/exploralytics/labels/good%20first%20issue)
- [Request a chart or report a bug](https://github.com/JpCurada/exploralytics/issues/new/choose)

If Exploralytics saves you time, a star helps others find it.

## Credits

Created and maintained by [John Paul Curada](https://www.linkedin.com/in/jpcurada/). Ten of the charts were inspired by an article by Shelby Temple on unusual charts. The text charts take ideas from articles by Lan Chu (*Beyond Words: Unleashing the Power of Text Visualization*) and Petr Korab (*Text Network Analysis: Generate Beautiful Network Visualisations*).

The sample map of the Philippines is simplified from [geoBoundaries](https://www.geoboundaries.org) (NAMRIA, PSA, OCHA), under [CC BY 3.0 IGO](https://creativecommons.org/licenses/by/3.0/igo/).

Released under the [BSD 3-Clause License](https://github.com/JpCurada/exploralytics/blob/main/LICENSE).
