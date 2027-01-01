Style and save
==============

Set the style once
------------------

These options are the defaults of all charts. A few charts choose their own height or colors:

.. code-block:: python

   viz = Visualizer(
       color='#2E75B6',
       width=900,
       height=520,
       texts_font_style='Georgia',
       title_bold=True,
   )

.. list-table::
   :header-rows: 1
   :widths: 24 46 30

   * - Option
     - What it sets
     - Default
   * - ``color``
     - Main color
     - ``'#94C973'``
   * - ``width``, ``height``
     - Size in pixels. Some charts grow to fit their rows. For a long ``plot_hbar``, use ``top_n`` or a larger
       ``height``
     - ``1366``, ``768``
   * - ``template``
     - Any `Plotly template <https://plotly.com/python/templates/>`_
     - ``'simple_white'``
   * - ``colorscale``
     - Colors of the correlation map
     - Plotly's ``Earth``
   * - ``texts_font_style``
     - Font of all text
     - The font of the template
   * - ``title_bold``
     - Bold titles
     - ``False``

Add a title, subtitle and source
--------------------------------

All charts take these three. A good title is the question that the chart answers, or the answer itself:

.. code-block:: python

   viz.plot_hbar(
       df, x_col='product', y_col='sales',
       title='Phones sell the most',
       subtitle='Sales in 2024, in thousands',
       footer='Source: store records',
   )

Long footers wrap, and can hold links, such as ``<a href="https://example.com">Source</a>``.

Point at what matters
---------------------

Bars and dot plots can highlight the highest and lowest values. Give the number of them and a color:

.. code-block:: python

   viz.plot_hbar(
       df, x_col='product', y_col='sales',
       top_n=10,                          # Draw only the 10 highest
       highlight_top_n=(3, '#2E75B6'),
       highlight_low_n=(2, '#FF9999'),
   )

Save a chart
------------

.. code-block:: python

   fig.write_html('chart.html')           # Stays interactive
   fig.write_image('chart.png', scale=2)  # Needs kaleido

:doc:`installation` tells which kaleido fits your version of Plotly.
