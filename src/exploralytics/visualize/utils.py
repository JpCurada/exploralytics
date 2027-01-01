import re

import pandas as pd
import plotly.graph_objects as go

def identify_num_rows(
    columns: list[str], 
    desired_num_col: int
) -> int:
    """
    Calculate how many rows are needed to display a set of plots in a grid layout.

    Determines the number of rows needed to fit all plots when organizing them into 
    columns. Handles both when plots divide evenly into columns and when they don't.

    Parameters
    ----------
    columns : list
        List of items that need to be arranged in a grid
    desired_num_col : int
        Number of columns to arrange the plots into

    Returns
    -------
    int
        Number of rows needed for the grid layout
    """
    # If plots divide evenly into columns, use simple division
    if (len(columns) % desired_num_col) == 0:
        num_rows = len(columns) // desired_num_col
    # If plots don't divide evenly, add an extra row to fit remaining plots
    else:
        num_rows = (len(columns) // desired_num_col) + 1
    
    return num_rows

# Utility function for creating colors
def highlight_bars_colors(
    highlight_top_n: tuple, 
    highlight_low_n: tuple, 
    data_length: pd.DataFrame
):
    """
    Create color array for highlighted bars.

    Parameters
    ----------
    highlight_top_n : tuple or None
        (n, color) for top n bars
    highlight_low_n : tuple or None
        (n, color) for bottom n bars
    data_length : int
        Total number of bars

    Returns
    -------
    list
        List of colors for each bar
    """
    # Initialize with default grey color
    colors = ['#E5E4E2'] * data_length

    # Apply highlighting for top n if specified
    if highlight_top_n:
        n, color = highlight_top_n
        colors[:n] = [color] * min(n, data_length)

    # Apply highlighting for bottom n if specified
    if highlight_low_n:
        n, color = highlight_low_n
        n = min(n, data_length)
        colors[data_length - n:] = [color] * n

    return colors

# Approximate width of a character of tick label text, in pixels
LABEL_CHAR_WIDTH = 7

def _axis_labels(fig: go.Figure, axes: list, letter: str) -> set:
    """Collect the text labels on the x or y axes."""
    return {
        label
        for values in [axis.ticktext for axis in axes] + [trace[letter] for trace in fig.data if letter in trace]
        if values is not None
        for label in values
        if isinstance(label, str)
    }

def _space_left_of_plot(fig: go.Figure) -> int:
    """Estimate the pixels that y-axis labels and title need left of the plot."""
    axes = list(fig.select_yaxes())
    lines = [
        re.sub(r"<[^>]*>", "", line)
        for label in _axis_labels(fig, axes, "y")
        for line in label.split("<br>")
    ]
    title_space = 30 if any(axis.title.text for axis in axes) else 0
    margin = fig.layout.margin.l
    return max(
        max(map(len, lines), default=0) * LABEL_CHAR_WIDTH + 15 + title_space,
        80 if margin is None else margin,
    )

def _wrap_html(text: str, length: int) -> str:
    """Wrap text at a number of visible characters, without breaking inside HTML tags."""
    wrapped = []
    for paragraph in text.split("<br>"):
        line, line_length = [], 0
        for word in re.findall(r"(?:<[^>]*>|\S)+", paragraph):
            word_length = len(re.sub(r"<[^>]*>", "", word))
            if line and line_length + 1 + word_length > length:
                wrapped.append(" ".join(line))
                line, line_length = [], 0
            line_length += word_length + (1 if line else 0)
            line.append(word)
        wrapped.append(" ".join(line))
    return "<br>".join(wrapped)

def _space_below_plot(fig: go.Figure) -> int:
    """Estimate the pixels that x-axis labels and title need below the plot."""
    axes = list(fig.select_xaxes())
    labels = _axis_labels(fig, axes, "x")
    title_space = 30 if any(axis.title.text for axis in axes) else 0
    if not labels:
        return 20 + title_space

    lines = [re.sub(r"<(?!br)[^>]*>", "", label).split("<br>") for label in labels]
    longest = max(len(line) for label in lines for line in label) * LABEL_CHAR_WIDTH
    available = ((fig.layout.width or 700) - 160) * 0.8
    label_space = 18 * max(map(len, lines))
    if any(axis.tickangle for axis in axes):
        label_space = longest
    elif longest * len(labels) > available:
        # Plotly tilts labels by 30 degrees if they then fit, else by 90
        label_space = longest // 2 + label_space if available / len(labels) > 36 else longest
    return label_space + 20 + title_space

def add_footer(
    fig: go.Figure,
    footer_text: str,
    footer_url: str = None,
    footer_font_size: int = 10,
    footer_color: str = "gray",
    y_offset: float = None,
    x_offset: float = 0,
    font_family: str = None
) -> go.Figure:
    """
    Add a footer to a Plotly figure with optional clickable link.

    Parameters
    ----------
    fig : plotly.graph_objects.Figure
        The figure to add the footer to
    footer_text : str
        The text to display in the footer
    footer_url : str, optional
        URL to link to in the footer. If provided, makes footer clickable
    footer_font_size : int, optional
        Size of the footer text (default: 10)
    footer_color : str, optional
        Color of the footer text (default: "gray")
    y_offset : float, optional
        Vertical position of footer relative to plot height, such as -0.2. If None,
        places the footer at the bottom edge of the figure, wraps it and makes room
        for it. Call this after setting the layout, so that the labels are known
    x_offset : float, optional
        Horizontal position of footer relative to plot (default: 0)
    font_family : str, optional
        Font family of the footer text (default: None)

    Returns
    -------
    plotly.graph_objects.Figure
        Figure with added footer
    """
    if y_offset is None:
        # The footer starts at the left edge of the plot
        available = (fig.layout.width or 700) - _space_left_of_plot(fig) - 20
        footer_text = _wrap_html(footer_text, max(int(available / (footer_font_size * 0.6)), 20))

    # Create footer text with link if URL provided
    if footer_url:
        footer_html = f'<a href="{footer_url}" style="color: {footer_color};">{footer_text}</a>'
    else:
        footer_html = footer_text

    # By default, sit just above the bottom edge of the figure. Shifting in pixels
    # keeps the footer visible at any figure height
    if y_offset is None:
        footer_height = (footer_text.count("<br>") + 1) * footer_font_size * 1.4
        bottom_margin = int(max(110, _space_below_plot(fig) + footer_height + 20))
        # Keep half of the figure for the plot and title
        bottom_margin = min(bottom_margin, int((fig.layout.height or 450) / 2))
        fig.update_layout(margin_b=bottom_margin)
        position = dict(y=0, yanchor="bottom", yshift=10 - bottom_margin)
    else:
        position = dict(y=y_offset)

    # Add footer annotation
    fig.add_annotation(
        text=footer_html,
        x=x_offset,          # Center horizontally
        xref="paper",
        yref="paper",
        showarrow=False,
        font=dict(
            size=footer_font_size,
            color=footer_color,
            family=font_family
        ),
        align="left",
        clicktoshow=False,
        **position
    )
    
    return fig
