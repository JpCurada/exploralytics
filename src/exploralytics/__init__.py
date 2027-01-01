"""
Exploralytics: ready-made Plotly charts for exploring data, each from one method call.

    from exploralytics import Visualizer

    viz = Visualizer()
    viz.explore(df)                                    # Chooses charts for your data
    viz.plot_hbar(df, x_col='product', y_col='sales')  # Or draw the one you want

Every method returns a Plotly figure, without showing or saving it. To save one, use
fig.write_html('chart.html'), or fig.write_image('chart.png') with the kaleido package.

Choose a chart by your question, then read its data and options with help(Visualizer.plot_hbar):

    What is in this data?     explore, plot_missing_values, plot_histograms
    How are values spread?    plot_raincloud, plot_split_violin (two groups), plot_scatter_density
    Which is bigger?          plot_hbar, plot_dot
    What changed?             plot_dumbbell (two dates), plot_tornado (which assumption matters)
    What is it made of?       plot_waffle, plot_sunburst, plot_treemap_bar
    When, and with what?      plot_stream, plot_heatmap_with_totals, plot_correlation_map,
                              plot_correlation_with_target
    Where?                    plot_region_map (rates), plot_landscape_map (totals), plot_bubble_map
    What do people say?       plot_top_words, plot_word_comparison (two groups), plot_word_pairs,
                              plot_word_spread, plot_word_cloud, plot_embeddings

Shape the data first:

    - x_col is the category and y_col the number, also for horizontal bars
    - Bars with y_col, dots, dumbbells, tornados and maps need one row per category. Add up the
      rows first. The other charts take one row per observation
    - Texts need no cleaning. Keep each text whole, as the charts count rows

Documentation: https://exploralytics.readthedocs.io
"""

from .visualize import Visualizer

__version__ = '1.5.0'
__author__ = 'John Paul Curada'
__email__ = 'johncurada.work@gmail.com'

__all__ = ['Visualizer']