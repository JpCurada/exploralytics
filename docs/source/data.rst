Prepare your data
=================

Every chart takes a pandas DataFrame. On the chart pages, **Data** shows the first rows of the example and
which parameter takes each column. Most charts accept your data as it is, with one row per order, person or
review. They count or add up the rows for you.

A few need a different shape. Here is how to get there from these sales:

.. table-code::

   import pandas as pd
   from exploralytics import Visualizer

   viz = Visualizer()
   sales = pd.DataFrame({
       'product': ['Phones', 'Phones', 'Chairs', 'Chairs'],
       'year': [2023, 2024, 2023, 2024],
       'sales': [120, 165, 95, 80],
   })
   sales

One row per category
--------------------

For :ref:`horizontal bars <chart-page-hbar>` with ``y_col`` and the :ref:`dot plot <chart-page-dot>`. Add up
the rows, or use ``mean()`` for averages:

.. table-code::

   totals = sales.groupby('product', as_index=False)['sales'].sum()
   totals

.. code-block:: python

   viz.plot_hbar(totals, x_col='product', y_col='sales')

Two columns to compare
----------------------

For the :ref:`dumbbell <chart-page-dumbbell>`. Turn the years from rows into columns. The names become text, so
that you can write them as ``'2023'``:

.. table-code::

   by_year = sales.pivot_table(index='product', columns='year', values='sales', aggfunc='sum')
   by_year.columns = by_year.columns.astype(str)
   by_year = by_year.reset_index()
   by_year

.. code-block:: python

   viz.plot_dumbbell(by_year, x_col='product', start_col='2023', end_col='2024')

One column of values
--------------------

Spreadsheets often have a column for each year or month, like the table above. Charts such as
:ref:`stream <chart-page-stream>`, :ref:`treemap bar <chart-page-treemap_bar>` and
:ref:`waffle <chart-page-waffle>` need the opposite, with all values in one column:

.. table-code::

   long = by_year.melt(id_vars='product', var_name='year', value_name='sales')
   long

.. code-block:: python

   viz.plot_waffle(long, x_col='product', y_col='sales')

.. _data-types:

Columns with the right type
---------------------------

Dates and numbers from a file are often read as text. Check with ``df.dtypes``, then convert them:

.. code-block:: python

   df['date'] = pd.to_datetime(df['date'])
   df['price'] = pd.to_numeric(df['price'].str.replace('[₱,]', '', regex=True), errors='coerce')

Remove commas and currency signs first, as this code does. With ``errors='coerce'``, anything that is still
not a number becomes missing, so check how many there are with ``df['price'].isna().sum()``.
