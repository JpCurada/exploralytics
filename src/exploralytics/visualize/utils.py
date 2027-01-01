import difflib
import re

import numpy as np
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

def _tag_name(tag: str) -> str:
    """Name of an opening or closing HTML tag, in lower case."""
    match = re.match(r"<\s*/?\s*([a-zA-Z][^\s/>]*)", tag)
    return match.group(1).lower() if match else ""

# Codes such as &amp; show as one character
HTML_ENTITY = r"&#?\w{1,31};"

def _visible_length(text: str) -> int:
    """Count the characters that HTML text shows."""
    return len(re.sub(HTML_ENTITY, "x", re.sub(r"<[^>]*>", "", text)))

def _split_long_word(word: str, length: int) -> list:
    """Cut a word into pieces of at most length visible characters, closing and
    reopening the tags that span a cut, so that every piece stays valid HTML."""
    if _visible_length(word) <= length:
        return [word]
    pieces, piece, opened = [], [], []
    visible = 0
    for token in re.findall(rf"<[^>]*>|{HTML_ENTITY}|.", word):
        if token.startswith("<"):
            name = _tag_name(token)
            if token.startswith("</"):
                for index in range(len(opened) - 1, -1, -1):
                    if opened[index][0] == name:
                        del opened[index]
                        break
            elif name and not token.endswith("/>"):
                opened.append((name, token))
            piece.append(token)
            continue
        if visible == length:
            pieces.append("".join(piece) + "".join(f"</{name}>" for name, _ in reversed(opened)))
            piece = [tag for _, tag in opened]
            visible = 0
        piece.append(token)
        visible += 1
    pieces.append("".join(piece))
    return pieces

def _wrap_html(text: str, length: int) -> str:
    """Wrap text at a number of visible characters, without breaking inside HTML tags.
    A word longer than the line is split, and keeps the tags around it on every line."""
    length = max(length, 1)
    wrapped = []
    for paragraph in text.split("<br>"):
        line, line_length = [], 0
        for word in re.findall(r"(?:<[^>]*>|\S)+", paragraph):
            for index, piece in enumerate(_split_long_word(word, length)):
                piece_length = _visible_length(piece)
                # Pieces of one word stay together: no space is added between them
                space = 1 if line and index == 0 else 0
                if line and line_length + space + piece_length > length:
                    wrapped.append("".join(line))
                    line, line_length, space = [], 0, 0
                line.append(" " * space + piece)
                line_length += space + piece_length
        wrapped.append("".join(line))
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

def ordered_categories(values: pd.Series, order: list = None) -> list:
    """
    List the categories to show: the given order, else the category order, else sorted.

    Parameters
    ----------
    values : pandas.Series
        Column with the categories
    order : list, optional
        Categories to show, in order

    Returns
    -------
    list
        Categories in display order, without missing values
    """
    if order is not None:
        return list(order)
    present = values.dropna().unique()
    if isinstance(values.dtype, pd.CategoricalDtype):
        return [category for category in values.cat.categories if category in present]
    try:
        return sorted(present)
    except TypeError:  # Mixed types, such as numbers and text
        return sorted(present, key=str)

def category_label(category) -> str:
    """Convert a category to text, without an empty time or decimal part."""
    if isinstance(category, np.datetime64):
        category = pd.Timestamp(category)
    if isinstance(category, pd.Timestamp) and category == category.normalize():
        return category.strftime("%Y-%m-%d")
    if isinstance(category, (float, np.floating)) and float(category).is_integer():
        return str(int(category))
    return str(category)

def format_values(values, signed: bool = False, scale: float = None) -> list[str]:
    """
    Format numbers for labels, with as many decimals as their size calls for.

    Parameters
    ----------
    values : list of float
        Numbers that are shown together, so they get the same number of decimals
    signed : bool, optional
        Whether to put a plus sign on positive numbers (default: False)
    scale : float, optional
        Size of the differences that must stay visible. If None, uses the largest number

    Returns
    -------
    list of str
        One label per number
    """
    values = np.asarray(values, dtype=float)
    if scale is None:
        scale = np.abs(values).max() if len(values) else 0
    if scale >= 100:
        decimals = 0
    elif scale >= 1 or not scale > 0:
        decimals = 2
    else:
        decimals = 2 - int(np.floor(np.log10(scale)))
    # Adding zero turns -0.0 into 0.0
    return [f"{round(value, decimals) + 0.0:{'+' if signed else ''},.{decimals}f}" for value in values]

def share_label(share: float) -> str:
    """Format a share as a percentage, without rounding a few to 0% or almost all to 100%."""
    if share == 0:
        return "0%"
    if share < 0.001:
        return "<0.1%"
    if 0.999 < share < 1:
        return ">99.9%"
    return f"{share:.1%}"

def mix_colors(color: str, other: str, share: float) -> str:
    """Mix a share of another color into a color. Returns colors that are not hex codes as they are."""
    if not all(re.fullmatch(r"#[0-9A-Fa-f]{6}", value) for value in (color, other)):
        return color
    parts = [(int(color[i:i + 2], 16), int(other[i:i + 2], 16)) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(a + (b - a) * share):02X}" for a, b in parts)

def check_unique(categories: pd.Series) -> None:
    """Raise ValueError if a category appears more than once."""
    repeated = categories[categories.duplicated()].unique()
    if len(repeated):
        raise ValueError(f"'{categories.name}' must have one row per category, repeated: {list(repeated)}")

def check_part_to_whole(totals, parts=None) -> None:
    """Raise ValueError unless the totals can be drawn as shares of a whole."""
    if (np.asarray(totals if parts is None else parts) < 0).any():
        raise ValueError("Negative totals cannot be shown as part of a whole")
    if not np.sum(np.asarray(totals)) > 0:
        raise ValueError("There is nothing to show, the total is zero")

def check_data(df: pd.DataFrame, *columns) -> None:
    """
    Check that a DataFrame has the given columns, and at least one row to show.

    Parameters
    ----------
    df : pandas.DataFrame
        Data to check
    *columns : str or None
        Columns a plot needs. None stands for an optional column that is not used

    Raises
    ------
    TypeError
        If df is not a DataFrame
    KeyError
        If a column does not exist
    ValueError
        If no row has a value in every column
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError(f"df must be a pandas DataFrame, not {type(df).__name__}")
    columns = [column for column in columns if column is not None]
    for column in columns:
        if column not in df.columns:
            names = [str(name) for name in df.columns]
            close = difflib.get_close_matches(str(column), names, n=1)
            hint = f"Did you mean '{close[0]}'? " if close else ""
            more = f" and {len(names) - 10} more" if len(names) > 10 else ""
            raise KeyError(f"There is no column '{column}'. {hint}Columns: {', '.join(names[:10])}{more}")
    if df.empty:
        raise ValueError("There is nothing to show, the data is empty")
    if columns and not df[columns].notna().all(axis=1).any():
        raise ValueError(f"There is nothing to show, no row has a value in: {', '.join(map(str, columns))}")
