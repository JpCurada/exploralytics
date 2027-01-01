First look
==========

These show what a dataset holds. The examples use the :ref:`orders <sample-orders>` data.

Explore
-------

``explore`` looks at the columns of a DataFrame and draws the charts that suit them: missing values,
distributions, common categories, top words and correlations. It also points out the strongest
correlation and the biggest difference between groups.

.. code-block:: python

   charts = viz.explore(orders)

   charts.show()                      # Every chart. In a notebook, `charts` is enough
   charts['histograms']               # One of the figures
   charts.skipped                     # Columns without a chart, and why
   charts.write_html('report.html')   # All charts as one page

Columns that look like IDs, dates and columns with a single value get no chart of their own. For
millions of rows, pass a sample such as ``orders.sample(100_000)`` to keep the charts light.

:meth:`explore() <exploralytics.Visualizer.explore>` lists every option.

Missing values
--------------

Shows the share of missing values per column, with the most incomplete one at the top. Columns without
any are left out. Empty text does not count as missing, because pandas does not treat it that way.

.. chart:: missing_values
   :data: Any table. All columns are checked.

Histograms
----------

Shows the shape of several number columns at once. Pick columns with ``specific_cols``, and mark the
averages with ``show_mean`` and ``show_median``.

.. chart:: histograms
   :data: One row per observation, in columns of numbers.
