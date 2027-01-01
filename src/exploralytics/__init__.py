"""
Exploralytics: ready-made Plotly charts for exploring data, each from one method call.

    from exploralytics import Visualizer

    viz = Visualizer()
    viz.explore(df)                                    # Chooses charts for your data
    viz.plot_hbar(df, x_col='product', y_col='sales')  # Or draw the one you want

Every method returns a Plotly figure.

Documentation: https://exploralytics.readthedocs.io
"""

from .visualize import Visualizer

__version__ = '1.4.0'
__author__ = 'John Paul Curada'
__email__ = 'johncurada.work@gmail.com'

__all__ = ['Visualizer']