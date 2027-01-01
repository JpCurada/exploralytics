:hide-toc:

.. meta::
   :description: Exploralytics draws 25 ready-made Plotly charts for exploring data in Python, each from one method call.

Ask your data a question
========================

Exploralytics has 25 ready-made charts for exploring data in Python. Pass a pandas DataFrame to one
method, and get an interactive Plotly figure with sorting, labels and layout already done.

.. code-block:: bash

   pip install exploralytics

.. chart-picker::

   dumbbell
   stream
   raincloud
   tornado
   heatmap_with_totals
   word_cloud

Where to go next
----------------

- **New here?** :doc:`usage` takes you from a DataFrame to a finished chart.
- **Have a table that does not fit?** :doc:`data` shows how to shape it.
- **Know your question?** :doc:`visualization` shows all 25 charts, grouped by what they answer.
- **Coding with an AI assistant?** :doc:`ai` teaches Claude Code, Codex and others to use these charts.
- **Want to try it first?** `Open the tour in Colab <https://colab.research.google.com/github/JpCurada/exploralytics/blob/main/examples/tour.ipynb>`_
  and run every chart in your browser.

.. toctree::
   :hidden:
   :caption: Start

   installation
   usage
   data
   customize
   ai

.. toctree::
   :hidden:
   :caption: Charts

   visualization
   charts/overview
   charts/distributions
   charts/comparisons
   charts/parts
   charts/patterns
   charts/maps
   charts/text

.. toctree::
   :hidden:
   :caption: Reference

   api
   examples
   Changelog <https://github.com/JpCurada/exploralytics/blob/main/CHANGELOG.md>
   Contributing <https://github.com/JpCurada/exploralytics/blob/main/CONTRIBUTING.md>
