Parts of a whole
================

These charts show what a total is made of. The examples use the :ref:`orders <sample-orders>` data.

.. _chart-page-waffle:

Waffle
------

Shows the share of each category, where one square is 1%. Best with five categories or fewer. Without
``y_col``, it counts rows.

.. chart:: waffle
   :data: One row per observation or per category. Rows of the same category are added up for you.

Sunburst
--------

Shows a hierarchy as rings, from the center outwards. In the interactive version, click a wedge to zoom
in.

.. chart:: sunburst
   :data: One row per observation, with one column per level. Rows are added up for you.

.. _chart-page-treemap_bar:

Treemap bar
-----------

Shows the total per bar, the share of each category and the mix inside it, all in one chart.

.. chart:: treemap_bar
   :data: One row per observation, with a column each for the bar, the category and the tile. Rows are added up for you.
