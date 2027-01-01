"""
The Visualizer class, which draws the charts, and the helpers it uses.

Documentation: https://exploralytics.readthedocs.io
"""

from .visualizer import Visualizer
from .utils import (
    identify_num_rows,
    highlight_bars_colors,
    add_footer
)

__all__ = [
    # Main visualization class
    'Visualizer',

    # Utility functions
    'identify_num_rows',
    'highlight_bars_colors',
    'add_footer'
]