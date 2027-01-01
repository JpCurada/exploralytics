Distributions
=============

These charts show how values are spread, which an average hides. The examples use the
:ref:`orders <sample-orders>` data.

Raincloud
---------

Shows the shape, a box plot and every data point of each category. Use it when you want to see the
raw data too. With thousands of rows, pass a sample.

.. chart:: raincloud
   :data: One row per observation, with a category and a number. Do not average first.

Split violin
------------

Puts the distributions of two groups back to back, for each category. It needs exactly two groups.
Curves are smoothed estimates, so treat groups with few rows with care.

.. chart:: split_violin
   :data: One row per observation, with a category, a number, and a column with exactly two groups.

Scatter with density
--------------------

Puts the points over hexagons that are darker where more points are. Use it for two number columns with
too many points to tell apart. The picture depends on the size of the hexagons, so compare a few values
of ``num_hexes``.

.. chart:: scatter_density
   :data: One row per point, with two columns of numbers.
