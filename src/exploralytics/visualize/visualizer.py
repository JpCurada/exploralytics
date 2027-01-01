import html
import re
import textwrap

import plotly.graph_objects as go
import pandas as pd
import numpy as np
import plotly.express as px
from plotly.subplots import make_subplots

from . import exploration
from ._geo import (
    LABEL_SIZE,
    back_to_front,
    find_walls,
    fit_points,
    flatten_earth,
    joined,
    label_places,
    load_features,
    match_places,
    name_key,
    point_inside,
    read_outlines,
    ring_area,
    short_number,
    tick_values,
    tidy_polygons
)
from ._geometry import hexbin, squarify, whole_percentages
from ._text import (
    WordCounts,
    find_themes,
    group_related,
    layout_islands,
    place_labels,
    reduce_to_plane,
    rounded_box,
    text_width
)
from .utils import (
    identify_num_rows,
    highlight_bars_colors,
    mix_colors,
    add_footer,
    category_label,
    check_data,
    check_part_to_whole,
    check_unique,
    format_values,
    ordered_categories,
    share_label
)

# Colors for categories after the first, which uses the instance color. The order
# keeps neighbors distinguishable with color vision deficiency, so do not shuffle it.
CATEGORY_COLORS = ["#257DE0", "#F47230", "#00B894", "#6A4CE2", "#F2A600", "#EE7FAC"]
NEUTRAL_COLOR = "#9E9E9E"
EMPTY_COLOR = "#E0E0E0"
SCALE_ROOM = 65  # Pixels below a map for its color scale


class Visualizer:
    """
    Draws charts that share one style. Each method returns a Plotly figure.

    Parameters
    ----------
    color : str, optional
        Main color of the charts (default: "#94C973")
    height : int, optional
        Height in pixels. Some charts grow to fit their rows (default: 768)
    width : int, optional
        Width in pixels (default: 1366)
    template : str, optional
        Name of a Plotly template (default: "simple_white")
    colorscale : list, optional
        Colors of the correlation map (default: px.colors.diverging.Earth)
    texts_font_style : str, optional
        Font of all text. If None, uses the font of the template
    title_bold : bool, optional
        Whether titles are bold (default: False)
    """

    def __init__(
        self, 
        color = "#94C973", 
        height = 768, width = 1366, 
        template = "simple_white", 
        colorscale=px.colors.diverging.Earth,
        texts_font_style: str = None,
        title_bold: bool = False, 
    ): 
        # Initialize visualization parameters
        self.color = color          # Set default color for plot elements
        self.height = height        # Set default plot height
        self.width = width          # Set default plot width
        self.template = template    # Set default plotly template
        self.colorscale = colorscale
        self.font_family = texts_font_style
        self.title_bold = title_bold
        
    def _get_base_layout_config(self, title: str, subtitle: str) -> dict:
        """
        Create a base layout configuration for Plotly figures.

        Args:
            title (str): title of the plot
            subtitle (str): subtitle of the plot

        Returns:
            dict: dictionary containing layout configuration
        """

        return dict(
            # Title configuration
            title_text=f"<b>{title}</b><br><sup>{subtitle}</sup>" if self.title_bold else f"{title}<br><sup>{subtitle}</sup>",  # Set title and subtitle text with optional bold
            title_x=0.5,  # Center title horizontally
            
            # General figure settings
            font_family=self.font_family,  # Set font family for all text
            showlegend=False,  # Hide legend by default
            height=self.height,  # Set figure height from class attribute
            width=self.width,  # Set figure width from class attribute
            template=self.template,  # Use template defined in class
            
            # Hover label settings
            hoverlabel_font_family=self.font_family,  # Set font family for hover labels
            
            # X-axis settings
            xaxis_title_font_family=self.font_family,  # Set font family for x-axis title
            xaxis_tickfont_family=self.font_family,  # Set font family for x-axis tick labels
            xaxis_ticks="",  # Remove x-axis tick marks
            xaxis_showline=False,  # Remove x-axis line
            xaxis_ticklabelstandoff=10,  # Increase distance between tick labels and axis line
            xaxis_zeroline = False,  # Hide x-axis zero line
            
            # Y-axis settings
            yaxis_title_font_family=self.font_family,  # Set font family for y-axis title
            yaxis_tickfont_family=self.font_family,  # Set font family for y-axis tick labels
            yaxis_ticks="",  # Remove y-axis tick marks
            yaxis_showline=False,  # Remove x-axis line
            yaxis_ticklabelstandoff=10,  # Increase distance between tick labels and axis line
            yaxis_zeroline = False,  # Hide y-axis zero line
        )

    def explore(self, df: pd.DataFrame, footer: str = None, max_bar_charts: int = 8) -> exploration.Exploration:
        """
        Choose and create the charts that suit the columns of a dataframe.

        Shows missing values, the distribution of every number, the most common values of
        every category, the most common words of every text and the correlations. Adds the
        pair of numbers with the strongest correlation, and the category whose groups differ
        the most, if there are any. Each chart is named after the plot method that made it, so
        you can make your own version.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to explore, one row per observation
        footer : str, optional
            Text to show at bottom of every plot
        max_bar_charts : int, optional
            Number of category columns to show (default: 8)

        Returns
        -------
        Exploration
            Dictionary of figures. Its ``skipped`` attribute lists the columns without a
            chart, and why. Use ``show()`` to see every figure outside a notebook, and
            ``write_html(path)`` to save them as one page

        Raises
        ------
        ValueError
            If no column can be shown, or two columns have the same name

        Examples
        --------
        >>> charts = viz.explore(df)
        >>> charts["correlation_map"].update_layout(title_text="My title")
        >>> charts.write_html("report.html")
        """
        return exploration.explore(self, df, footer=footer, max_bar_charts=max_bar_charts)

    def plot_missing_values(
        self,
        df: pd.DataFrame,
        title: str = "Which columns have missing values?",
        subtitle: str = None,
        footer: str = None,
        top_n: int = None
    ) -> go.Figure:
        """
        Create a horizontal bar plot with the share of missing values per column.

        Shows only columns with missing values, the most incomplete one at the top. Counts
        what pandas treats as missing, which does not include empty text.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to check
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title. If None, counts the columns with missing values
        footer : str, optional
            Text to show at bottom of plot
        top_n : int, optional
            Number of columns to show. If None, shows all

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive bar plot, which says so if there are no missing values
        """
        check_data(df)
        # By position, as column names can repeat
        missing = pd.DataFrame({
            'name': [category_label(column) for column in df.columns],
            'count': df.isna().sum().to_numpy(),
        })
        missing = missing[missing['count'] > 0].sort_values('count', ascending=False, kind='stable')
        if subtitle is None:
            subtitle = f"{len(missing):,} of {df.shape[1]:,} columns have missing values, out of {len(df):,} rows"
        if top_n:
            missing = missing.head(top_n)
        shares = missing['count'] / len(df)
        labels = [share_label(share) for share in shares]

        fig = go.Figure(
            go.Bar(
                x=shares,
                y=list(range(len(missing))),
                orientation='h',
                marker_color=self.color,
                text=[f"{label} ({count:,})" for label, count in zip(labels, missing['count'])],
                textposition='outside',
                cliponaxis=False,
                customdata=list(zip(missing['name'], missing['count'], labels)),
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>" +
                    "Missing: %{customdata[1]:,} rows (%{customdata[2]})<extra></extra>"
                ),
            )
        )
        if missing.empty:
            fig.add_annotation(
                text="No missing values", x=0.5, y=0.5, xref='paper', yref='paper', showarrow=False, font_size=20
            )
        return self._apply_layout(
            fig, title, subtitle, footer,
            height=max(self.height, len(missing) * 28 + 200),
            margin_r=130,  # Room for the label of a full bar
            xaxis_title="Share of rows",
            xaxis_range=[0, 1],
            xaxis_tickformat='.0%',
            xaxis_visible=not missing.empty,
            yaxis_visible=not missing.empty,
            yaxis_tickvals=list(range(len(missing))),
            yaxis_ticktext=missing['name'].tolist(),
            yaxis_range=[max(len(missing), 1) - 0.5, -0.5],
        )

    def plot_histograms(
        self, 
        df: pd.DataFrame, 
        specific_cols: list[str] = [], 
        num_cols: int = 1, 
        title: str = 'How distributed the numerical values are?', 
        subtitle: str = 'Histogram of each column with numerical data type',
        footer: str = None, 
        show_mean: bool = False, 
        show_median: bool = False,
    ) -> go.Figure:
        """
        Create multiple histogram subplots for numerical columns in a dataframe.

        Creates a grid of histograms showing the distribution of numerical data. Can optionally show mean and median lines on each histogram.

        Parameters
        ----------
        df : pandas.DataFrame
            Input dataframe containing the data to plot
        specific_cols : list, optional
            Columns to plot. If not given, plots all numerical columns
        num_cols : int, optional
            Number of columns in the subplot grid (default: 1)
        title : str, optional
            Main title of the plot
        subtitle : str, optional
            Subtitle of the plot
        footer : str, optional
            Text to show at bottom of plot
        show_mean : bool, optional
            Whether to show mean line on histograms (default: False)
        show_median : bool, optional
            Whether to show median line on histograms (default: False)
        
        Returns
        -------
        plotly.graph_objects.Figure
            Figure containing the histogram subplots

        Raises
        ------
        ValueError
            If there are no numerical columns, or a column in specific_cols is not in the data
        """

        if isinstance(specific_cols, str):
            specific_cols = [specific_cols]
        check_data(df)
        for column in specific_cols:
            check_data(df, column)

        # Select columns based on input: either use specific columns or all numerical columns
        if len(specific_cols) >= 1:
            numerical_columns = df[specific_cols].select_dtypes(include=np.number).columns.tolist()
        else:
            numerical_columns = df.select_dtypes(include=np.number).columns.tolist()

        if not numerical_columns:
            raise ValueError("There are no numerical columns to plot")

        # Calculate number of rows needed based on number of columns and subplots
        num_rows = identify_num_rows(numerical_columns, desired_num_col=num_cols)
    
        # Create subplot grid
        fig = make_subplots(rows=num_rows,
                          cols=num_cols,
                          subplot_titles=numerical_columns,
                          )

        # Create histogram for each numerical column
        for index, col_name in enumerate(numerical_columns):
            # Calculate subplot position
            row = index // num_cols + 1    # Determine row number for current subplot
            col = index % num_cols + 1     # Determine column number for current subplot

            # Add histogram trace
            fig.add_trace(go.Histogram(x=df[col_name],
                                  autobinx=True,
                                  marker_color=self.color,
                                  name=col_name,
                                  hovertemplate="Interval: %{x}<br>Count: %{y}<extra></extra>"
                                  ),
                      row=row,
                      col=col)
          
            # Add mean line if requested
            if show_mean:
                fig.add_vline(x=df[col_name].mean(),
                            line_color="grey",  # Changed color for visibility
                            line_dash="solid",
                            line_width=2,      # Made line thicker
                            row=row,
                            col=col,
                          )
                
            # Add median line if requested
            if show_median:
                fig.add_vline(x=df[col_name].median(),
                            line_color="grey",  # Changed color for visibility
                            line_dash="dash",
                            line_width=2,      # Made line thicker
                            row=row,
                            col=col,
                          )

        # Apply the layout configuration
        fig.update_layout(
            # Title configuration
            title_text=f"<b>{title}</b><br><sup>{subtitle}</sup>" if self.title_bold else f"{title}<br><sup>{subtitle}</sup>",  # Set title and subtitle text with optional bold
            title_x=0.5,  # Center title horizontally
            
            # General figure settings
            font_family=self.font_family,  # Set font family for all text
            showlegend=False,  # Hide legend by default
            height=self.height,  # Set figure height from class attribute
            width=self.width,  # Set figure width from class attribute
            template=self.template,  # Use template defined in class
            
            # Hover label settings
            hoverlabel_font_family=self.font_family,  # Set font family for hover labels
            
            # X-axis settings
            xaxis_title_font_family=self.font_family,  # Set font family for x-axis title
            xaxis_tickfont_family=self.font_family,  # Set font family for x-axis tick labels
        )

        # Add optional footer
        if footer is not None:
          add_footer(fig, footer, font_family=self.font_family)
        
        return fig
    
    def plot_correlation_map(
        self, 
        df: pd.DataFrame, 
        title: str = 'How correlated the numerical values are?',
        subtitle: str = 'Correlation matrix of columns with numerical data type',
        footer: str = None
    ) -> go.Figure:
        """
        Create a correlation matrix heatmap showing relationships between numerical columns.

        Generates a triangular heatmap visualization where each cell shows the correlation between two variables. 
        Only shows the lower triangle to avoid redundancy. 
        Includes hover text and annotations for correlation values.

        Parameters
        ----------
        df : pandas.DataFrame
            Input dataframe containing the numerical columns to correlate
        title : str, optional
            Main title for the plot (default: 'How correlated the numerical values are?')
        subtitle : str, optional
            Subtitle to display below main title (default: 'Correlation matrix of columns with numerical data type')
        footer : str, optional
            Text to show at bottom of plot

        Returns
        -------
        plotly.graph_objects.Figure
            Figure containing the correlation heatmap

        Raises
        ------
        ValueError
            If there are fewer than 2 numerical columns
        """
        check_data(df)
        numerical = df.select_dtypes(include=np.number)
        if numerical.shape[1] < 2:
            raise ValueError(f"A correlation map needs at least 2 numerical columns, found {numerical.shape[1]}")

        # Calculate correlation matrix and round values to 2 decimal places
        corr = numerical.corr().round(2)
        
        # Create mask for upper triangle to avoid redundant information
        mask = np.triu(np.ones_like(corr, dtype=bool))
        
        # Apply mask to correlation matrix - sets upper triangle to NaN
        df_mask = corr.mask(mask)

        # Create custom hover text showing correlation between each pair of variables
        hovertext = [[f"{col1} vs {col2}<br>Correlation: {val:.2f}" 
                      if not pd.isna(val) else "" 
                      for col2, val in zip(df_mask.columns, row)]
                    for col1, row in zip(df_mask.index, df_mask.values)]

        # Show the values with 2 decimal places, and nothing in the masked cells
        cell_text = [["" if pd.isna(val) else f"{val:.2f}" for val in row] for row in df_mask.values]

        # Create heatmap with custom settings
        fig = go.Figure(go.Heatmap(
            z=df_mask.to_numpy(),           # Correlation values
            x=df_mask.columns.tolist(),     # Column names for x-axis
            y=df_mask.columns.tolist(),     # Column names for y-axis
            colorscale=self.colorscale,     # Color scheme for heatmap
            zmin=-1,                        # Full range, so the middle color means no correlation
            zmax=1,
            showscale=True,                 # Show color scale
            ygap=1,                         # Gap between y-axis cells
            xgap=1,                         # Gap between x-axis cells
            hoverongaps=False,              # Disable hover on empty cells
            hoverinfo='text',               # Use custom hover text
            hovertext=hovertext,            # Custom hover text
            text=cell_text,                 # Correlation values shown in the cells
            texttemplate='%{text}'
        ))

        # Move x-axis labels to bottom of plot
        fig.update_xaxes(side="bottom")

        # Get the base configuration
        layout_config = self._get_base_layout_config(title, subtitle)

        # Add/update specific settings for this plot
        layout_config.update({
            'xaxis_showgrid': False,           # Hide x-axis gridlines
            'yaxis_showgrid': False,           # Hide y-axis gridlines
            'yaxis_autorange': 'reversed',     # Reverse y-axis order
            'xaxis_tickangle': 90,             # Rotate x-axis labels

        })

        # Apply the combined layout configuration
        fig.update_layout(**layout_config)

        # Add optional footer
        if footer is not None:
          add_footer(fig, footer, font_family=self.font_family)

        return fig

    def plot_correlation_with_target(
        self, 
        df: pd.DataFrame,
        target_column: str,
        title: str = 'How correlated the features are with the target?',
        subtitle: str = 'Correlation coefficient of each feature',
        footer: str = None,
        positive_color: str = '#2E75B6',
        negative_color: str = '#FF9999'
    ) -> go.Figure:
        """
        Create a horizontal bar chart showing how each feature correlates with a target variable.

        Values range from -1 (perfect negative correlation) to
        1 (perfect positive correlation).

        Parameters
        ----------
        df : pandas.DataFrame
            Input dataframe containing numerical columns to analyze
        target_column : str
            Name of the column to compare other features against
        title : str, optional
            Main title for the plot (default: 'How correlated the features are with the target?')
        subtitle : str, optional
            Subtitle to display below main title (default: 'Correlation coefficient of each feature')
        footer : str, optional
            Text to show at bottom of plot
        positive_color : str, optional
            Bar color for positive and zero correlations (default: '#2E75B6'). New in version 1.4.0
        negative_color : str, optional
            Bar color for negative correlations (default: '#FF9999'). New in version 1.4.0

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive bar chart showing correlation coefficients

        Raises
        ------
        ValueError
            If target_column is not numerical, or there is no other numerical column
        """
        check_data(df, target_column)

        # Select numerical columns only
        df = df.select_dtypes(include=np.number)
        if target_column not in df.columns:
            raise ValueError(f"'{target_column}' must be numerical")
        if df.shape[1] < 2:
            raise ValueError(f"There are no numerical columns to compare with '{target_column}'")

        # Calculate correlations with target and sort them
        correlations = df.corr()[target_column].sort_values()
        # Remove target column's correlation with itself (always 1)
        correlations = correlations.drop(target_column)  

        colors = [negative_color if c < 0 else positive_color for c in correlations]

        # Initialize empty figure
        fig = go.Figure()

        # Add horizontal bar trace
        fig.add_trace(
            go.Bar(
                y=correlations.index,        # Feature names on y-axis
                x=correlations.values,       # Correlation values on x-axis
                orientation='h',             # Make bars horizontal
                marker_color=colors,         # Color bars based on correlation
                text=[f'{x:.2f}' for x in correlations.values],  # Show correlation values
                textposition='outside',      # Place text outside of bars
                cliponaxis=False,            # Keep labels at the edge visible
            )
        )

        # Get the base configuration
        layout_config = self._get_base_layout_config(title, subtitle)

        # Leave room for the value labels next to the longest bars
        low, high = min(correlations.min(), 0), max(correlations.max(), 0)
        padding = (high - low) * 0.1
        x_range = [low - padding if low < 0 else 0, high + padding if high > 0 else 0]

        # Update base configuration with specific settings
        layout_config.update({
            'height': max(400, len(correlations) * 30),  # Dynamic height
            'xaxis_title': 'Correlation Coefficient',
            'xaxis_gridwidth': 1,
            'xaxis_tickformat': '.2f',
            'xaxis_range': x_range,
            'yaxis_title': 'Features',
            'yaxis_autorange': "reversed"
        })

        # Apply the combined layout configuration
        fig.update_layout(**layout_config)

        # Add optional footer
        if footer is not None:
          add_footer(fig, footer, font_family=self.font_family)

        return fig
    
    def plot_hbar(
        self,
        df: pd.DataFrame,
        x_col: str,
        y_col: str = None, 
        title: str = "How distributed are the categories?",
        subtitle: str = "Horizontal bar plot of categories", 
        footer: str = None,
        add_hline: bool = False,
        top_n: int = None,
        highlight_top_n: tuple[int, str] = None,  # (n, hex_color)
        highlight_low_n: tuple[int, str] = None   # (n, hex_color)
    ) -> go.Figure:
        """
        Create a horizontal bar plot with optional highlighting and statistics.

        Shows either value counts of a single column or relationship between two columns. 
        Can highlight top/bottom values and show mean line. Bars can be limited to show 
        only top N values.

        Parameters
        ----------
        df : pandas.DataFrame
            The data to plot
        x_col : str
            Name of column to show on y-axis of plot
        y_col : str, optional
            Name of column for bar lengths, with one row per category. If None, counts the rows of x_col
        title : str, optional
            Main title of plot (default: "How distributed are the categories?")
        subtitle : str, optional
            Subtitle shown below main title (default: "Horizontal bar plot of categories")
        footer : str, optional
            Text to show at bottom of plot
        add_hline : bool, optional
            Whether to add mean line (default: False)
        top_n : int, optional
            Number of bars to show. If None, shows all
        highlight_top_n : tuple, optional 
            Tuple of (n, hex color code) to highlight top n bars
        highlight_low_n : tuple, optional
            Tuple of (n, hex color code) to highlight bottom n bars

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive horizontal bar plot
        """
        check_data(df, x_col, y_col)

        # Create empty figure canvas
        fig = go.Figure()

        if y_col is None:
            # Calculate frequency of each category in x_col
            value_counts = df[x_col].value_counts().rename_axis(x_col).reset_index(name='Count')
            
            # Limit to top N categories if specified
            plot_data = value_counts.head(top_n) if top_n else value_counts
            
            # Determine bar colors based on highlighting options
            colors = (highlight_bars_colors(highlight_top_n, highlight_low_n, len(plot_data)) 
                    if highlight_top_n or highlight_low_n else self.color)

            # Create bars with custom hover text
            fig.add_trace(
                go.Bar(
                    y=plot_data[x_col],
                    x=plot_data['Count'],
                    orientation='h',
                    marker_color=colors,
                    hovertemplate=(
                        f"<b>{x_col}</b>: " + "%{y}<br>" +
                        f"Count: " + "%{x:,.0f}<br>" +
                        "<extra></extra>"
                    )
                )
            )

        else:
            # Sort data by y_col values
            plot_data = df.sort_values(y_col, ascending=False)
            if top_n:
                plot_data = plot_data.head(top_n)
            
            # Determine bar colors based on highlighting options
            colors = (highlight_bars_colors(highlight_top_n, highlight_low_n, len(plot_data))
                    if highlight_top_n or highlight_low_n else self.color)

            # Create bars with custom hover text
            fig.add_trace(
                go.Bar(
                    y=plot_data[x_col],
                    x=plot_data[y_col],
                    orientation='h',
                    marker_color=colors,
                    hovertemplate=(
                        f"<b>{x_col}</b>: " + "%{y}<br>" +
                        f"{y_col}: " + "%{x:,.2f}<br>" +
                        "<extra></extra>"
                    )
                )
            )

        # Add mean reference line if requested
        if add_hline:
            mean_value = plot_data[y_col].mean() if y_col else plot_data['Count'].mean()
            fig.add_vline(
                x=mean_value,
                line_color="grey",
                line_dash="dash",
                line_width=2,
            )

        # Get the base configuration
        layout_config = self._get_base_layout_config(title, subtitle)

        # Update base configuration with specific settings
        layout_config.update({
            'xaxis_title': y_col if y_col else "Count", # Set x-axis title to column name or default
            'yaxis_title': x_col,   # Set y-axis title to column name
            'yaxis_autorange': "reversed"  # Show categories from top to bottom
        })

        # Apply the combined layout configuration
        fig.update_layout(**layout_config)

        # Add optional footer
        if footer is not None:
          add_footer(fig, footer, font_family=self.font_family)

        return fig
    
    def plot_dot(
        self,
        df: pd.DataFrame,
        x_col: str,
        y_col: str,
        title: str = "How are the categories distributed?",
        subtitle: str = "Dot plot of categories",
        footer: str = None,
        add_hline_at: tuple[str, float] = None,  # (label, value)
        top_n: int = None,
        highlight_top_n: tuple[int, str] = None,  # (n, hex_color)
        highlight_low_n: tuple[int, str] = None   # (n, hex_color)
    ) -> go.Figure:
        """
        Create a dot plot showing values as dots with connecting lines to x-axis.

        This plot shows values as dots above their categories, with vertical lines 
        connecting each dot to its category on the x-axis. Can highlight highest/lowest
        values with different colors and show a reference line at a specific value.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot
        x_col : str
            Column name for categories on x-axis
        y_col : str
            Column name for values shown as dot heights
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title
        footer : str, optional
            Text to show at bottom of plot
        add_hline_at : tuple[str, float], optional
            Reference line (label, value) to add
        top_n : int, optional
            Number of dots to show, ordered by value
        highlight_top_n : tuple[int, str], optional
            (number, color) for highlighting highest values
        highlight_low_n : tuple[int, str], optional
            (number, color) for highlighting lowest values

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive dot plot figure
        """
        check_data(df, x_col, y_col)

        # Sort values in descending order and limit to top_n if specified
        plot_data = df.sort_values(y_col, ascending=False)
        if top_n:
            plot_data = plot_data.head(top_n)
        
        # Get colors for dots based on highlighting options
        colors = (highlight_bars_colors(highlight_top_n, highlight_low_n, len(plot_data))
                if highlight_top_n or highlight_low_n else self.color)

        # Create figure and add dots with hover information
        fig = go.Figure()
        fig.add_trace(
          go.Scatter(
              x=plot_data[x_col],
              y=plot_data[y_col],
              mode='markers+text',
              marker=dict(
                  color=colors,
                  size=18
              ),
              text=plot_data[y_col].round(1),
              textposition='top center',
              cliponaxis=False,  # Keep the label of the highest dot visible
              hovertemplate=(
                  f"<b>{x_col}</b>: " + "%{x}<br>" +
                  f"{y_col}: " + "%{y:,.2f}<br>" +
                  "<extra></extra>"
              )
          )
        )

        # Add vertical connecting lines between dots and x-axis
        for i, row in plot_data.iterrows():
          fig.add_shape(
              type='line',
              x0=row[x_col],
              x1=row[x_col],
              y0=0,
              y1=row[y_col],
              line=dict(color='lightgrey', width=2),
              layer="below",
          )

        # Add optional reference line with label
        if add_hline_at is not None:
          fig.add_hline(
              y=add_hline_at[-1],
              line=dict(color='grey', dash='dot', width=0.5),
              annotation_text=f'{add_hline_at[0]}: {add_hline_at[-1]:.1f}',
              annotation_position='top right', 
              layer="below",
          )

        # Get the base configuration
        layout_config = self._get_base_layout_config(title, subtitle)

        # Update base configuration with specific settings
        layout_config.update({
            'yaxis_title': "",
            'yaxis_visible': False,  # Hide y-axis
            'xaxis_title': "",
            'xaxis_showline': True,
            'xaxis_linecolor': 'lightgrey',
            'xaxis_linewidth': 2,
            'xaxis_type': 'category',
            'margin': dict(t=100, pad=0)  # Override base margin settings
        })

        # Apply the combined layout configuration
        fig.update_layout(**layout_config)

        # Add optional footer
        if footer is not None:
          add_footer(fig, footer, font_family=self.font_family)

        return fig

    def _palette(self) -> list[str]:
        """List the instance color and the category colors, without one that looks like it."""
        others = CATEGORY_COLORS
        if re.fullmatch(r"#[0-9A-Fa-f]{6}", self.color):
            own = px.colors.hex_to_rgb(self.color)
            distance = {color: np.linalg.norm(np.subtract(own, px.colors.hex_to_rgb(color))) for color in others}
            nearest = min(distance, key=distance.get)
            if distance[nearest] < 70:
                others = [color for color in others if color != nearest]
        return [self.color, *others]

    def _fold_categories(self, categories: list) -> dict:
        """
        Map each category to its label, and those without a color of their own to "Other".

        Expects the most important categories first. A single one left over keeps its
        label, as grey then still identifies it.
        """
        labels = {category: category_label(category) for category in categories}
        limit = len(self._palette())
        folded = list(categories)[limit:]
        if len(folded) > 1:
            labels.update({category: f"Other ({len(folded)} categories)" for category in folded})
        return labels

    def _category_colors(self, categories: list) -> dict:
        """
        Assign a color to each category: the instance color first, then a fixed palette.

        Categories beyond the palette are grey, since more hues cannot be told apart.
        """
        palette = self._palette()
        return {
            category: palette[i] if i < len(palette) else NEUTRAL_COLOR
            for i, category in enumerate(categories)
        }

    def _color_groups(self, df: pd.DataFrame, color_col: str = None) -> tuple:
        """
        Split the rows of a scatter figure into traces, one per color.

        Returns the name, row positions and marker of each trace, then the text of the color
        column for every row, and the template that shows it as customdata[1].
        """
        rows = [(None, np.arange(len(df)), dict(color=self.color))]
        color_name = ""
        if color_col is not None:
            values = df[color_col].reset_index(drop=True)
            if pd.api.types.is_numeric_dtype(values) and values.nunique() > 10:
                rows = [(None, np.arange(len(df)), dict(
                    color=values.astype(float), colorscale='Viridis', colorbar_title=str(color_col)
                ))]
            else:
                labels = self._fold_categories(values.value_counts().index)
                names = values.map(labels).astype(object).where(values.notna(), "No value")
                order = list(dict.fromkeys(labels.values())) + (["No value"] if values.isna().any() else [])
                colors = self._category_colors([name for name in order if name != "No value"])
                symbols = ['circle', 'diamond', 'square', 'triangle-up', 'cross', 'star', 'triangle-down', 'x']
                rows = [
                    (name, np.flatnonzero(names == name),
                     dict(color=colors.get(name, NEUTRAL_COLOR), symbol=symbols[i % len(symbols)]))
                    for i, name in enumerate(order)
                ]
            color_name = f"<b>{color_col}</b>: " + "%{customdata[1]}<br>"
        shown = (["" for _ in range(len(df))] if color_col is None
                 else [category_label(value) if pd.notna(value) else "No value" for value in df[color_col]])
        return rows, shown, color_name

    def _apply_layout(
        self, fig: go.Figure, title: str, subtitle: str, footer: str, legend_gap: int = 5, **settings
    ) -> go.Figure:
        """
        Apply the base layout, plot-specific settings and optional footer.

        With showlegend=True, puts the legend between the title and the plot, legend_gap
        pixels above the plot, and makes room for the rows it needs.
        """
        layout_config = self._get_base_layout_config(title, subtitle)
        layout_config.update(margin_t=100)
        layout_config.update(settings)
        height = layout_config['height']
        layout_config.update(title_y=1 - 35 / height, title_yanchor='top')

        if layout_config['showlegend']:
            names = [trace.name for trace in fig.data if trace.name and trace.showlegend is not False]
            entry_width = max(map(len, names), default=0) * 7.5 + 50
            per_row = max(int((self.width - 160) / entry_width), 1)
            margin_top = 85 + int(np.ceil(len(names) / per_row)) * 20 + legend_gap
            layout_config.update(
                margin_t=margin_top,
                legend=dict(
                    orientation='h',
                    x=0.5,
                    xanchor='center',
                    y=1 + legend_gap / max(height - margin_top - 110, 50),
                    yanchor='bottom',
                ),
            )
        fig.update_layout(**layout_config)
        if footer is not None:
            add_footer(fig, footer, font_family=self.font_family)
        return fig

    def plot_split_violin(
        self,
        df: pd.DataFrame,
        x_col: str,
        y_col: str,
        split_col: str,
        title: str = "How do the two groups compare?",
        subtitle: str = "Distribution of each category, split by group",
        footer: str = None,
        order: list = None
    ) -> go.Figure:
        """
        Create split violins that compare the distributions of two groups back to back.

        The number of rows behind each half is shown under its category, unless there are
        too many categories for the width of the figure. Curves are
        smoothed estimates, so treat those with few rows with care.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot, one row per observation
        x_col : str
            Column name for categories on x-axis
        y_col : str
            Column name for the numerical values
        split_col : str
            Column name with exactly two groups
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title
        footer : str, optional
            Text to show at bottom of plot
        order : list, optional
            Categories to show, in order. If None, shows all, sorted

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive split violin figure

        Raises
        ------
        ValueError
            If split_col does not have exactly two groups, or is also x_col
        """
        check_data(df, x_col, y_col, split_col)
        if split_col == x_col:
            raise ValueError("split_col and x_col must be different columns")
        data = df[[x_col, y_col, split_col]].dropna()
        groups = ordered_categories(data[split_col])
        if len(groups) != 2:
            raise ValueError(f"'{split_col}' must have exactly 2 groups, found {len(groups)}")
        categories = ordered_categories(data[x_col], order)

        fig = go.Figure()
        for group, side, color in zip(groups, ("negative", "positive"), (NEUTRAL_COLOR, self.color)):
            in_legend = False
            for category in categories:
                values = data.loc[(data[split_col] == group) & (data[x_col] == category), y_col]
                if values.empty:
                    continue
                fig.add_trace(
                    go.Violin(
                        x=[category_label(category)] * len(values),
                        y=values,
                        name=category_label(group),
                        legendgroup=str(group),
                        showlegend=not in_legend,
                        side=side,
                        width=0.8,
                        spanmode='hard',             # No tails past the real data
                        scalegroup=str(category),    # Both halves share a width scale
                        meanline_visible=True,
                        points=False,
                        line_color=color,
                        hoveron='violins',
                    )
                )
                in_legend = True

        # Show the sample size of each half under its category, if there is room
        has_room = (self.width - 160) / max(len(categories), 1) >= 45
        counts = data.groupby([x_col, split_col], observed=True).size()
        labels = [
            category_label(category) + ("<br><sup>" + " | ".join(
                f"{category_label(group)}: n={counts.get((category, group), 0):,}" for group in groups
            ) + "</sup>" if has_room else "")
            for category in categories
        ]

        return self._apply_layout(
            fig, title, subtitle, footer,
            showlegend=True,
            violinmode='overlay',
            xaxis_type='category',
            xaxis_range=[-0.5, len(categories) - 0.5],  # Keep the outer halves visible
            xaxis_categoryorder='array',
            xaxis_categoryarray=[category_label(c) for c in categories],
            xaxis_tickvals=[category_label(c) for c in categories],
            xaxis_ticktext=labels,
            yaxis_title=y_col,
        )

    def plot_waffle(
        self,
        df: pd.DataFrame,
        x_col: str,
        y_col: str = None,
        title: str = "What share does each category have?",
        subtitle: str = "One square is 1% of the total",
        footer: str = None,
        num_cols: int = None
    ) -> go.Figure:
        """
        Create a waffle chart with one grid of 100 squares per category.

        Percentages are rounded so that they always sum to 100. Works best with five
        categories or fewer.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot
        x_col : str
            Column name for categories
        y_col : str, optional
            Column name for values to sum per category. If None, counts rows
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title
        footer : str, optional
            Text to show at bottom of plot
        num_cols : int, optional
            Number of waffles per row. If None, uses up to 5

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive waffle figure

        Raises
        ------
        ValueError
            If a category total is negative or all are zero
        """
        check_data(df, x_col, y_col)
        if y_col is not None:
            df = df.dropna(subset=[y_col])
        groups = df.groupby(x_col, observed=True)
        totals = (groups.size() if y_col is None else groups[y_col].sum()).sort_values(ascending=False)
        check_part_to_whole(totals)
        percentages = whole_percentages(totals)

        num_cols = num_cols or min(len(totals), 5)
        num_rows = identify_num_rows(totals.index, num_cols)

        # Wrap the names to the width of a waffle, and make room for the extra lines
        waffle_width = (self.width - 160) / num_cols
        names = [category_label(name) for name in totals.index]
        shares = ["<1%" if pct == 0 and total > 0 else f"{pct}%" for pct, total in zip(percentages, totals)]
        labels = [
            "<br>".join(textwrap.wrap(f"{name} ({share})", max(int(waffle_width * 0.9 / 8.5), 8)))
            for name, share in zip(names, shares)
        ]
        label_height = (max(label.count("<br>") for label in labels) + 1) * 19
        margin_top = 90 + label_height

        # Shrink the figure if square waffles would leave it half empty, and grow it if
        # several rows of them would become tiny
        fixed_height = label_height * (num_rows - 1) + margin_top + 110
        smallest = num_rows * min(waffle_width, 100) + fixed_height
        height = int(min(waffle_width * num_rows + fixed_height, max(self.height, smallest)))
        fig = make_subplots(
            rows=num_rows,
            cols=num_cols,
            subplot_titles=labels,
            horizontal_spacing=0.2 / num_cols,
            vertical_spacing=min((label_height + 15) / (height - margin_top - 110), 0.5 / max(num_rows - 1, 1)),
        )

        for index, (name, pct) in enumerate(zip(names, percentages)):
            row, col = index // num_cols + 1, index % num_cols + 1
            fig.add_trace(
                go.Heatmap(
                    z=(np.arange(100) < pct).astype(int).reshape(10, 10),  # Fills from the bottom up
                    zmin=0,
                    zmax=1,
                    colorscale=[[0, EMPTY_COLOR], [1, self.color]],
                    showscale=False,
                    xgap=min(max(waffle_width / 60, 1), 3),
                    ygap=min(max(waffle_width / 60, 1), 3),
                    name=name,
                    hovertemplate=(
                        f"<b>{x_col}</b>: {name}<br>" +
                        f"{y_col or 'Count'}: {totals.iloc[index]:,.2f}<br>" +
                        f"Share: {shares[index]}<extra></extra>"
                    ),
                ),
                row=row,
                col=col,
            )

        fig.update_annotations(font_size=14)
        self._apply_layout(fig, title, subtitle, footer, height=height, margin_t=margin_top)
        fig.update_xaxes(visible=False, constrain='domain')
        fig.update_yaxes(visible=False, constrain='domain', constraintoward='top')
        # Keep the squares square in every subplot
        for trace in fig.data:
            axis = 'yaxis' + trace.yaxis[1:]
            fig.layout[axis].scaleanchor = trace.xaxis
        return fig

    def plot_heatmap_with_totals(
        self,
        df: pd.DataFrame,
        x_col: str,
        y_col: str,
        value_col: str = None,
        title: str = "Where are the values concentrated?",
        subtitle: str = "Heatmap with row and column totals",
        footer: str = None,
        x_order: list = None,
        y_order: list = None,
        colorscale: str = "Viridis"
    ) -> go.Figure:
        """
        Create a heatmap with bars on the top and right for the column and row totals.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot
        x_col : str
            Column name for categories on x-axis
        y_col : str
            Column name for categories on y-axis
        value_col : str, optional
            Column name for values to sum per cell. If None, counts rows
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title
        footer : str, optional
            Text to show at bottom of plot
        x_order, y_order : list, optional
            Categories to show, in order, such as the days of the week. If None,
            shows all, sorted
        colorscale : str or list, optional
            Colorscale of the cells. A sequential one suits totals, so this does not
            default to the diverging colorscale of the Visualizer

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive heatmap figure. Totals cover only the categories shown
        """
        check_data(df, x_col, y_col, value_col)
        groups = df.groupby([y_col, x_col], observed=True)
        cells = (groups.size() if value_col is None else groups[value_col].sum()).unstack(fill_value=0)
        cells = cells.reindex(
            index=ordered_categories(df[y_col], y_order),
            columns=ordered_categories(df[x_col], x_order),
            fill_value=0,
        )
        x_labels = [category_label(c) for c in cells.columns]
        y_labels = [category_label(c) for c in cells.index]
        measure = value_col or "Count"

        fig = make_subplots(
            rows=2,
            cols=2,
            specs=[[{}, None], [{}, {}]],
            shared_xaxes=True,
            shared_yaxes=True,
            column_widths=[0.85, 0.15],
            row_heights=[0.2, 0.8],
            horizontal_spacing=0.01,
            vertical_spacing=0.02,
        )
        fig.add_trace(
            go.Heatmap(
                z=cells.to_numpy(),
                x=x_labels,
                y=y_labels,
                colorscale=colorscale,
                xgap=1,
                ygap=1,
                colorbar=dict(title=measure, len=0.8, y=0, yanchor='bottom'),
                hovertemplate=(
                    f"<b>{y_col}</b>: " + "%{y}<br>" +
                    f"<b>{x_col}</b>: " + "%{x}<br>" +
                    f"{measure}: " + "%{z:,}<extra></extra>"
                ),
            ),
            row=2,
            col=1,
        )
        fig.add_trace(
            go.Bar(
                x=x_labels,
                y=cells.sum(axis=0).to_numpy(),
                marker_color=NEUTRAL_COLOR,
                hovertemplate=f"<b>{x_col}</b>: " + "%{x}<br>" + f"{measure}: " + "%{y:,}<extra></extra>",
            ),
            row=1,
            col=1,
        )
        fig.add_trace(
            go.Bar(
                x=cells.sum(axis=1).to_numpy(),
                y=y_labels,
                orientation='h',
                marker_color=NEUTRAL_COLOR,
                hovertemplate=f"<b>{y_col}</b>: " + "%{y}<br>" + f"{measure}: " + "%{x:,}<extra></extra>",
            ),
            row=2,
            col=2,
        )

        self._apply_layout(fig, title, subtitle, footer, bargap=0.1)
        fig.update_xaxes(ticks="", showline=False, zeroline=False, tickfont_family=self.font_family)
        fig.update_yaxes(ticks="", showline=False, zeroline=False, tickfont_family=self.font_family)
        fig.update_xaxes(type='category', col=1)
        fig.update_xaxes(title_text=x_col, title_font_family=self.font_family, row=2, col=1)
        fig.update_yaxes(type='category', autorange='reversed', row=2)
        fig.update_yaxes(title_text=y_col, title_font_family=self.font_family, row=2, col=1)
        # Keep these ticks away from the category labels below the heatmap
        fig.update_xaxes(nticks=3, side='top', row=2, col=2)
        fig.update_yaxes(nticks=3, row=1, col=1)
        return fig

    def plot_stream(
        self,
        df: pd.DataFrame,
        date_col: str,
        category_col: str,
        value_col: str,
        title: str = "How do the categories change over time?",
        subtitle: str = "Layer thickness is the value of each category",
        footer: str = None,
        freq: str = "MS"
    ) -> go.Figure:
        """
        Create a stream plot of category totals over time.

        Layers are stacked around a center line, which shows the overall flow but not
        exact values. Hover to read those. With more categories than colors, the smallest
        ones are added up as "Other".

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot
        date_col : str
            Column name for dates
        category_col : str
            Column name for categories, one layer each
        value_col : str
            Column name for values to sum per period and category
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title
        footer : str, optional
            Text to show at bottom of plot
        freq : str, optional
            Pandas frequency of the periods (default: "MS", monthly)

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive stream figure

        Raises
        ------
        ValueError
            If a period total of a category is negative, or there is only one period
        """
        check_data(df, date_col, category_col, value_col)
        dates = pd.to_datetime(df[date_col])
        table = (
            df.assign(**{date_col: dates})
            .groupby([pd.Grouper(key=date_col, freq=freq), category_col], observed=True)[value_col]
            .sum()
            .unstack(fill_value=0)
            .asfreq(freq, fill_value=0)
        )
        check_part_to_whole(table.sum(), table)
        if len(table) < 2:
            raise ValueError(f"A stream needs at least 2 periods, found {len(table)} with freq='{freq}'")
        table = table[table.sum().sort_values(ascending=False).index]
        labels = self._fold_categories(table.columns)
        table = table.T.groupby([labels[c] for c in table.columns], sort=False).sum().T
        colors = self._category_colors(table.columns)

        # Stack upwards from a baseline that centers the total on zero
        baseline = -table.sum(axis=1) / 2
        tops = table.cumsum(axis=1).add(baseline, axis=0)

        # Curves would bulge where a category stays at zero, so use straight lines then
        stays_at_zero = ((table == 0) & (table.shift() == 0)).any(axis=None)
        shape = dict(shape='linear') if stays_at_zero else dict(shape='spline', smoothing=0.8)
        line = dict(color='white', width=1, **shape)
        pixels = table.max() / table.sum(axis=1).max() * (self.height - 250)

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=table.index, y=baseline, mode='lines', line=line,
                                 showlegend=False, hoverinfo='skip'))
        for category in table.columns:
            fig.add_trace(
                go.Scatter(
                    x=table.index,
                    y=tops[category],
                    mode='lines',
                    # A white outline would hide a very thin layer
                    line=line if pixels[category] > 4 else {**line, 'color': colors[category], 'width': 2},
                    fill='tonexty',
                    fillcolor=colors[category],
                    name=category,
                    customdata=table[category],
                    hovertemplate=f"{category}: " + "%{customdata:,.2f}<extra></extra>",
                )
            )

        return self._apply_layout(
            fig, title, subtitle, footer,
            showlegend=True,
            hovermode='x unified',
            yaxis_visible=False,
        )

    def plot_treemap_bar(
        self,
        df: pd.DataFrame,
        bar_col: str,
        category_col: str,
        tile_col: str,
        value_col: str,
        title: str = "How do the totals break down?",
        subtitle: str = "Bar length is the total, tiles show what it is made of",
        footer: str = None,
        order: list = None
    ) -> go.Figure:
        """
        Create horizontal bars made of stacked categories, each filled with treemap tiles.

        Shows the total per bar, the share of each category and the mix inside it. With
        more categories than colors, the smallest ones share a segment called "Other".

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot
        bar_col : str
            Column name for the bars, such as a year
        category_col : str
            Column name for the stacked categories
        tile_col : str
            Column name for the tiles inside each category
        value_col : str
            Column name for values to sum per tile
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title
        footer : str, optional
            Text to show at bottom of plot
        order : list, optional
            Bars to show, in order from the top. If None, shows all, sorted

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive treemap bar figure

        Raises
        ------
        ValueError
            If a tile total is negative
        """
        check_data(df, bar_col, category_col, tile_col, value_col)
        bars = ordered_categories(df[bar_col], order)
        data = df[df[bar_col].isin(bars)]
        tiles = data.groupby([bar_col, category_col, tile_col], observed=True)[value_col].sum()
        check_part_to_whole(tiles)
        tiles = tiles[tiles > 0].sort_values(ascending=False).reset_index()
        totals = tiles.groupby(bar_col, observed=True)[value_col].sum().reindex(bars, fill_value=0)
        categories = tiles.groupby(category_col, observed=True)[value_col].sum().sort_values(ascending=False).index
        labels = self._fold_categories(categories)
        segments = list(dict.fromkeys(labels.values()))
        colors = self._category_colors(segments)
        tiles['_segment'] = [labels[category] for category in tiles[category_col]]

        # Lay tiles out in approximate pixels, so that they look square on screen
        x_scale = (self.width - 160) / totals.max()
        y_scale = (self.height - 180) / len(bars)
        bar_height = 0.8

        rows = []
        for position, bar in enumerate(bars):
            start = 0
            for label in segments:
                segment = tiles[(tiles[bar_col] == bar) & (tiles['_segment'] == label)]
                if segment.empty:
                    continue
                size = segment[value_col].sum()
                layout = squarify(segment[value_col].tolist(), 0, 0, size * x_scale, bar_height * y_scale)
                for (x, y, width, height), name, category, value in zip(
                    layout, segment[tile_col], segment[category_col], segment[value_col]
                ):
                    rows.append({
                        'segment': label,
                        'category': category_label(category),
                        'name': category_label(name),
                        'value': value,
                        'bar': category_label(bar),
                        'share': value / totals[bar],
                        'left': start + x / x_scale,
                        'width': width / x_scale,
                        'middle': position - bar_height / 2 + (y + height / 2) / y_scale,
                        'height': height / y_scale,
                    })
                start += size
        layout = pd.DataFrame(rows)

        fig = go.Figure()
        for label in segments:
            part = layout[layout['segment'] == label]
            fig.add_trace(
                go.Bar(
                    base=part['left'],
                    x=part['width'],
                    y=part['middle'],
                    width=part['height'],
                    orientation='h',
                    marker=dict(color=colors[label], line=dict(color='white', width=1.5)),
                    name=label,
                    text=part['name'],
                    textposition='inside',
                    insidetextanchor='middle',
                    textangle=0,
                    customdata=part[['bar', 'name', 'value', 'share', 'category']],
                    hovertemplate=(
                        f"<b>{bar_col}</b>: " + "%{customdata[0]}<br>" +
                        f"{category_col}: " + "%{customdata[4]}<br>" +
                        f"{tile_col}: " + "%{customdata[1]}<br>" +
                        f"{value_col}: " + "%{customdata[2]:,.2f}<br>" +
                        "Share of bar: %{customdata[3]:.1%}<extra></extra>"
                    ),
                )
            )

        # Label each bar with its total, and leave room for the longest label
        total_labels = format_values(totals)
        label_width = max(map(len, total_labels)) * 8 + 10
        x_end = totals.max() * (1 + label_width / max(self.width - 160 - label_width, 100))
        fig.add_trace(
            go.Scatter(
                x=totals.to_numpy(),
                y=list(range(len(bars))),
                mode='text',
                text=[f" {label}" for label in total_labels],
                textposition='middle right',
                cliponaxis=False,
                showlegend=False,
                hoverinfo='skip',
            )
        )

        return self._apply_layout(
            fig, title, subtitle, footer,
            showlegend=True,
            barmode='overlay',
            uniformtext=dict(minsize=9, mode='hide'),  # Hide names that do not fit
            xaxis_title=value_col,
            xaxis_range=[0, x_end],
            yaxis_title=bar_col,
            yaxis_tickvals=list(range(len(bars))),
            yaxis_ticktext=[category_label(bar) for bar in bars],
            yaxis_range=[len(bars) - 0.5, -0.5],
        )

    def plot_dumbbell(
        self,
        df: pd.DataFrame,
        x_col: str,
        start_col: str,
        end_col: str,
        title: str = "What changed the most?",
        subtitle: str = "Change per category, biggest increase at the top",
        footer: str = None,
        increase_color: str = "#2A9D8F",
        decrease_color: str = "#E76F51",
        top_n: int = None
    ) -> go.Figure:
        """
        Create a dumbbell chart that connects a start and an end value per category.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot, one row per category
        x_col : str
            Column name for categories, shown on y-axis of plot
        start_col : str
            Column name for the start values, also used in the legend
        end_col : str
            Column name for the end values, also used in the legend
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title
        footer : str, optional
            Text to show at bottom of plot
        increase_color : str, optional
            Color of the line where the value grew (default: "#2A9D8F")
        decrease_color : str, optional
            Color of the line where the value fell (default: "#E76F51")
        top_n : int, optional
            Keep only the n categories whose value changed the most, up or down.
            If None, every category is drawn. New in version 1.4.0

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive dumbbell figure

        Raises
        ------
        ValueError
            If a category appears more than once
        """
        check_data(df, x_col, start_col, end_col)
        data = df[[x_col, start_col, end_col]].dropna()
        check_unique(data[x_col])
        data = data.assign(_change=data[end_col] - data[start_col]).sort_values('_change', ascending=False)
        if top_n:
            # Keep the biggest moves either way, then draw them by change again. The rows are
            # picked by position, so that a repeated index label does not take a row twice
            moves = data['_change'].abs().reset_index(drop=True)
            kept = moves.sort_values(ascending=False, kind='stable').index[:top_n]
            data = data.iloc[kept].sort_values('_change', ascending=False, kind='stable')
        names = data[x_col].map(category_label).astype(object)

        fig = go.Figure()

        # Connect the dots, colored by direction. None breaks the line between rows
        for color, rows in ((increase_color, data['_change'] >= 0), (decrease_color, data['_change'] < 0)):
            part = data[rows]
            fig.add_trace(
                go.Scatter(
                    x=[v for s, e in zip(part[start_col], part[end_col]) for v in (s, e, None)],
                    y=[v for name in names[rows] for v in (name, name, None)],
                    mode='lines',
                    line=dict(color=color, width=5),
                    showlegend=False,
                    hoverinfo='skip',
                )
            )

        markers = (
            (start_col, dict(size=13, color='white', line=dict(color='#7A8FA6', width=3))),
            (end_col, dict(size=14, color=self.color)),
        )
        for column, marker in markers:
            fig.add_trace(
                go.Scatter(
                    x=data[column],
                    y=names,
                    mode='markers',
                    marker=marker,
                    name=str(column),
                    hovertemplate=f"<b>{x_col}</b>: " + "%{y}<br>" + f"{column}: " + "%{x:,.2f}<extra></extra>",
                )
            )

        # Show the change to the right of each row
        fig.add_trace(
            go.Scatter(
                x=data[[start_col, end_col]].max(axis=1),
                y=names,
                mode='text',
                text=[f"    {label}" for label in format_values(data['_change'], signed=True)],
                textposition='middle right',
                cliponaxis=False,
                showlegend=False,
                hoverinfo='skip',
            )
        )

        return self._apply_layout(
            fig, title, subtitle, footer,
            height=max(self.height, len(data) * 28 + 200),
            showlegend=True,
            xaxis_showgrid=True,
            yaxis_type='category',
            yaxis_categoryorder='array',
            yaxis_categoryarray=names.tolist(),
            yaxis_autorange='reversed',
        )

    def plot_tornado(
        self,
        df: pd.DataFrame,
        x_col: str,
        low_col: str,
        high_col: str,
        baseline: float,
        title: str = "Which driver matters the most?",
        subtitle: str = "Outcome when each driver is low or high, one at a time",
        footer: str = None,
        top_n: int = None
    ) -> go.Figure:
        """
        Create a tornado chart of how far each driver moves an outcome from its baseline.

        Drivers are sorted by swing, the distance between their two outcomes.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot, one row per driver
        x_col : str
            Column name for drivers, shown on y-axis of plot
        low_col : str
            Column name for the outcome when the driver is low
        high_col : str
            Column name for the outcome when the driver is high
        baseline : float
            Outcome when no driver changes
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title
        footer : str, optional
            Text to show at bottom of plot
        top_n : int, optional
            Keep only the n drivers with the biggest swing. If None, every driver is
            drawn. New in version 1.4.0

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive tornado figure

        Raises
        ------
        ValueError
            If a driver appears more than once
        """
        check_data(df, x_col, low_col, high_col)
        data = df[[x_col, low_col, high_col]].dropna().reset_index(drop=True)  # Labels can repeat
        check_unique(data[x_col])
        swing = (data[high_col] - data[low_col]).abs()
        data = data.loc[swing.sort_values(ascending=False).index]
        if top_n:
            data = data.head(top_n)
        names = data[x_col].map(category_label).astype(object)

        low, high = data[low_col].to_numpy(dtype=float), data[high_col].to_numpy(dtype=float)

        # Low and high can be on the same side of the baseline. Draw the longer bar
        # behind the shorter one, so that both stay visible
        low_is_longer = np.abs(low - baseline) >= np.abs(high - baseline)
        values = np.append(np.concatenate([low, high]), baseline)
        scale = np.abs(values - baseline).max()

        fig = go.Figure()
        for is_low in (low_is_longer, ~low_is_longer):
            outcome = np.where(is_low, low, high)
            fig.add_trace(
                go.Bar(
                    base=baseline,
                    x=outcome - baseline,
                    y=names,
                    orientation='h',
                    marker_color=[NEUTRAL_COLOR if flag else self.color for flag in is_low],
                    showlegend=False,
                    text=format_values(outcome, scale=scale),
                    textposition='outside',
                    cliponaxis=False,
                    customdata=[
                        (low_col if flag else high_col, label)
                        for flag, label in zip(is_low, format_values(outcome, scale=scale))
                    ],
                    hovertemplate=(
                        f"<b>{x_col}</b>: " + "%{y}<br>" +
                        "%{customdata[0]}: %{customdata[1]}<extra></extra>"
                    ),
                )
            )
        # Each trace mixes both colors, so the legend needs its own entries
        for column, color in ((low_col, NEUTRAL_COLOR), (high_col, self.color)):
            fig.add_trace(go.Bar(x=[None], y=[None], orientation='h', marker_color=color, name=str(column)))

        # Leave room for the labels at both ends
        label_width = max(len(label) for label in format_values(values, scale=scale)) * 7 + 10
        pad = np.ptp(values) * label_width / max(self.width - 200 - 2 * label_width, 100) or 1
        fig.add_vline(
            x=baseline,
            line_color="grey",
            line_width=1,
            annotation_text=f"Baseline: {format_values([baseline], scale=scale)[0]}",
            annotation_position="top",
        )

        return self._apply_layout(
            fig, title, subtitle, footer,
            height=max(self.height, len(data) * 28 + 200),
            showlegend=True,
            legend_gap=25,  # Room for the baseline label
            barmode='overlay',
            xaxis_range=[values.min() - pad, values.max() + pad],
            yaxis_type='category',
            yaxis_categoryorder='array',
            yaxis_categoryarray=names.tolist(),
            yaxis_autorange='reversed',
        )

    def plot_sunburst(
        self,
        df: pd.DataFrame,
        path_cols: list[str],
        value_col: str = None,
        title: str = "What is each level made of?",
        subtitle: str = "Share of parent, from the center outwards",
        footer: str = None
    ) -> go.Figure:
        """
        Create a sunburst that shows a hierarchy as rings. Click a wedge to zoom in.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot
        path_cols : list of str
            Column names of the hierarchy, from the center outwards
        value_col : str, optional
            Column name for values to sum per wedge. If None, counts rows
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title
        footer : str, optional
            Text to show at bottom of plot

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive sunburst figure

        Raises
        ------
        ValueError
            If a wedge total is negative
        """
        path_cols = [path_cols] if isinstance(path_cols, str) else list(path_cols)
        check_data(df, *path_cols, value_col)
        groups = df.groupby(path_cols, observed=True)
        measure = value_col or 'Count'
        wedges = groups.size() if value_col is None else groups[value_col].sum()
        check_part_to_whole(wedges)
        wedges = wedges[wedges > 0].rename('_value').reset_index()
        # Text labels make Plotly treat numbers such as years as categories
        for column in path_cols:
            wedges[column] = wedges[column].map(category_label).astype(object)

        top = path_cols[0]
        totals = wedges.groupby(top)['_value'].sum().sort_values(ascending=False)
        fig = px.sunburst(
            wedges,
            path=path_cols,
            values='_value',
            color=top,
            color_discrete_map=self._category_colors(totals.index),
        )
        fig.update_traces(
            labels=["<br>".join(textwrap.wrap(label, 16)) for label in fig.data[0].labels],
            textinfo='label+percent parent',
            marker_line=dict(color='white', width=1.5),
            hovertemplate=(
                "<b>%{label}</b><br>" +
                f"{measure}: " + "%{value:,.2f}<br>" +
                "Share of parent: %{percentParent:.1%}<extra></extra>"
            ),
        )
        return self._apply_layout(fig, title, subtitle, footer, uniformtext=dict(minsize=9, mode='hide'))

    def plot_raincloud(
        self,
        df: pd.DataFrame,
        x_col: str,
        y_col: str,
        title: str = "How are the values distributed?",
        subtitle: str = "Shape, box plot and every data point",
        footer: str = None,
        order: list = None
    ) -> go.Figure:
        """
        Create horizontal rainclouds: a density curve, a box plot and the raw points.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot, one row per observation
        x_col : str
            Column name for categories, shown on y-axis of plot
        y_col : str
            Column name for the numerical values, shown on x-axis of plot
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title
        footer : str, optional
            Text to show at bottom of plot
        order : list, optional
            Categories to show, in order from the top. If None, shows all, sorted

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive raincloud figure
        """
        check_data(df, x_col, y_col)
        data = df[[x_col, y_col]].dropna()
        categories = ordered_categories(data[x_col], order)

        fig = go.Figure()
        for category in categories:
            values = data.loc[data[x_col] == category, y_col]
            fig.add_trace(
                go.Violin(
                    x=values,
                    y=[category_label(category)] * len(values),
                    orientation='h',
                    side='positive',             # Cloud above the line
                    spanmode='hard',             # No tails past the real data
                    width=1.1,
                    box=dict(visible=True, width=0.2, fillcolor='white', line=dict(color='#444444', width=1.5)),
                    points='all',
                    pointpos=-0.35,              # Rain below the line
                    jitter=0.3,
                    marker=dict(size=4, opacity=0.35, color=self.color),
                    line_color=self.color,
                    name=category_label(category),
                )
            )

        counts = data[x_col].value_counts()
        return self._apply_layout(
            fig, title, subtitle, footer,
            height=max(self.height, len(categories) * 55 + 200),
            xaxis_title=y_col,
            yaxis_type='category',
            yaxis_categoryorder='array',
            yaxis_categoryarray=[category_label(c) for c in reversed(categories)],
            yaxis_tickvals=[category_label(c) for c in categories],
            yaxis_ticktext=[f"{category_label(c)}<br><sup>n={counts.get(c, 0):,}</sup>" for c in categories],
        )

    def plot_scatter_density(
        self,
        df: pd.DataFrame,
        x_col: str,
        y_col: str,
        title: str = "Where do the points concentrate?",
        subtitle: str = "Every point, over the number of points per hexagon",
        footer: str = None,
        num_hexes: int = 40,
        point_size: int = 3,
        point_opacity: float = 0.05
    ) -> go.Figure:
        """
        Create a scatter plot over hexagonal bins, for data with too many points to tell apart.

        Hexagons are shaded on a log scale. The result depends on their size, so compare
        a few values of num_hexes.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot, one row per point
        x_col : str
            Column name for values on x-axis
        y_col : str
            Column name for values on y-axis
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title
        footer : str, optional
            Text to show at bottom of plot
        num_hexes : int, optional
            Number of hexagons across the plot (default: 40)
        point_size : int, optional
            Size of the points in pixels (default: 3)
        point_opacity : float, optional
            Opacity of the points (default: 0.05). Raise it for smaller data, lower it if
            the points hide the hexagons

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive scatter figure with a density layer

        Raises
        ------
        ValueError
            If the columns are the same, not numerical or without complete rows
        """
        check_data(df, x_col, y_col)
        if x_col == y_col:
            raise ValueError("x_col and y_col must be different columns")
        for column in (x_col, y_col):
            if not pd.api.types.is_numeric_dtype(df[column]):
                raise ValueError(f"'{column}' must be numerical")
        data = df[[x_col, y_col]].replace([np.inf, -np.inf], np.nan).dropna()
        if data.empty:
            raise ValueError("There is nothing to show, no row has both values")
        x, y = data[x_col].to_numpy(dtype=float), data[y_col].to_numpy(dtype=float)
        margin = dict(l=90, r=130, t=100, b=90 if footer is None else 110)

        # Fix the axis ranges, so that the hexagons are regular on screen
        x_pad, y_pad = (np.ptp(x) or 1) * 0.04, (np.ptp(y) or 1) * 0.04
        x_range, y_range = [x.min() - x_pad, x.max() + x_pad], [y.min() - y_pad, y.max() + y_pad]
        hex_width = (x_range[1] - x_range[0]) / num_hexes
        hex_pixels = (self.width - margin['l'] - margin['r']) / num_hexes
        pixel_height = (y_range[1] - y_range[0]) / (self.height - margin['t'] - margin['b'])
        row_height = np.sqrt(3) * hex_pixels * pixel_height
        center_x, center_y, counts = hexbin(x, y, hex_width, row_height)

        # Shade by log count. A trace has one fill color, so use one trace per shade
        shades = px.colors.sample_colorscale('Greys', np.linspace(0.15, 0.95, 12))
        log_counts = np.log10(counts)
        log_max = max(log_counts.max(), 1)
        shade_index = np.round(log_counts / log_max * (len(shades) - 1)).astype(int)
        corner_x = np.array([0, 0.5, 0.5, 0, -0.5, -0.5, 0]) * hex_width
        corner_y = np.array([2, 1, -1, -2, -1, 1, 2]) / 6 * row_height

        fig = go.Figure()
        for index in np.unique(shade_index):
            hexes = shade_index == index
            # NaN separates the outlines of the hexagons
            outline_x = np.column_stack([center_x[hexes][:, None] + corner_x, np.full(hexes.sum(), np.nan)])
            outline_y = np.column_stack([center_y[hexes][:, None] + corner_y, np.full(hexes.sum(), np.nan)])
            fig.add_trace(
                go.Scatter(
                    x=outline_x.ravel(),
                    y=outline_y.ravel(),
                    mode='lines',
                    line=dict(color=shades[index], width=0.5),
                    fill='toself',
                    fillcolor=shades[index],
                    hoverinfo='skip',
                )
            )

        # Invisible centers carry the hover text and the color bar
        ticks = [10 ** power for power in range(int(log_max) + 1)]
        fig.add_trace(
            go.Scatter(
                x=center_x,
                y=center_y,
                mode='markers',
                marker=dict(
                    opacity=0,
                    size=hex_pixels,
                    color=log_counts,
                    cmin=0,
                    cmax=log_max,
                    colorscale=shades,
                    colorbar=dict(
                        title='Points per<br>hexagon',
                        tickvals=np.log10(ticks),
                        ticktext=[f"{tick:,}" for tick in ticks],
                    ),
                ),
                customdata=counts,
                name='Hexagons',
                hovertemplate=(
                    "<b>%{customdata:,} points</b><br>" +
                    f"{x_col}: about " + "%{x:,.2f}<br>" +
                    f"{y_col}: about " + "%{y:,.2f}<extra></extra>"
                ),
            )
        )
        fig.add_trace(
            go.Scattergl(
                x=x,
                y=y,
                mode='markers',
                marker=dict(color=self.color, size=point_size, opacity=point_opacity),
                name='Points',
                hoverinfo='skip',
            )
        )

        return self._apply_layout(
            fig, title, subtitle, footer,
            margin_l=margin['l'],
            margin_r=margin['r'],
            margin_b=margin['b'],
            xaxis_title=x_col,
            xaxis_range=x_range,
            yaxis_title=y_col,
            yaxis_range=y_range,
        )

    def _plot_shares(
        self, names: list, counts: list, total: int, title: str, subtitle: str, footer: str, unit: str, hover: list
    ) -> go.Figure:
        """Draw horizontal bars for the share of rows that each name is found in."""
        shares = [count / total for count in counts]
        fig = go.Figure(
            go.Bar(
                x=shares,
                y=list(range(len(names))),
                orientation='h',
                marker_color=self.color,
                text=[f"{share_label(share)} ({count:,})" for share, count in zip(shares, counts)],
                textposition='outside',
                cliponaxis=False,
                customdata=list(zip(names, hover)),
                hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]}<extra></extra>",
            )
        )
        return self._apply_layout(
            fig, title, subtitle, footer,
            height=max(self.height, len(names) * 24 + 200),
            margin_r=130,  # Room for the label of the longest bar
            xaxis_title="Share of rows",
            xaxis_range=[0, max(shares)],
            xaxis_tickformat='.0%' if max(shares) >= 0.05 else '.1%',
            yaxis_title=unit,
            yaxis_tickvals=list(range(len(names))),
            yaxis_ticktext=names,
            yaxis_range=[len(names) - 0.5, -0.5],
        )

    def plot_top_words(
        self,
        df: pd.DataFrame,
        text_col: str,
        title: str = None,
        subtitle: str = None,
        footer: str = None,
        ngram: int = 1,
        top_n: int = 20,
        stopwords: list = None
    ) -> go.Figure:
        """
        Create a horizontal bar plot of the words or phrases found in the most rows.

        Counts rows instead of uses, so one row that repeats a word does not decide the
        result. Leaves out common English and Filipino words, numbers, links and mentions.
        Words are not reduced to a stem, so "deliver" and "delivery" are counted apart.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot, one text per row
        text_col : str
            Column name with the text
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title. If None, tells how many rows have text
        footer : str, optional
            Text to show at bottom of plot
        ngram : int, optional
            Number of words per phrase (default: 1). Phrases are words that stand next to
            each other in the text, and neither start nor end with a common word
        top_n : int, optional
            Number of bars to show (default: 20). If None, shows all
        stopwords : list of str, optional
            More words or phrases to leave out

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive bar plot

        Raises
        ------
        ValueError
            If no word is used in more than one row
        """
        check_data(df, text_col)
        words = WordCounts(df[text_col], ngram, stopwords)
        common, uses, total = words.most_common(top_n), words.uses(), len(words.rows)
        return self._plot_shares(
            [term for term, _ in common],
            [count for _, count in common],
            total,
            title or f"Which {words.unit}s come up the most?",
            subtitle or f"Share of the {total:,} rows with text that use each {words.unit}",
            footer,
            words.unit.capitalize(),
            [f"In {count:,} of {total:,} rows<br>Used {uses[term]:,} times" for term, count in common],
        )

    def plot_word_comparison(
        self,
        df: pd.DataFrame,
        text_col: str,
        group_col: str,
        title: str = None,
        subtitle: str = None,
        footer: str = None,
        groups: tuple = None,
        ngram: int = 1,
        top_n: int = 10,
        stopwords: list = None
    ) -> go.Figure:
        """
        Create diverging bars of the words that one group uses more than another.

        Bar length is the difference between the shares of rows that use the word. Shows
        only differences that are unlikely to be chance, at least three standard errors.
        A group that writes longer texts uses more of most words, so compare texts of
        similar length.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot, one text per row
        text_col : str
            Column name with the text
        group_col : str
            Column name with the groups
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title
        footer : str, optional
            Text to show at bottom of plot
        groups : tuple, optional
            The two groups to compare. Needed if group_col has more than two
        ngram : int, optional
            Number of words per phrase (default: 1)
        top_n : int, optional
            Most words to show per group (default: 10)
        stopwords : list of str, optional
            More words or phrases to leave out

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive bar plot, which says so if there are no clear differences

        Raises
        ------
        ValueError
            If there are not exactly two groups with text
        """
        check_data(df, text_col, group_col)
        data = df[[text_col, group_col]].dropna().reset_index(drop=True)
        found = ordered_categories(data[group_col])
        groups = found if groups is None else list(groups)
        if len(groups) != 2 or groups[0] == groups[1]:
            raise ValueError(
                f"Choose two groups of '{group_col}' to compare, such as groups={tuple(found[:2])!r}"
                if len(found) > 1 else f"'{group_col}' has only one group"
            )
        missing = [group for group in groups if group not in found]
        if missing:
            raise ValueError(f"'{group_col}' has no group {missing[0]!r}. Groups: {', '.join(map(str, found[:10]))}")

        data = data[data[group_col].isin(groups)]
        words = WordCounts(data[text_col], ngram, stopwords)
        labels = data[group_col].loc[words.labels].to_numpy()
        positions = [np.flatnonzero(labels == group) for group in groups]
        sizes = [len(position) for position in positions]
        names = [category_label(group) for group in groups]
        if not all(sizes):
            raise ValueError(f"There is nothing to compare, '{names[sizes.index(0)]}' has no text")
        counts = [words.in_rows(position) for position in positions]

        rows = []
        for term in counts[0].keys() | counts[1].keys():
            first, second = (count[term] / size for count, size in zip(counts, sizes))
            pooled = (counts[0][term] + counts[1][term]) / sum(sizes)
            error = np.sqrt(pooled * (1 - pooled) * (1 / sizes[0] + 1 / sizes[1]))
            if counts[0][term] + counts[1][term] >= 5 and error > 0 and abs(first - second) >= 3 * error:
                rows.append((term, first, second, second - first))
        rows.sort(key=lambda row: (-abs(row[3]), row[0]))
        left = [row for row in rows if row[3] < 0][:top_n]
        right = [row for row in rows if row[3] > 0][:top_n]
        shown = left + right

        fig = go.Figure()
        for name, part, offset, color in (
            (names[0], left, 0, NEUTRAL_COLOR), (names[1], right, len(left), self.color)
        ):
            fig.add_trace(
                go.Bar(
                    x=[row[3] for row in part] or [None],
                    y=list(range(offset, offset + len(part))) or [None],
                    orientation='h',
                    marker_color=color,
                    name=f"More in {name}",
                    text=[f"{share_label(row[1])} vs {share_label(row[2])}" for row in part],
                    textposition='outside',
                    cliponaxis=False,
                    customdata=[(row[0], share_label(row[1]), share_label(row[2])) for row in part],
                    hovertemplate=(
                        "<b>%{customdata[0]}</b><br>" +
                        f"{names[0]}: " + "%{customdata[1]} of rows<br>" +
                        f"{names[1]}: " + "%{customdata[2]} of rows<extra></extra>"
                    ),
                )
            )
        if not shown:
            fig.add_annotation(
                text="No clear differences", x=0.5, y=0.5, xref='paper', yref='paper', showarrow=False, font_size=20
            )
        reach = max((abs(row[3]) for row in shown), default=1)
        # Axis labels without a minus sign, at round numbers
        step = next(s for s in (0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50) if s >= reach * 100 / 3 or s == 50)
        ticks = [i * step for i in range(-int(reach * 100 / step), int(reach * 100 / step) + 1)]
        return self._apply_layout(
            fig,
            title or f"Which {words.unit}s set {names[0]} and {names[1]} apart?",
            subtitle or f"Share of rows that use each {words.unit}: {names[0]} (n={sizes[0]:,}) vs "
                        f"{names[1]} (n={sizes[1]:,})",
            footer,
            height=max(self.height, len(shown) * 24 + 220),
            showlegend=True,
            barmode='overlay',
            xaxis_title="Difference in percentage points",
            xaxis_range=[-reach * 1.35, reach * 1.35],
            xaxis_tickvals=[tick / 100 for tick in ticks],
            xaxis_ticktext=[f"{abs(tick):g}" for tick in ticks],
            xaxis_visible=bool(shown),
            yaxis_visible=bool(shown),
            yaxis_tickvals=list(range(len(shown))),
            yaxis_ticktext=[row[0] for row in shown],
            yaxis_range=[max(len(shown), 1) - 0.5, -0.5],
        )

    def plot_word_pairs(
        self,
        df: pd.DataFrame,
        text_col: str,
        title: str = "Which words are used together?",
        subtitle: str = None,
        footer: str = None,
        top_n: int = 20,
        stopwords: list = None,
        colorscale: str = "Blues"
    ) -> go.Figure:
        """
        Create a heatmap of how often the most common words are used in the same row.

        Of the rows with at least one of two words, shows the share with both. That way,
        common words do not pair with everything. Related words are placed next to each
        other, so themes show up as blocks.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot, one text per row
        text_col : str
            Column name with the text
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title
        footer : str, optional
            Text to show at bottom of plot
        top_n : int, optional
            Number of words to show (default: 20)
        stopwords : list of str, optional
            More words to leave out
        colorscale : str or list, optional
            Colorscale of the cells, which should run from light to dark (default: "Blues")

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive heatmap figure

        Raises
        ------
        ValueError
            If fewer than two words are used in more than one row
        """
        check_data(df, text_col)
        words = WordCounts(df[text_col], 1, stopwords)
        terms = [term for term, _ in words.most_common(top_n)]
        if len(terms) < 2:
            raise ValueError("Word pairs need at least 2 words that are used in more than one row")
        used = np.array([[term in row for term in terms] for row in words.rows], dtype=float)
        both = used.T @ used
        either = both.diagonal()[:, None] + both.diagonal() - both
        share = both / either
        order = group_related(share)
        terms = [terms[i] for i in order]
        both, share = both[np.ix_(order, order)], share[np.ix_(order, order)]
        np.fill_diagonal(share, np.nan)

        fig = go.Figure(
            go.Heatmap(
                z=share,
                x=terms,
                y=terms,
                colorscale=colorscale,
                zmin=0,
                zmax=max(np.nanmax(share), 0.01),
                xgap=1,
                ygap=1,
                customdata=both,
                hoverongaps=False,
                colorbar=dict(title="Rows with<br>both words", tickformat='.0%'),
                hovertemplate=(
                    "<b>%{y}</b> and <b>%{x}</b><br>" +
                    "Together in %{customdata:,} rows<br>" +
                    "%{z:.0%} of the rows with either word<extra></extra>"
                ),
            )
        )
        return self._apply_layout(
            fig, title,
            subtitle or "Of the rows with at least one of two words, the share with both",
            footer,
            height=max(self.height, len(terms) * 20 + 250),
            xaxis_type='category',
            xaxis_tickangle=-45,
            xaxis_tickvals=terms,
            yaxis_type='category',
            yaxis_tickvals=terms,
            yaxis_autorange='reversed',
        )

    def plot_word_spread(
        self,
        df: pd.DataFrame,
        text_col: str,
        title: str = None,
        subtitle: str = None,
        footer: str = None,
        ngram: int = 1,
        top_n: int = 300,
        min_uses: int = 5,
        stopwords: list = None
    ) -> go.Figure:
        """
        Create a scatter plot that tells words many rows use from words few rows repeat.

        The line is the number of rows to expect if the uses of a word were scattered at
        random. Words in less than half of that have another color. Most useful for
        longer texts, as short ones rarely repeat a word.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot, one text per row
        text_col : str
            Column name with the text
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title
        footer : str, optional
            Text to show at bottom of plot
        ngram : int, optional
            Number of words per phrase (default: 1)
        top_n : int, optional
            Number of words to show, the most used ones (default: 300)
        min_uses : int, optional
            Fewest uses a word needs to be shown (default: 5)
        stopwords : list of str, optional
            More words or phrases to leave out

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive scatter figure. Labels only the words that stand out

        Raises
        ------
        ValueError
            If no word is used often enough
        """
        check_data(df, text_col)
        words = WordCounts(df[text_col], ngram, stopwords)
        in_rows = words.in_rows()
        ranked = sorted(words.uses().items(), key=lambda item: (-item[1], item[0]))
        ranked = [(term, count) for term, count in ranked if count >= min_uses][:top_n]
        if not ranked:
            raise ValueError(f"There is nothing to show, no {words.unit} is used {min_uses} times or more")
        terms = [term for term, _ in ranked]
        uses = np.array([count for _, count in ranked])
        rows = np.array([in_rows[term] for term in terms])
        line_x = np.geomspace(uses.min(), max(uses.max(), uses.min() * 1.1), 50)
        line_y = words.expected_rows(line_x)
        spread = rows / np.interp(uses, line_x, line_y)
        repeated = spread < 1 / 2

        # Both axes are logarithmic. Widen them, so that points and labels at the edge fit
        ranges = []
        for values in (np.append(line_x, uses), np.append(line_y, rows)):
            low, high = np.log10(values.min()), np.log10(values.max())
            pad = max(high - low, 0.3) * 0.08
            ranges.append([low - pad, high + pad])
        (x_low, x_high), (y_low, y_high) = ranges

        fig = go.Figure(
            go.Scatter(x=line_x, y=line_y, mode='lines', line=dict(color='lightgrey', width=2),
                       showlegend=False, hoverinfo='skip')
        )
        groups = np.flatnonzero(~repeated), np.flatnonzero(repeated)
        for name, index, color in (
            ("Spread over many rows", groups[0], self.color),
            ("Repeated in few rows", groups[1], self._palette()[2]),
        ):
            fig.add_trace(
                go.Scatter(
                    x=uses[index],
                    y=rows[index],
                    mode='markers+text',
                    marker=dict(color=color, size=8, opacity=0.7),
                    cliponaxis=False,
                    name=name,
                    customdata=[(terms[i], uses[i] / rows[i]) for i in index],
                    hovertemplate=(
                        "<b>%{customdata[0]}</b><br>" +
                        "Used %{x:,} times, in %{y:,} rows<br>" +
                        "%{customdata[1]:.1f} times per row that has it<extra></extra>"
                    ),
                )
            )
        self._apply_layout(
            fig,
            title or f"Which {words.unit}s are common, and which are only repeated?",
            subtitle or f"{words.unit.capitalize()}s below the line are in fewer rows than their uses suggest",
            footer,
            showlegend=True,
            xaxis=dict(title_text="Times used", type='log', range=[x_low, x_high], dtick='D2', tickformat=',d'),
            yaxis=dict(title_text="Rows that use it", type='log', range=[y_low, y_high], dtick='D2', tickformat=',d'),
        )

        # Label the most repeated and the most used words, where they cover no point and not the line.
        # This needs the size of the plot, which the layout decides
        margin = {side: 80 if fig.layout.margin[side] is None else fig.layout.margin[side] for side in "lrtb"}
        width, height = self.width - margin['l'] - margin['r'], self.height - margin['t'] - margin['b']
        first = [i for i in np.argsort(spread, kind='stable') if repeated[i]][:12]
        first += [i for i in range(len(terms)) if i not in first][:25]
        order = first + [i for i in range(len(terms)) if i not in first]
        along = np.geomspace(line_x[0], line_x[-1], max(width // 4, 2))
        positions = place_labels(
            (np.log10([*uses[order], *along]) - x_low) / (x_high - x_low) * width,
            (np.log10([*rows[order], *np.interp(along, line_x, line_y)]) - y_low) / (y_high - y_low) * height,
            [terms[i] for i in first],
            width=width + margin['r'],
            positions=("top center", "top left", "bottom right", "bottom center", "middle right", "middle left"),
            avoid_points=True,
            radius=[4] * len(order) + [0] * len(along),
        )
        placed = {i: position for i, position in zip(first, positions) if position}
        for trace, index in zip(fig.data[1:], groups):
            trace.text = [terms[i] if i in placed else "" for i in index]
            trace.textposition = [placed.get(i, "top center") for i in index]
        return fig

    def plot_word_cloud(
        self,
        df: pd.DataFrame,
        text_col: str,
        title: str = "What do people talk about?",
        subtitle: str = "Bigger words are in more rows. Words on the same island are used together",
        footer: str = None,
        top_n: int = 60,
        stopwords: list = None
    ) -> go.Figure:
        """
        Create a word cloud shaped like a map, where every theme is an island.

        In most word clouds, place and color mean nothing. Here, words that are often used
        in the same rows share an island and a color. Smaller themes and words without one
        are on a grey island. Use plot_top_words to compare exact values.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot, one text per row
        text_col : str
            Column name with the text
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title
        footer : str, optional
            Text to show at bottom of plot
        top_n : int, optional
            Number of words to show (default: 60)
        stopwords : list of str, optional
            More words to leave out

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive word cloud. Hover to see how many rows use a word

        Raises
        ------
        ValueError
            If no word is used in more than one row
        """
        check_data(df, text_col)
        words = WordCounts(df[text_col], 1, stopwords)
        common, total = words.most_common(top_n), len(words.rows)
        terms, counts = [term for term, _ in common], np.array([count for _, count in common])

        # Correlate the words, so that common ones are not related to everything
        used = np.array([[term in row for term in terms] for row in words.rows], dtype=float)
        used -= used.mean(axis=0)
        spread = np.sqrt((used ** 2).sum(axis=0))
        spread[spread == 0] = 1  # Words in every row
        related = (used / spread).T @ (used / spread)
        groups = find_themes(related, max(0.1, 2 / np.sqrt(total)))

        # The largest themes get a color, the other words share a grey island
        palette = self._palette()
        groups = sorted((sorted(group) for group in groups), key=lambda group: -counts[group].sum())
        themes = [group for group in groups if len(group) >= 2][:len(palette)]
        others = sorted(set(range(len(terms))) - {word for group in themes for word in group})
        islands = themes + ([others] if others else [])
        colors = palette[:len(themes)] + ([NEUTRAL_COLOR] if others else [])

        margin = dict(l=30, r=30, t=90, b=30)
        if footer is not None:  # A long footer takes more room
            margin['b'] = self._apply_layout(go.Figure(), title, subtitle, footer, margin_l=30).layout.margin.b
        width = self.width - margin['l'] - margin['r']
        height = self.height - margin['t'] - margin['b']
        sizes = 60 * np.sqrt(np.clip(counts / counts.max(), 0.05, 1))
        centers, boxes = layout_islands(islands, terms, sizes, width / height)

        # Fit the map in the figure
        pad = 8  # Land around the words, in pixels before scaling, with as much water around it
        left, bottom = boxes[:, 0].min() - 2 * pad, boxes[:, 2].min() - 2 * pad
        map_width, map_height = boxes[:, 1].max() + 2 * pad - left, boxes[:, 3].max() + 2 * pad - bottom
        scale = min(width / map_width, height / map_height, 1.6)
        shift = [(width / scale - map_width) / 2 - left, (height / scale - map_height) / 2 - bottom]
        centers = (centers + shift) * scale
        boxes = (boxes + [shift[0], shift[0], shift[1], shift[1]]) * scale

        # Draw the islands from rounded boxes around the words: shallow water first, then land
        shapes = []
        for spread_by, lightness in ((2 * pad, 0.88), (pad, 0.7)):
            for group, color in zip(islands, colors):
                fill = mix_colors(color if color.startswith("#") else NEUTRAL_COLOR, "#FFFFFF", lightness)
                for word in group:
                    shapes.append(dict(
                        type='path',
                        path=rounded_box(*(boxes[word] + np.array([-1, 1, -1, 1]) * spread_by * scale)),
                        fillcolor=fill,
                        opacity=1,
                        line_width=0,
                        layer='below',
                    ))

        fig = go.Figure()
        for group, color in zip(islands, colors):
            is_theme = len(fig.data) < len(themes)
            fig.add_trace(
                go.Scatter(
                    x=centers[group, 0],
                    y=centers[group, 1],
                    mode='text',
                    text=[terms[word] for word in group],
                    textfont=dict(size=sizes[group] * scale, color=mix_colors(color, "#000000", 0.6)),
                    name=terms[group[0]] if is_theme else "Other words",
                    customdata=[(f"{counts[word]:,}", share_label(counts[word] / total)) for word in group],
                    hovertemplate=(
                        "<b>%{text}</b><br>In %{customdata[0]} rows (%{customdata[1]})<br>" +
                        (f"Theme: {', '.join(terms[word] for word in group[:4])}" if is_theme else "Smaller themes and other words") +
                        "<extra></extra>"
                    ),
                )
            )
        return self._apply_layout(
            fig, title, subtitle, footer,
            shapes=shapes,
            margin_l=margin['l'],
            margin_r=margin['r'],
            margin_t=margin['t'],
            margin_b=margin['b'],
            xaxis_visible=False,
            xaxis_range=[0, width],
            yaxis_visible=False,
            yaxis_range=[0, height],
        )

    def plot_embeddings(
        self,
        df: pd.DataFrame,
        vectors,
        text_col: str = None,
        color_col: str = None,
        title: str = "What is similar to what?",
        subtitle: str = None,
        footer: str = None,
        method: str = "pca",
        max_labels: int = 30
    ) -> go.Figure:
        """
        Create a map of embeddings, where rows with similar vectors are close together.

        Bring your own vectors, for example from sentence-transformers or an API. They can
        describe anything, such as texts, images or products.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot, one row per vector
        vectors : array-like or str
            Vectors in the order of the rows, or the name of a column that holds them.
            Vectors with two values are used as the position
        text_col : str, optional
            Column name with text for the labels and the hover text
        color_col : str, optional
            Column name for the color. Numbers with more than 10 different values get a
            continuous scale
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title. If None, explains how to read the distances
        footer : str, optional
            Text to show at bottom of plot
        method : str, optional
            How to bring the vectors down to two dimensions. "pca" (default) keeps the
            overall picture. "tsne" separates groups more clearly, but the distance between
            groups means little, and it needs scikit-learn
        max_labels : int, optional
            Most labels to show (default: 30). Labels that would overlap are left out

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive scatter figure

        Raises
        ------
        ValueError
            If there is not one complete vector per row
        ImportError
            If method is "tsne" and scikit-learn is not installed
        """
        check_data(df)
        for column in (text_col, color_col):
            check_data(df, column)
        if method not in ("pca", "tsne"):
            raise ValueError(f"method must be 'pca' or 'tsne', not {method!r}")
        if isinstance(vectors, str):
            check_data(df, vectors)
            vectors = df[vectors].tolist()
        try:
            vectors = np.asarray(vectors, dtype=float)
        except (TypeError, ValueError):
            raise ValueError("vectors must be lists of numbers that all have the same length") from None
        if vectors.ndim != 2 or vectors.shape[1] < 2:
            raise ValueError("vectors must have one row per vector, and at least 2 numbers in each")
        if len(vectors) != len(df):
            raise ValueError(f"There must be one vector per row, found {len(vectors):,} for {len(df):,} rows")
        if len(vectors) < 2:
            raise ValueError("A map of embeddings needs at least 2 rows")
        if not np.isfinite(vectors).all():
            raise ValueError("vectors has missing or infinite values")

        if vectors.shape[1] == 2:
            points, note = vectors, "Rows that are close together are similar"
        elif method == "pca":
            points, kept = reduce_to_plane(vectors)
            note = f"Rows that are close together are similar. This view keeps {kept:.0%} of the differences"
        else:
            try:
                from sklearn.manifold import TSNE
            except ImportError:
                raise ImportError("method='tsne' needs scikit-learn: pip install scikit-learn") from None
            if len(vectors) < 5:
                raise ValueError("method='tsne' needs at least 5 rows")
            points = TSNE(
                n_components=2, init='pca', perplexity=min(30, (len(vectors) - 1) / 3), random_state=0
            ).fit_transform(vectors).astype(float)
            note = "Neighbors are similar. The distance between groups means little"

        rows, shown, color_name = self._color_groups(df, color_col)

        # Use one scale for both axes, so that distances are right on screen
        has_legend = len(rows) > 1
        margin = dict(l=40, r=40 if has_legend or 'colorbar_title' not in rows[0][2] else 130,
                      b=40 if footer is None else 110)
        width = self.width - margin['l'] - margin['r']
        height = self.height - (125 if has_legend else 100) - margin['b']
        low, high = points.min(axis=0), points.max(axis=0)
        unit = max((high - low) / [width * 0.84, height * 0.88]) or 1
        x_low, y_low = (low + high) / 2 - np.array([width, height]) * unit / 2

        texts, positions = [""] * len(df), ["top center"] * len(df)
        hover = [""] * len(df)
        if text_col is not None:
            full = ["" if pd.isna(text) else " ".join(str(text).split()) for text in df[text_col]]
            hover = ["<br>".join(textwrap.wrap(html.escape(textwrap.shorten(text, 300, placeholder="…")), 60)) + "<br>"
                     for text in full]
            # Try the rows in random order, so that labels are not all from the first ones
            order = np.random.default_rng(0).permutation(len(df))
            short = [text if len(text) <= 28 else text[:27].rstrip() + "…" for text in full]
            fits = place_labels(
                (points[order, 0] - x_low) / unit,
                (points[order, 1] - y_low) / unit,
                [short[i] for i in order],
                width=width,
                positions=("middle right", "middle left", "top center", "bottom center"),
                avoid_points=True,
            ) if len(df) <= 5000 else []
            for i, position in [(i, position) for i, position in zip(order, fits) if position][:max_labels]:
                texts[i], positions[i] = html.escape(short[i]), position

        fig = go.Figure()
        for name, index, marker in rows:
            fig.add_trace(
                (go.Scatter if len(df) <= 5000 else go.Scattergl)(
                    x=points[index, 0],
                    y=points[index, 1],
                    mode='markers+text' if any(texts) else 'markers',
                    marker=dict(size=10 if len(df) <= 500 else 6, opacity=0.85 if len(df) <= 500 else 0.6, **marker),
                    text=[texts[i] for i in index] if any(texts) else None,
                    textposition=[positions[i] for i in index] if any(texts) else None,
                    textfont_size=12,
                    cliponaxis=False if len(df) <= 5000 else None,
                    name=name,
                    customdata=[(hover[i], shown[i]) for i in index],
                    hovertemplate="%{customdata[0]}" + color_name + "<extra></extra>",
                    hoverinfo=None if text_col or color_col else 'skip',
                )
            )
        return self._apply_layout(
            fig, title, subtitle or note, footer,
            showlegend=has_legend,
            margin_l=margin['l'],
            margin_r=margin['r'],
            margin_b=margin['b'],
            xaxis_visible=False,
            xaxis_range=[x_low, x_low + width * unit],
            yaxis_visible=False,
            yaxis_range=[y_low, y_low + height * unit],
            yaxis_scaleanchor='x',
        )

    def _map_margin(self, title: str, subtitle: str, footer: str, **margin) -> dict:
        """Get the margins of a map, with room for the footer however long it is."""
        margin = {**dict(margin_l=30, margin_r=30, margin_t=100, margin_b=30), **margin}
        if footer is not None:
            probe = self._apply_layout(go.Figure(), title, subtitle, footer, **margin)
            margin['margin_b'] = probe.layout.margin.b
        return margin

    def _shades(self) -> list:
        """List colors from a light tint of the instance color to a dark one."""
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", self.color):
            return px.colors.sequential.Viridis
        return [mix_colors(self.color, "#FFFFFF", 0.65), self.color, mix_colors(self.color, "#000000", 0.6)]

    def _read_places(self, df: pd.DataFrame, geojson, place_col: str, value_col: str, geojson_key: str) -> list[dict]:
        """List the areas of a map with their name, value and polygons. Those without data have no value."""
        check_data(df, place_col, value_col)
        if not pd.api.types.is_numeric_dtype(df[value_col]):
            raise ValueError(f"'{value_col}' must be numerical")
        rows = df[df[place_col].notna()]
        values = rows[value_col].to_numpy(dtype=float, na_value=np.nan)
        if np.isinf(values).any():
            raise ValueError(f"'{value_col}' has infinite values")
        names = rows[place_col].tolist()
        keys = pd.Series([name_key(name) for name in names], name=place_col)
        check_unique(keys)

        features = load_features(geojson)
        labels, areas = match_places(features, names, place_col, geojson_key)
        data = {key: (category_label(name), value) for key, name, value in zip(keys, names, values)}
        places = {}
        for i, (feature, label, key) in enumerate(zip(features, labels, areas)):
            name, value = data.get(key, (label, np.nan))
            # Areas that share a name are one place. Those without a name are not
            place = places.setdefault(key or i, dict(name=name, value=value, polygons=[]))
            place['polygons'] += read_outlines(feature)
        return [place for place in places.values() if place['polygons']]

    def plot_landscape_map(
        self,
        df: pd.DataFrame,
        geojson,
        place_col: str,
        value_col: str,
        title: str = "Where are the highest values?",
        subtitle: str = None,
        footer: str = None,
        geojson_key: str = None,
        max_labels: int = 10,
        max_height: float = 0.35,
        colorscale=None,
        dark: bool = True
    ) -> go.Figure:
        """
        Create a map seen from the side, where every place rises with its value.

        Best for totals that differ a lot, such as population. High places can hide what is
        behind them, so use plot_region_map to compare places closely. Suits maps of up to a
        few hundred places.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot, one row per place
        geojson : dict, str or path
            Outlines of the places: GeoJSON, the path or web address of a GeoJSON file, or a
            GeoDataFrame. Needs degrees of longitude and latitude
        place_col : str
            Column name for the places. Case and accents may differ from the map
        value_col : str
            Column name for the height and color, without negative values
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title. If None, tells what the height means
        footer : str, optional
            Text to show at bottom of plot, such as the source of the map
        geojson_key : str, optional
            Property of the map that holds the names of the places. If None, uses the one that
            matches the data best
        max_labels : int, optional
            Most places to label, starting with the highest (default: 10). Labels without room
            are left out
        max_height : float, optional
            Height of the highest place, as a share of the figure (default: 0.35)
        colorscale : str or list, optional
            Plotly colorscale for the values. If None, uses Inferno, or shades of the color of
            the Visualizer if dark is False
        dark : bool, optional
            Whether to use a dark background (default: True)

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive map

        Raises
        ------
        ValueError
            If places are repeated, negative or not on the map
        """
        if not 0 < max_height < 1:
            raise ValueError("max_height must be between 0 and 1")
        places = self._read_places(df, geojson, place_col, value_col, geojson_key)
        known = [place for place in places if not np.isnan(place['value'])]
        highest = max(place['value'] for place in known)
        if min(place['value'] for place in known) < 0:
            raise ValueError(f"'{value_col}' has negative values, which have no height. Use plot_region_map instead")
        if not highest > 0:
            raise ValueError(f"There is nothing to show, '{value_col}' is zero everywhere")
        if subtitle is None:
            subtitle = f"Height and color show {value_col}" + self._no_data_note(places)

        margin = self._map_margin(title, subtitle, footer)
        width, height = self.width - 60, self.height - margin['margin_t'] - margin['margin_b']
        known.sort(key=lambda place: -place['value'])
        for place in places:
            share = 0 if np.isnan(place['value']) else place['value'] / highest
            place.update(share=share, lift=share * max_height * (height - SCALE_ROOM))
        # Seen from about 45 degrees, distances to the north look shorter
        self._fit_places(places, known[:max_labels], width, height, tilt=0.72)

        # The square root keeps small places apart in color. Their height is not changed
        if colorscale is None:
            colorscale = px.colors.sample_colorscale('Inferno', np.linspace(0.12, 1, 12)) if dark else self._shades()
        colors = px.colors.sample_colorscale(colorscale, [float(np.sqrt(place['share'])) for place in places])
        ground = "rgb(58, 64, 77)" if dark else "rgb(224, 224, 224)"
        shading = dict(east=0.45, west=0.62) if dark else dict(east=0.66, west=0.82)

        def darker(color, share):
            return "rgb({}, {}, {})".format(*(round(part * share) for part in px.colors.unlabel_rgb(color)))

        parts = [
            (place, color if place['share'] or not np.isnan(place['value']) else ground, polygon)
            for place, color in zip(places, colors) for polygon in place['polygons']
        ]
        traces = []
        for i in back_to_front([polygon[0] for _, _, polygon in parts]):
            place, color, polygon = parts[i]
            shared = dict(
                mode='lines', fill='toself', hoveron='fills', hoverinfo='text', text=self._place_text(place, value_col)
            )
            # The sides of holes are behind those of the outline
            for rings in (polygon[1:], polygon[:1]) if place['lift'] else ():
                for direction, outlines in find_walls(rings, place['lift']).items():
                    if outlines:
                        x, y = joined(outlines)
                        side = darker(color, shading[direction])
                        traces.append(go.Scatter(x=x, y=y, fillcolor=side, line=dict(color=side, width=0.5), **shared))
            x, y = joined(polygon, place['lift'])
            traces.append(go.Scatter(x=x, y=y, fillcolor=color, line=dict(color=darker(color, 0.75), width=0.6), **shared))
        ticks = tick_values(0, highest, root=True)
        traces.append(self._map_scale(value_col, colorscale, 0, 1, [np.sqrt(tick / highest) for tick in ticks], ticks))

        outlines = []
        for place, _, polygon in parts:
            outlines += [polygon[0], polygon[0] + [0, place['lift']]]
        settings = {}
        if dark:
            settings = dict(paper_bgcolor="#0E121B", plot_bgcolor="#0E121B", font_color="#FFFFFF")
        return self._finish_map(
            go.Figure(traces), title, subtitle, footer, margin, width, height,
            annotations=label_places(known[:max_labels], outlines, width, height, corner=(270, SCALE_ROOM)),
            **settings,
        )

    def plot_region_map(
        self,
        df: pd.DataFrame,
        geojson,
        place_col: str,
        value_col: str,
        title: str = "How do places compare?",
        subtitle: str = None,
        footer: str = None,
        geojson_key: str = None,
        max_labels: int = 5,
        colorscale=None
    ) -> go.Figure:
        """
        Create a flat map with places colored by their value.

        Best for rates, such as growth, density or an average. Totals mostly show which places
        are large.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot, one row per place
        geojson : dict, str or path
            Outlines of the places: GeoJSON, the path or web address of a GeoJSON file, or a
            GeoDataFrame. Needs degrees of longitude and latitude
        place_col : str
            Column name for the places. Case and accents may differ from the map
        value_col : str
            Column name for the color
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title. If None, names the columns
        footer : str, optional
            Text to show at bottom of plot, such as the source of the map
        geojson_key : str, optional
            Property of the map that holds the names of the places. If None, uses the one that
            matches the data best
        max_labels : int, optional
            Most places to label (default: 5), starting with the highest, or with those farthest
            from zero if there are values on both sides. Labels without room are left out
        colorscale : str or list, optional
            Plotly colorscale for the values. If None, uses shades of the color of the
            Visualizer, or its diverging colorscale if there are values on both sides of zero

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive map

        Raises
        ------
        ValueError
            If places are repeated or not on the map
        """
        places = self._read_places(df, geojson, place_col, value_col, geojson_key)
        known = [place for place in places if not np.isnan(place['value'])]
        values = [place['value'] for place in known]
        low, high = min(values), max(values)
        diverging = low < 0 < high
        if diverging:
            high = max(-low, high)
            low = -high
        if colorscale is None:
            colorscale = self.colorscale if diverging else self._shades()
        if subtitle is None:
            subtitle = f"{value_col} by {place_col}" + self._no_data_note(places)

        margin = self._map_margin(title, subtitle, footer)
        width, height = self.width - 60, self.height - margin['margin_t'] - margin['margin_b']
        known.sort(key=lambda place: -abs(place['value']) if diverging else -place['value'])
        self._fit_places(places, known[:max_labels], width, height)

        traces, outlines = [], []
        # A place inside a larger one goes on top, for maps without a hole there
        places.sort(key=lambda place: -max(abs(ring_area(polygon[0])) for polygon in place['polygons']))
        for place in places:
            color = EMPTY_COLOR
            if not np.isnan(place['value']):
                share = (place['value'] - low) / (high - low) if high > low else 0.5
                color = px.colors.sample_colorscale(colorscale, [share])[0]
            x, y = joined([ring for polygon in place['polygons'] for ring in polygon])
            traces.append(go.Scatter(
                x=x, y=y, mode='lines', fill='toself', fillcolor=color, line=dict(color="#FFFFFF", width=0.7),
                hoveron='fills', hoverinfo='text', text=self._place_text(place, value_col),
            ))
            outlines += [polygon[0] for polygon in place['polygons']]
        ticks = tick_values(low, high)
        # One value everywhere has the middle color
        edges = (low, high) if high > low else (low - 1, high + 1)
        traces.append(self._map_scale(value_col, colorscale, *edges, ticks, ticks))
        return self._finish_map(
            go.Figure(traces), title, subtitle, footer, margin, width, height,
            annotations=label_places(known[:max_labels], outlines, width, height, corner=(270, SCALE_ROOM)),
        )

    def plot_bubble_map(
        self,
        df: pd.DataFrame,
        lat_col: str,
        lon_col: str,
        size_col: str = None,
        text_col: str = None,
        color_col: str = None,
        title: str = "Where does it happen?",
        subtitle: str = None,
        footer: str = None,
        geojson=None,
        max_labels: int = 15
    ) -> go.Figure:
        """
        Create a map with a circle at every position, such as stores, cities or survey sites.

        Parameters
        ----------
        df : pandas.DataFrame
            Data to plot, one row per position
        lat_col, lon_col : str
            Column name for the latitude or longitude, in degrees
        size_col : str, optional
            Column name for the area of the circles, without negative values. If None, all have
            the same size
        text_col : str, optional
            Column name for the names of the positions
        color_col : str, optional
            Column name for the color. Numbers with more than 10 different values get a
            continuous scale
        title : str, optional
            Main title of plot
        subtitle : str, optional
            Subtitle shown below main title. If None, tells what the circles mean
        footer : str, optional
            Text to show at bottom of plot, such as the source of the map
        geojson : dict, str or path, optional
            Land to draw below the circles: GeoJSON, the path or web address of a GeoJSON file,
            or a GeoDataFrame. If None, shows lines of latitude and longitude
        max_labels : int, optional
            Most names to show, starting with the largest (default: 15). Names that would
            overlap are left out

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive map

        Raises
        ------
        ValueError
            If positions are not degrees, or sizes are negative
        """
        needed = [column for column in (lat_col, lon_col, size_col) if column is not None]
        check_data(df, *needed)
        for column in (text_col, color_col):
            check_data(df, column)
        for column in needed:
            if not pd.api.types.is_numeric_dtype(df[column]):
                raise ValueError(f"'{column}' must be numerical")
        # Draw large circles first, so that they do not cover small ones
        df = df.dropna(subset=needed)
        if size_col is not None:
            df = df.sort_values(size_col, ascending=False, kind='stable')
        points = df[[lon_col, lat_col]].to_numpy(dtype=float)
        if (np.abs(points[:, 1]) > 90).any() or (np.abs(points[:, 0]) > 360).any():
            raise ValueError(
                f"'{lat_col}' must be between -90 and 90 degrees, and '{lon_col}' between -180 and 180. "
                "Are they the other way around?"
            )
        sizes = np.full(len(df), 12.0)
        values = None
        if size_col is not None:
            values = df[size_col].to_numpy(dtype=float)
            if (values < 0).any() or not np.isfinite(values).all():
                raise ValueError(f"'{size_col}' has negative or infinite values, which have no size")
            largest = np.clip(min(self.width, self.height) * 0.09, 24, 60)
            sizes = np.maximum(largest * np.sqrt(values / (values.max() or 1)), 4)
        if subtitle is None:
            subtitle = f"{len(df):,} positions" if size_col is None else f"Larger circles have more {size_col}"

        rows, shown, color_name = self._color_groups(df, color_col)
        has_legend = len(rows) > 1
        has_colorbar = 'colorbar_title' in rows[0][2]
        keys = []
        if size_col is not None and len(values) and values.max() > 0:
            keys = tick_values(0, values.max(), root=True)[-3:]
        margin_r = 130 if has_colorbar else 30
        # The legend of sizes has its own room to the right, so that it never covers the map
        key_left = 100 if has_colorbar else 10
        if keys:
            margin_r = key_left + int(largest) + 60
        margin = self._map_margin(
            title, subtitle, footer,
            margin_r=margin_r,
            margin_t=125 if has_legend else 100,
        )
        if geojson is None:
            margin.update(margin_l=60, margin_b=max(margin['margin_b'], 50))
        width = self.width - margin['margin_l'] - margin['margin_r']
        height = self.height - margin['margin_t'] - margin['margin_b']

        land = [] if geojson is None else [
            polygon for feature in load_features(geojson) for polygon in read_outlines(feature)
        ]
        edge = sizes.max() / 2 + 4
        convert = fit_points(
            [points, *(polygon[0] for polygon in land)], width, height, side=edge, bottom=edge, top=edge,
        )
        x, y = convert(points).T

        traces, grid = [], {}
        if land:
            outlines = tidy_polygons([[convert(ring) for ring in polygon] for polygon in land])
            land_x, land_y = joined([ring for polygon in outlines for ring in polygon])
            traces.append(go.Scatter(
                x=land_x, y=land_y, mode='lines', fill='toself', fillcolor="#ECECEC",
                line=dict(color="#FFFFFF", width=0.7), hoverinfo='skip', showlegend=False,
            ))
        else:
            for axis, position, signs in (('xaxis', 0, "EW"), ('yaxis', 1, "NS")):
                ticks = np.array(tick_values(points[:, position].min(), points[:, position].max()))
                lines = np.tile(points[:1], (len(ticks), 1))
                lines[:, position] = ticks
                grid.update({
                    f'{axis}_visible': True,
                    f'{axis}_showgrid': True,
                    f'{axis}_gridcolor': "#ECECEC",
                    f'{axis}_tickvals': convert(lines)[:, position],
                    f'{axis}_ticktext': [f"{abs(tick):g}°{signs[int(tick < 0)] if tick else ''}" for tick in ticks],
                })

        names = [""] * len(df)
        if text_col is not None:
            names = ["" if pd.isna(name) else category_label(name) for name in df[text_col]]
        labels = names
        if values is not None:
            labels = [f"{name} {short_number(value)}" if name else "" for name, value in zip(names, values)]
        first = [i for i, label in enumerate(labels) if label][:max_labels]
        fits = place_labels(
            [*x[first], *np.delete(x, first)],
            [*y[first], *np.delete(y, first)],
            [labels[i] for i in first],
            width=width,
            positions=("middle right", "middle left", "top center", "bottom center"),
            avoid_points=True,
            radius=[*sizes[first] / 2, *np.delete(sizes, first) / 2],
        )
        texts, positions = [""] * len(df), ["middle right"] * len(df)
        for i, position in zip(first, fits):
            if position:
                texts[i], positions[i] = html.escape(labels[i]), position

        amounts = [""] * len(df) if values is None else [
            f"<b>{size_col}</b>: {label}<br>" for label in format_values(values)
        ]
        heads = [f"<b>{html.escape(name)}</b><br>" if name else "" for name in names]
        where = [f"{lat:.4g}, {lon:.5g}" for lon, lat in points]
        for name, index, marker in rows:
            traces.append(go.Scatter(
                x=x[index],
                y=y[index],
                mode='markers+text',
                marker=dict(size=sizes[index], opacity=0.8, line=dict(color="#FFFFFF", width=1), **marker),
                text=[texts[i] for i in index],
                textposition=[positions[i] for i in index],
                textfont_size=LABEL_SIZE,
                cliponaxis=False,
                name=name,
                customdata=[(heads[i], shown[i], amounts[i], where[i]) for i in index],
                hovertemplate=(
                    "%{customdata[0]}%{customdata[2]}" + color_name + "%{customdata[3]}<extra></extra>"
                ),
            ))
        fig = self._finish_map(
            go.Figure(traces), title, subtitle, footer, margin, width, height, showlegend=has_legend, **grid
        )
        if keys:
            self._add_size_legend(fig, keys, largest * np.sqrt(np.array(keys) / values.max()), largest, key_left)
        return fig

    def _add_size_legend(self, fig: go.Figure, keys: list, diameters, largest: float, left: float) -> None:
        """Draw example circles with their values, stacked in the right margin."""
        bottom = 0
        for value, diameter in zip(keys, np.maximum(diameters, 4)):
            row = max(diameter, 14)
            middle = bottom + row / 2
            fig.add_shape(
                type='circle', xref='paper', yref='paper', xsizemode='pixel', ysizemode='pixel',
                xanchor=1, yanchor=0,
                x0=left + (largest - diameter) / 2, x1=left + (largest + diameter) / 2,
                y0=middle - diameter / 2, y1=middle + diameter / 2,
                line=dict(color="#666666", width=1),
            )
            fig.add_annotation(
                text=short_number(value), xref='paper', yref='paper', x=1, y=0,
                xshift=left + largest + 6, yshift=middle, xanchor='left', yanchor='middle',
                showarrow=False, font_size=LABEL_SIZE,
            )
            bottom += row + 6

    def _no_data_note(self, places: list) -> str:
        """Explain grey areas, if a map has any."""
        return ". Grey areas have no data" if any(np.isnan(place['value']) for place in places) else ""

    def _place_text(self, place: dict, value_col: str) -> str:
        """Get the hover text of a place. Plotly has no hovertemplate for filled areas."""
        value = "No data" if np.isnan(place['value']) else format_values([place['value']])[0]
        return f"<b>{html.escape(place['name'])}</b><br>{value_col}: {value}"

    def _fit_places(self, places: list, labeled: list, width: float, height: float, tilt: float = 1) -> None:
        """Convert the polygons of places to pixels, and choose the point that each label is about."""
        # Leave room for the labels on both sides
        longest = max((text_width(place['name']) for place in labeled), default=0) * LABEL_SIZE
        side = min(longest + 40, width * 0.2) if labeled else 5
        groups = [(polygon[0], place.get('lift', 0)) for place in places for polygon in place['polygons']]
        convert = fit_points(
            [outline for outline, _ in groups], width, height,
            side=side, bottom=SCALE_ROOM, top=5, lifts=[lift for _, lift in groups], tilt=tilt,
        )
        for place in places:
            place['polygons'] = tidy_polygons([[convert(ring) for ring in polygon] for polygon in place['polygons']])
            largest = max(place['polygons'], key=lambda polygon: abs(ring_area(polygon[0])))
            x, y = point_inside(largest[0])
            place['anchor'] = x, y + place.get('lift', 0)

    def _map_scale(self, name: str, colorscale, low: float, high: float, positions: list, ticks: list) -> go.Scatter:
        """Create a trace without points that shows the colors of a map, in its bottom left corner."""
        return go.Scatter(
            x=[None],
            y=[None],
            mode='markers',
            hoverinfo='skip',
            marker=dict(
                color=[low],
                cmin=low,
                cmax=high,
                colorscale=colorscale,
                showscale=True,
                colorbar=dict(
                    orientation='h',
                    x=0,
                    xanchor='left',
                    y=0,
                    yanchor='bottom',
                    lenmode='pixels',
                    len=240,
                    thickness=10,
                    xpad=10,
                    ypad=0,
                    outlinewidth=0,
                    title=dict(text=name, side='top', font_size=LABEL_SIZE),
                    tickvals=positions,
                    ticktext=[re.sub(r'\.0(?=[KMB]$)', '', short_number(tick)) for tick in ticks],
                    tickfont_size=LABEL_SIZE - 1,
                    ticks="",
                ),
            ),
        )

    def _finish_map(
        self, fig: go.Figure, title: str, subtitle: str, footer: str, margin: dict, width: float, height: float, **settings
    ) -> go.Figure:
        """Apply the layout of a map that is drawn in pixels."""
        return self._apply_layout(fig, title, subtitle, footer, **{
            **margin,
            'xaxis_visible': False,
            'xaxis_range': [0, width],
            'yaxis_visible': False,
            'yaxis_range': [0, height],
            'yaxis_scaleanchor': 'x',
            **settings,
        })