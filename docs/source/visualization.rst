Visualization Types
===================

This page details all available visualization types in exploralytics.

Automatic Exploration
---------------------

``explore`` looks at the columns of a dataframe and picks the charts that suit them. In a
notebook, its result shows every chart.

.. code-block:: python

   charts = viz.explore(orders)

   charts['histograms']              # One of the figures
   charts.skipped                    # Columns without a chart, and why
   charts.write_html('report.html')  # All charts as one page

Columns that look like IDs, dates and columns with one distinct value get no chart of
their own. Columns with sentences get a chart of their top words. For millions of rows, pass a sample such as ``orders.sample(100_000)``
to keep the charts light.

Missing Values
--------------

Shows the share of missing values per column, the most incomplete one at the top.

.. code-block:: python

   viz.plot_missing_values(orders)

Histograms
----------

Single Histogram
^^^^^^^^^^^^^^^^

.. code-block:: python

   viz.plot_histograms(
       df,
       specific_cols=['column_name'],
       title='Distribution',
       subtitle='Optional subtitle',
       show_mean=True,
       show_median=True
   )

Multiple Histograms
^^^^^^^^^^^^^^^^^^^

.. code-block:: python

   viz.plot_histograms(
       df,
       specific_cols=['col1', 'col2'],
       num_cols=2,
       show_mean=True
   )

Bar Plots
---------

Basic Bar Plot
^^^^^^^^^^^^^^

.. code-block:: python

   viz.plot_hbar(
       df,
       x_col='category',
       y_col='values'
   )

Highlighted Bar Plot
^^^^^^^^^^^^^^^^^^^^

.. code-block:: python

   viz.plot_hbar(
       df,
       x_col='category',
       y_col='values',
       highlight_top_n=(3, "green"),
       highlight_low_n=(2, "red")
   )

Correlation Analysis
--------------------

Target Correlation
^^^^^^^^^^^^^^^^^^

Use ``positive_color`` for positive and zero correlations (blue by default)
and ``negative_color`` for negative correlations (light red by default).

.. code-block:: python

   viz.plot_correlation_with_target(
       df,
       target_column='target',
       title='Correlation Analysis'
   )

Distributions
-------------

Split Violin
^^^^^^^^^^^^

Compares the distributions of two groups back to back. Needs exactly two groups.

.. code-block:: python

   viz.plot_split_violin(
       orders,
       x_col='ship_mode',
       y_col='days_to_ship',
       split_col='segment',
       order=['Same Day', 'First Class', 'Standard Class']
   )

Raincloud
^^^^^^^^^

Shows the shape, a box plot and every data point of each category.

.. code-block:: python

   viz.plot_raincloud(
       orders,
       x_col='ship_mode',
       y_col='days_to_ship'
   )

Part to Whole
-------------

Waffle
^^^^^^

Shows each category as a share of 100 squares. Best with five categories or fewer.

.. code-block:: python

   viz.plot_waffle(
       orders,
       x_col='category',
       y_col='sales'
   )

Sunburst
^^^^^^^^

Shows a hierarchy as rings, from the center outwards.

.. code-block:: python

   viz.plot_sunburst(
       orders,
       path_cols=['category', 'sub_category'],
       value_col='sales'
   )

Treemap Bar
^^^^^^^^^^^

Shows the total per bar, the share of each category and the mix inside it.

.. code-block:: python

   viz.plot_treemap_bar(
       orders,
       bar_col='year',
       category_col='category',
       tile_col='sub_category',
       value_col='sales'
   )

Patterns and Trends
-------------------

Stream
^^^^^^

Shows how category totals rise and fall over time. Hover to read exact values.

.. code-block:: python

   viz.plot_stream(
       orders,
       date_col='order_date',
       category_col='category',
       value_col='sales',
       freq='MS'
   )

Heatmap with Totals
^^^^^^^^^^^^^^^^^^^

Adds column and row totals to a heatmap. Counts rows unless ``value_col`` is given.

.. code-block:: python

   viz.plot_heatmap_with_totals(
       orders,
       x_col='ship_mode',
       y_col='category'
   )

Scatter with Density
^^^^^^^^^^^^^^^^^^^^

Puts points over hexagons shaded by count, for data with too many points to tell apart.

.. code-block:: python

   viz.plot_scatter_density(
       orders,
       x_col='sales',
       y_col='profit',
       num_hexes=40,
       point_opacity=0.3
   )

Comparing Two Values
--------------------

Dumbbell
^^^^^^^^

Connects a start and an end value per category, sorted by change. Needs one row per category.

.. code-block:: python

   viz.plot_dumbbell(
       yearly_sales,
       x_col='category',
       start_col='2023',
       end_col='2024'
   )

``top_n`` keeps only the categories that changed the most, up or down, and still draws them by change.

Tornado
^^^^^^^

Shows how far each driver moves an outcome from its baseline, biggest swing at the top.

.. code-block:: python

   viz.plot_tornado(
       sensitivity,
       x_col='driver',
       low_col='low',
       high_col='high',
       baseline=100000
   )

``top_n`` keeps only the drivers with the biggest swing.

Text
----

These charts take a column with one text per row, such as reviews or survey answers. They
leave out common English and Filipino words, numbers, links and mentions. The word lists were
checked against the `NLTK stopwords corpus <https://github.com/nltk/nltk_data>`_ and
`stopwords-iso <https://github.com/stopwords-iso/stopwords-tl>`_, and add Taglish and chat
spellings. Pass ``stopwords=['word', 'two words']`` to leave out more. Words are not reduced to a stem, so
"deliver" and "delivery" are counted apart. They work best for languages written in the
Latin alphabet, with spaces between words.

Top Words
^^^^^^^^^

Shows the share of rows that use each word. ``ngram=2`` counts phrases of two words.

.. code-block:: python

   viz.plot_top_words(
       reviews,
       text_col='review',
       ngram=2,
       top_n=15
   )

Word Comparison
^^^^^^^^^^^^^^^

Shows the words that one group uses more than another, without differences that are likely
to be chance. Choose ``groups`` if there are more than two.

.. code-block:: python

   viz.plot_word_comparison(
       reviews,
       text_col='review',
       group_col='rating',
       groups=(1, 5)
   )

Word Pairs
^^^^^^^^^^

Shows which common words are used in the same rows, with related words next to each other.

.. code-block:: python

   viz.plot_word_pairs(reviews, text_col='review')

Word Spread
^^^^^^^^^^^

Tells words that many rows use from words that a few rows repeat. Most useful for longer
texts, such as speeches or articles.

.. code-block:: python

   viz.plot_word_spread(speeches, text_col='speech')

Word Cloud
^^^^^^^^^^

Draws words as a map. Bigger words are in more rows, and words that are often used in the same
rows share an island and a color. Use it for a first impression, and ``plot_top_words`` to
compare exact values.

.. code-block:: python

   viz.plot_word_cloud(reviews, text_col='review', top_n=60)

Embeddings
----------

Shows which rows are similar, from vectors that you bring, such as those of a language model.
This finds texts with the same meaning in different words, as far as the model knows the
language.

.. code-block:: python

   from sentence_transformers import SentenceTransformer

   vectors = SentenceTransformer('all-MiniLM-L6-v2').encode(reviews['review'].tolist())

   viz.plot_embeddings(
       reviews,
       vectors,
       text_col='review',
       color_col='category'
   )

The default, ``method='pca'``, keeps the overall picture and tells how much of the differences
it shows. ``method='tsne'`` separates groups more clearly, but the distance between groups then
means little. It needs scikit-learn. Vectors with two values, such as the output of UMAP, are
used as they are.

Customization
-------------

All plots can be customized using the Visualizer initialization parameters:

.. code-block:: python

   viz = Visualizer(
       color="#custom_color",
       height=custom_height,
       width=custom_width,
       title_bold=True/False,
       texts_font_style='custom_font'
   )