Patterns and relationships
==========================

These charts show when things happen, and which values move together. The examples use the
:ref:`orders <sample-orders>` data.

.. _chart-page-stream:

Stream
------

Shows how categories rise and fall over time. Read the overall flow from the shape, and hover for exact
values. ``freq`` sets the period: ``'MS'`` is a month and ``'W'`` a week.

.. chart:: stream
   :data: One row per observation, with a real date column. Convert text with ``pd.to_datetime``. Rows are added up per period for you.

Heatmap with totals
-------------------

Shows where values are concentrated, with the totals of each column and row along the sides. Without
``value_col``, it counts rows.

.. chart:: heatmap_with_totals
   :data: One row per observation, with two categories. Rows are counted for you.

Correlation map
---------------

Shows how every pair of number columns moves together, from -1 to 1. Each pair appears once. Colors
always cover the full range, so you can compare one map with another.

.. chart:: correlation_map
   :data: One row per observation, in columns of numbers. Other columns are left out.

Correlation with a target
-------------------------

Shows the same for one column you care about. Change the colors with ``positive_color``, which also
covers zero, and ``negative_color``.

.. chart:: correlation_with_target
   :data: One row per observation, in columns of numbers. One of them is the target.

A correlation tells that two values move together, not that one causes the other.
