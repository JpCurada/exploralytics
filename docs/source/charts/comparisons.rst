Comparisons
===========

These charts rank categories or compare two values of each. The examples use the
:ref:`orders <sample-orders>` data.

.. _chart-page-hbar:

Horizontal bars
---------------

Ranks categories. Without ``y_col``, it counts rows. Highlight the highest and lowest bars with
``highlight_top_n`` and ``highlight_low_n``, and mark the average with ``add_hline``.

.. chart:: hbar
   :data: One row per category, with its total. If you have one row per sale, add them up first, as the code does. To count rows, skip this and leave out ``y_col``.

.. _chart-page-dot:

Dot plot
--------

A lighter alternative to bars. Draw a reference line, such as a target, with
``add_hline_at=('Target', 500)``.

.. chart:: dot
   :data: One row per category, with its value. Summarize first if a category has many rows, as the code does.

.. _chart-page-dumbbell:

Dumbbell
--------

Compares two moments or values per category, such as before and after, or 2022 and 2024. The biggest
increase is at the top. ``top_n`` keeps the categories that changed the most, up or down.

.. chart:: dumbbell
   :data: One row per category, with the start and the end in columns of their own. If the years are in rows, turn them into columns with ``pivot_table``, as the code does.

Tornado
-------

Shows how far each driver moves an outcome from its baseline, with the biggest swing at the top. Use it
to find the assumption that matters most. ``top_n`` keeps the drivers with the biggest swing.

.. chart:: tornado
   :data: One row per driver, with the outcome when it is low and when it is high.
