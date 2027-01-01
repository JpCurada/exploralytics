.. _examples:

Examples
========

This page contains comprehensive examples for each plot type available in Exploralytics.

Setting Up Example Data
-----------------------

First, let's create some sample data to use in our examples::

    import pandas as pd
    import numpy as np
    from exploralytics import Visualizer
    
    # Create sample numerical data
    np.random.seed(42)
    data = {
        'sales': np.random.normal(1000, 200, 1000),
        'profit': np.random.normal(300, 80, 1000),
        'customers': np.random.normal(500, 150, 1000),
        'marketing_spend': np.random.normal(200, 50, 1000),
        'satisfaction': np.random.normal(4.2, 0.5, 1000)
    }
    df = pd.DataFrame(data)
    
    # Create sample categorical data
    categories = {
        'product_category': ['Electronics', 'Clothing', 'Food', 'Books', 'Sports'],
        'revenue': [120000, 85000, 65000, 45000, 35000]
    }
    df_categories = pd.DataFrame(categories)

Exploring a New Dataset
-----------------------

Let Exploralytics choose the charts, then check what is missing::

    viz = Visualizer()
    charts = viz.explore(df)
    charts.show()

    viz.plot_missing_values(
        df,
        title='How complete is the sales data?'
    )

1. Histogram Plots
------------------

Single Column Histogram
~~~~~~~~~~~~~~~~~~~~~~~

Create a histogram for a single column::

    viz.plot_histograms(
        df,
        specific_cols=['sales'],
        title='Sales Distribution',
        subtitle='Distribution of sales values',
        show_mean=True,
        show_median=True
    )

Multiple Column Histograms
~~~~~~~~~~~~~~~~~~~~~~~~~~

Create histograms for multiple columns in a grid::

    viz.plot_histograms(
        df,
        num_cols=2,
        title='Key Metrics Distribution',
        subtitle='Distribution of various business metrics',
        show_mean=True
    )

2. Correlation Matrix
---------------------

Create a correlation heatmap::

    viz.plot_correlation_map(
        df,
        title='Correlation Analysis',
        subtitle='Relationship between different metrics',
        footer='Data from Q3 2023'
    )

Customization options:

* Custom color scale
* Interactive hover information
* Automatic handling of upper triangle

3. Correlation with Target
--------------------------

Analyze feature correlations with a target variable::

    viz.plot_correlation_with_target(
        df,
        target_column='profit',
        title='Profit Correlations',
        subtitle='How different metrics correlate with profit',
        footer='Based on 2023 data',
        positive_color='teal',
        negative_color='orange'
    )

Features:

* Automatic sorting by correlation strength
* Color coding for positive/negative correlations
* Interactive tooltips

4. Horizontal Bar Plot
----------------------

Simple Category Distribution
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Create a simple horizontal bar plot::

    viz.plot_hbar(
        df_categories,
        x_col='product_category',
        title='Product Categories',
        subtitle='Distribution of product categories'
    )

Advanced Bar Plot
~~~~~~~~~~~~~~~~~

Create a bar plot with highlighting and reference line::

    viz.plot_hbar(
        df_categories,
        x_col='product_category',
        y_col='revenue',
        title='Revenue by Category',
        subtitle='Total revenue for each product category',
        add_hline=True,                    # Add mean line
        top_n=3,                           # Show only top 3
        highlight_top_n=(2, '#2E75B6'),    # Highlight top 2 in blue
        highlight_low_n=(1, '#FF9999')     # Highlight bottom 1 in red
    )

5. Dot Plot
-----------

Basic Dot Plot
~~~~~~~~~~~~~~

Create a simple dot plot::

    viz.plot_dot(
        df_categories,
        x_col='product_category',
        y_col='revenue',
        title='Revenue by Category',
        subtitle='Revenue distribution across product categories'
    )

Advanced Dot Plot
~~~~~~~~~~~~~~~~~

Create a dot plot with reference line and highlighting::

    viz.plot_dot(
        df_categories,
        x_col='product_category',
        y_col='revenue',
        title='Revenue by Category',
        subtitle='Revenue distribution across product categories',
        add_hline_at=('Average', 70000),    # Add reference line
        highlight_top_n=(2, '#2E75B6'),     # Highlight top 2
        highlight_low_n=(1, '#FF9999')      # Highlight bottom 1
    )

6. More Chart Types
-------------------

The examples in this section use order data::

    rng = np.random.default_rng(42)
    sub_categories = {
        'Phones': 'Technology', 'Copiers': 'Technology',
        'Chairs': 'Furniture', 'Tables': 'Furniture',
        'Paper': 'Office Supplies', 'Binders': 'Office Supplies', 'Storage': 'Office Supplies',
    }
    orders = pd.DataFrame({
        'order_date': pd.Timestamp('2023-01-01') + pd.to_timedelta(rng.integers(0, 730, 2000), unit='D'),
        'ship_mode': rng.choice(['Same Day', 'First Class', 'Standard Class'], 2000),
        'segment': rng.choice(['Consumer', 'Corporate'], 2000),
        'sub_category': rng.choice(list(sub_categories), 2000),
        'sales': rng.gamma(2, 100, 2000),
    })
    orders['category'] = orders['sub_category'].map(sub_categories)
    orders['year'] = orders['order_date'].dt.year
    orders['profit'] = orders['sales'] * rng.normal(0.15, 0.1, 2000)
    orders['days_to_ship'] = orders['ship_mode'].map(
        {'Same Day': 0.5, 'First Class': 2, 'Standard Class': 5}
    ) * rng.gamma(8, 1 / 8, 2000)

    yearly_sales = orders.pivot_table(index='category', columns='year', values='sales', aggfunc='sum')
    yearly_sales.columns = yearly_sales.columns.astype(str)
    yearly_sales = yearly_sales.reset_index()

    sensitivity = pd.DataFrame({
        'driver': ['Discount', 'Shipping cost', 'Order volume'],
        'low': [131000, 108000, 82000],
        'high': [64000, 93000, 119000],
    })

Split Violin
~~~~~~~~~~~~

Compares the distributions of two groups back to back. Needs exactly two groups::

    viz.plot_split_violin(
        orders,
        x_col='ship_mode',
        y_col='days_to_ship',
        split_col='segment',
        order=['Same Day', 'First Class', 'Standard Class']
    )

Raincloud
~~~~~~~~~

Shows the shape, a box plot and every data point of each category::

    viz.plot_raincloud(
        orders,
        x_col='ship_mode',
        y_col='days_to_ship'
    )

Waffle
~~~~~~

Shows each category as a share of 100 squares. Best with five categories or fewer::

    viz.plot_waffle(
        orders,
        x_col='category',
        y_col='sales'
    )

Sunburst
~~~~~~~~

Shows a hierarchy as rings, from the center outwards::

    viz.plot_sunburst(
        orders,
        path_cols=['category', 'sub_category'],
        value_col='sales'
    )

Treemap Bar
~~~~~~~~~~~

Shows the total per bar, the share of each category and the mix inside it::

    viz.plot_treemap_bar(
        orders,
        bar_col='year',
        category_col='category',
        tile_col='sub_category',
        value_col='sales'
    )

Stream
~~~~~~

Shows how category totals rise and fall over time. Hover to read exact values::

    viz.plot_stream(
        orders,
        date_col='order_date',
        category_col='category',
        value_col='sales',
        freq='MS'
    )

Heatmap with Totals
~~~~~~~~~~~~~~~~~~~

Adds column and row totals to a heatmap. Counts rows unless ``value_col`` is given::

    viz.plot_heatmap_with_totals(
        orders,
        x_col='ship_mode',
        y_col='category'
    )

Scatter with Density
~~~~~~~~~~~~~~~~~~~~

Puts points over hexagons shaded by count, for data with too many points to tell apart::

    viz.plot_scatter_density(
        orders,
        x_col='sales',
        y_col='profit',
        num_hexes=40,
        point_opacity=0.3
    )

Dumbbell
~~~~~~~~

Connects a start and an end value per category, sorted by change. Needs one row per category::

    viz.plot_dumbbell(
        yearly_sales,
        x_col='category',
        start_col='2023',
        end_col='2024'
    )

Tornado
~~~~~~~

Shows how far each driver moves an outcome from its baseline, biggest swing at the top::

    viz.plot_tornado(
        sensitivity,
        x_col='driver',
        low_col='low',
        high_col='high',
        baseline=100000
    )

Real-World Examples
-------------------

Sales Analysis
~~~~~~~~~~~~~~

Here's a complete example analyzing sales data::

    # Load sales data
    sales_data = pd.read_csv('sales.csv')
    
    # Create visualizer
    viz = Visualizer(template='plotly_white')
    
    # Distribution of sales
    viz.plot_histograms(
        sales_data,
        specific_cols=['daily_sales'],
        title='Daily Sales Distribution',
        show_mean=True
    )
    
    # Sales by category
    viz.plot_hbar(
        sales_data,
        x_col='category',
        y_col='total_sales',
        title='Sales by Category',
        highlight_top_n=(3, '#2E75B6')
    )
    
    # Correlation analysis
    viz.plot_correlation_map(
        sales_data,
        title='Sales Metrics Correlation'
    )

Customer Analysis
~~~~~~~~~~~~~~~~~

Example of customer data analysis::

    # Load customer data
    customer_data = pd.read_csv('customers.csv')
    
    # Customer satisfaction distribution
    viz.plot_histograms(
        customer_data,
        specific_cols=['satisfaction_score'],
        title='Customer Satisfaction Distribution'
    )
    
    # Correlation with satisfaction
    viz.plot_correlation_with_target(
        customer_data,
        target_column='satisfaction_score',
        title='Factors Affecting Satisfaction'
    )

Words in Customer Reviews
-------------------------

Find out what happy and unhappy customers mention::

    reviews = pd.DataFrame({
        'review': ['Ang bilis ng delivery, sulit!', 'Late delivery and a broken box'] * 20,
        'verdict': ['Happy', 'Unhappy'] * 20
    })

    viz.plot_top_words(reviews, text_col='review', title='What do customers mention?')
    viz.plot_word_comparison(reviews, text_col='review', group_col='verdict')
    viz.plot_word_pairs(reviews, text_col='review')
