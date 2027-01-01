API reference
=============

Visualizer
----------

.. autoclass:: exploralytics.Visualizer
   :members:

Exploration
-----------

What :meth:`explore() <exploralytics.Visualizer.explore>` returns. It is a dictionary of figures.

.. autoclass:: exploralytics.visualize.exploration.Exploration
   :members: show, write_html

Helpers
-------

The methods above use these. You can also use them on figures of your own.

.. automodule:: exploralytics.visualize.utils
   :members: add_footer, highlight_bars_colors, identify_num_rows
