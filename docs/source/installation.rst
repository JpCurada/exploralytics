Install
=======

.. code-block:: bash

   pip install exploralytics

In a notebook, such as Jupyter or Colab, run ``%pip install exploralytics`` in a cell.

If ``pip`` is not found, use ``python -m pip install exploralytics``, or ``py -m pip install exploralytics``
on Windows.

This also installs pandas, NumPy and Plotly if you do not have them. You need Python 3.9 or newer.

Check that it works:

.. code-block:: bash

   python -c "import exploralytics; print(exploralytics.__version__)"

Optional packages
-----------------

.. list-table::
   :header-rows: 1

   * - To do this
     - Install
   * - Save charts as images, such as PNG or PDF
     - ``pip install kaleido``. It needs Chrome, and Plotly 6.1.1 or newer. With an older Plotly, use
       ``pip install kaleido==0.2.1``
   * - Use ``method='tsne'`` in :meth:`plot_embeddings() <exploralytics.Visualizer.plot_embeddings>`
     - ``pip install scikit-learn``
   * - Turn texts into vectors for :meth:`plot_embeddings() <exploralytics.Visualizer.plot_embeddings>`
     - ``pip install sentence-transformers``, or use the vectors of any other model

Supported versions
------------------

Python 3.9, pandas 1.3.0, NumPy 1.20.0 and Plotly 5.23.0, or anything newer.

Unreleased changes
------------------

To try what is on the ``main`` branch before its release:

.. code-block:: bash

   pip install git+https://github.com/JpCurada/exploralytics.git
