import re
import textwrap

import plotly.graph_objects as go
import pandas as pd
import numpy as np
import plotly.express as px
from plotly.subplots import make_subplots

from . import exploration
from ._geometry import hexbin, squarify, whole_percentages
from .utils import (
    identify_num_rows,
    highlight_bars_colors,
    add_footer,
    category_label,
    check_data,
    check_part_to_whole,
    check_unique,
    format_values,
    ordered_categories
)

# Colors for categories after the first, which uses the instance color. The order
# keeps neighbors distinguishable with color vision deficiency, so do not shuffle it.
CATEGORY_COLORS = ["#257DE0", "#F47230", "#00B894", "#6A4CE2", "#F2A600", "#EE7FAC"]
NEUTRAL_COLOR = "#9E9E9E"
EMPTY_COLOR = "#E0E0E0"


class Visualizer:
    """
    A class to create and customize data visualizations using Plotly.

    This class provides methods to generate various plots with consistent styling and formatting. It allows customization of plot colors, dimensions, templates, and other visual elements.

    Attributes
    ----------
    color : str
        Color code for plot elements (default: "#94C973")
    height : int
        Height of the plot in pixels (default: 768)
    width : int
        Width of the plot in pixels (default: 1366)
    template : str
        Plotly template name (default: "simple_white")
    colorscale : list
        Colorscale for the plot (default: px.colors.diverging.Earth)
    texts_font_style : str, optional
        Font style for text elements in the plot (default: None)

    title_bold : bool
        Flag to set the plot title in bold (default: False)

    Methods
    -------
    __init__(color="#94C973", height=768, width=1366, template="simple_white", colorscale=px.colors.diverging.Earth, texts_font_style=None, title_bold=False)
        Initializes the Visualizer with the specified parameters.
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
        every category and the correlations. Adds the pair of numbers with the strongest
        correlation, and the category whose groups differ the most, if there are any. Each
        chart is named after the plot method that made it, so you can make your own version.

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
        # Do not round a few missing values to 0%, or a few present ones to 100%
        labels = [
            "<0.1%" if share < 0.001 else ">99.9%" if 0.999 < share < 1 else f"{share:.1%}"
            for share in shares
        ]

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
            List of specific columns to plot (default: empty list, plots all numerical columns)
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
        font_family : str, optional
            Font family for text elements (default: None)
        title_bold : bool, optional
            Whether to make title text bold (default: False)
        
        Returns
        -------
        plotly.graph_objects.Figure
            Figure containing the histogram subplots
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
        footer: str = None
    ) -> go.Figure:
        """
        Create a horizontal bar chart showing how each feature correlates with a target variable.

        This visualization helps identify which features have strong positive or negative 
        relationships with the target variable. Positive correlations are shown in blue,
        negative in light red. Values range from -1 (perfect negative correlation) to 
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

        Returns
        -------
        plotly.graph_objects.Figure
            Interactive bar chart showing correlation coefficients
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

        # Assign colors based on correlation direction:
        # Light red for negative correlations, blue for positive
        colors = ['#FF9999' if c < 0 else '#2E75B6' for c in correlations]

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
            Name of column for bar lengths. If None, shows value counts of x_col
        title : str, optional
            Main title of plot (default: "How distributed are the categories?")
        subtitle : str, optional
            Subtitle shown below main title (default: "Horizontal bar plot of categories")
        footer : str, optional
            Text to show at bottom of plot
        top_n : int, optional
            Number of bars to show. If None, shows all
        add_hline : bool, optional
            Whether to add mean line (default: False)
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
            If None, every category is drawn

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
            Keep only the n drivers with the biggest swing. If None, every driver is drawn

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
