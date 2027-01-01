# Exploralytics

[![PyPI](https://img.shields.io/pypi/v/exploralytics.svg)](https://pypi.org/project/exploralytics/)
[![Tests](https://github.com/JpCurada/exploralytics/actions/workflows/tests.yml/badge.svg)](https://github.com/JpCurada/exploralytics/actions/workflows/tests.yml)
[![Documentation](https://readthedocs.org/projects/exploralytics/badge/?version=latest)](https://exploralytics.readthedocs.io/en/latest/)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/JpCurada/exploralytics/blob/main/examples/tour.ipynb)

**22 ready-made charts for exploring data, each from one method call.** Pass a pandas DataFrame, get an interactive Plotly figure with sorting, labels and layout already done.

```bash
pip install exploralytics
```

**[Try every chart in your browser](https://colab.research.google.com/github/JpCurada/exploralytics/blob/main/examples/tour.ipynb)**, with nothing to install.

<table>
  <tr>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/treemap_bar.png" alt="Treemap bar chart"><br><b>Treemap bar</b><br><code>plot_treemap_bar</code></td>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/dumbbell.png" alt="Dumbbell chart"><br><b>Dumbbell</b><br><code>plot_dumbbell</code></td>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/stream.png" alt="Stream chart"><br><b>Stream</b><br><code>plot_stream</code></td>
  </tr>
  <tr>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/raincloud.png" alt="Raincloud chart"><br><b>Raincloud</b><br><code>plot_raincloud</code></td>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/tornado.png" alt="Tornado chart"><br><b>Tornado</b><br><code>plot_tornado</code></td>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/scatter_density.png" alt="Scatter with density chart"><br><b>Scatter with density</b><br><code>plot_scatter_density</code></td>
  </tr>
  <tr>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/split_violin.png" alt="Split violin chart"><br><b>Split violin</b><br><code>plot_split_violin</code></td>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/sunburst.png" alt="Sunburst chart"><br><b>Sunburst</b><br><code>plot_sunburst</code></td>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/heatmap_with_totals.png" alt="Heatmap with totals chart"><br><b>Heatmap with totals</b><br><code>plot_heatmap_with_totals</code></td>
  </tr>
  <tr>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/waffle.png" alt="Waffle chart"><br><b>Waffle</b><br><code>plot_waffle</code></td>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/hbar.png" alt="Horizontal bars chart"><br><b>Horizontal bars</b><br><code>plot_hbar</code></td>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/dot.png" alt="Dot plot chart"><br><b>Dot plot</b><br><code>plot_dot</code></td>
  </tr>
  <tr>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/histograms.png" alt="Histograms chart"><br><b>Histograms</b><br><code>plot_histograms</code></td>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/correlation_map.png" alt="Correlation map chart"><br><b>Correlation map</b><br><code>plot_correlation_map</code></td>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/correlation_with_target.png" alt="Correlation with a target chart"><br><b>Correlation with a target</b><br><code>plot_correlation_with_target</code></td>
  </tr>
  <tr>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/missing_values.png" alt="Missing values chart"><br><b>Missing values</b><br><code>plot_missing_values</code></td>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/top_words.png" alt="Top words chart"><br><b>Top words</b><br><code>plot_top_words</code></td>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/word_comparison.png" alt="Word comparison chart"><br><b>Word comparison</b><br><code>plot_word_comparison</code></td>
  </tr>
  <tr>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/word_pairs.png" alt="Word pairs chart"><br><b>Word pairs</b><br><code>plot_word_pairs</code></td>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/word_spread.png" alt="Word spread chart"><br><b>Word spread</b><br><code>plot_word_spread</code></td>
    <td align="center" width="33%"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/embeddings.png" alt="Embeddings chart"><br><b>Embeddings</b><br><code>plot_embeddings</code></td>
  </tr>
</table>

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

`plot_word_cloud` draws a word cloud where place and color mean something. Words that are used together form an island:

<p align="center"><img src="https://raw.githubusercontent.com/JpCurada/exploralytics/main/docs/images/word_cloud.png" alt="Word cloud with one island per theme" width="80%"></p>

Have embeddings from a model or an API? `plot_embeddings(df, vectors, text_col='review')` maps them, so that similar rows are close together.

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

All charts take a `title`, a `subtitle` and an optional `footer`, such as the data source. See the [documentation](https://exploralytics.readthedocs.io/en/latest/) for the options of each chart.

## Requirements

- Python 3.9 or newer
- pandas >= 1.3.0
- plotly >= 5.23.0
- numpy >= 1.20.0

## Contributing

Contributions are welcome, including your first one. [CONTRIBUTING.md](https://github.com/JpCurada/exploralytics/blob/main/CONTRIBUTING.md) explains the setup and how to add a chart. Good places to start:

- Look for issues labeled [good first issue](https://github.com/JpCurada/exploralytics/labels/good%20first%20issue)
- [Request a chart or report a bug](https://github.com/JpCurada/exploralytics/issues/new/choose)

If Exploralytics saves you time, a star helps others find it.

## Credits

Created and maintained by [John Paul Curada](https://www.linkedin.com/in/jpcurada/). Ten of the charts were inspired by an article by Shelby Temple on unusual charts. The text charts take ideas from articles by Lan Chu (*Beyond Words: Unleashing the Power of Text Visualization*) and Petr Korab (*Text Network Analysis: Generate Beautiful Network Visualisations*).

Released under the [BSD 3-Clause License](https://github.com/JpCurada/exploralytics/blob/main/LICENSE).
