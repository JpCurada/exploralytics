Get started
===========

Draw your first chart
---------------------

Create a ``Visualizer``, then call the method of the chart you want. This example runs as it is:

.. code-block:: python

   import pandas as pd
   from exploralytics import Visualizer

   sales = pd.DataFrame({
       'product': ['Phones', 'Chairs', 'Paper'],
       '2023': [120, 95, 60],
       '2024': [165, 80, 72],
   })

   viz = Visualizer()
   fig = viz.plot_dumbbell(
       sales, x_col='product', start_col='2023', end_col='2024',
       title='Which products grew?',
   )
   fig.show()

A notebook also shows the chart if ``fig`` is the last line of a cell. In a script, ``fig.show()``
opens it in your browser.

Let it choose the charts
------------------------

If you do not know a dataset yet, start with ``explore``. It looks at the columns and picks the
charts that suit them:

.. code-block:: python

   df = pd.read_csv('your_data.csv')

   charts = viz.explore(df)
   charts.show()                      # Every chart. In a notebook, `charts` is enough
   charts.write_html('report.html')   # One page to share

:doc:`charts/overview` explains what it shows and what it leaves out.

Change a chart
--------------

Every method returns a normal Plotly figure, so anything you know from Plotly works on it:

.. code-block:: python

   fig.update_layout(height=400)
   fig.update_xaxes(title='Sales, in thousands')

To change the colors, size and font of all charts at once, see :doc:`customize`.

If something goes wrong
-----------------------

Nothing appears
   In a script, call ``fig.show()``. The methods only return the figure.

A column is not found
   The ``KeyError`` names the closest match and lists the columns you have. Check for spaces and
   capital letters.

A column of numbers is left out
   pandas may have read it as text, for example because of ``1,200`` or ``₱500``. For commas, read the file
   with ``pd.read_csv('file.csv', thousands=',')``. :ref:`data-types` shows how to remove other symbols.

The chart is slow
   Every point in a raincloud or scatter plot is drawn by your browser. Pass a sample, such as
   ``df.sample(5000)``.

Something else
   `Report a bug <https://github.com/JpCurada/exploralytics/issues/new/choose>`_ with a small example.
