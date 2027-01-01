# Maps

Made by `docs/make_ai_files.py`. Do not edit.

These charts show where things happen. They are new in version 1.5.0.

In the examples, `provinces` has one row per place, `philippines` is a GeoJSON address, `viz` is a `Visualizer`.

## Get a map

Exploralytics works with any country or city, so you bring the outlines as a **GeoJSON** file with longitudes and
latitudes. Pass its path, its web address, the loaded dictionary or a GeoDataFrame. Good places to find one:

- [geoBoundaries](https://www.geoboundaries.org) has the regions and provinces of most countries, and often the towns.
- [Natural Earth](https://www.naturalearthdata.com) has the countries of the world.

Names have to match those on the map, apart from case and accents. If some do not, the error lists them with the
closest name, so that none goes missing from your map unnoticed. Most maps ask you to credit the source, which fits
in the `footer`.

## plot_landscape_map: landscape map

Every place rises with its value, which makes large differences visible at a glance. Colors follow the square root of
the value, to keep small places apart. Heights are exact.

High places hide what is behind them, and every island of a place has the height of the whole place. To compare
places closely, use the region map. Use `dark=False` for a light background.

**Data:** One row per place, with a total such as population or sales.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot, one row per place
- `geojson` (dict, str or path, required): Outlines of the places: GeoJSON, the path or web address of a GeoJSON file, or a GeoDataFrame. Needs degrees of longitude and latitude
- `place_col` (str, required): Column name for the places. Case and accents may differ from the map
- `value_col` (str, required): Column name for the height and color, without negative values
- `title` (str, default `'Where are the highest values?'`): Main title of plot
- `subtitle` (str, default `None`): Subtitle shown below main title. If None, tells what the height means
- `footer` (str, default `None`): Text to show at bottom of plot, such as the source of the map
- `geojson_key` (str, default `None`): Property of the map that holds the names of the places. If None, uses the one that matches the data best
- `max_labels` (int, default `10`): Most places to label, starting with the highest. Labels without room are left out
- `max_height` (float, default `0.35`): Height of the highest place, as a share of the figure
- `colorscale` (str or list, default `None`): Plotly colorscale for the values. If None, uses Inferno, or shades of the color of the Visualizer if dark is False
- `dark` (bool, default `True`): Whether to use a dark background

```python
fig = viz.plot_landscape_map(
    provinces, philippines, place_col='province', value_col='population_2024',
    title='Where do Filipinos live?', subtitle='Height and color show the population in 2024',
    footer='Population: PSA 2024 census. Outlines: geoBoundaries (NAMRIA, PSA, OCHA), CC BY 3.0 IGO',
)
```

## plot_region_map: region map

Colors every place by its value. Use it for rates, such as growth, density or an average. With totals, it mostly shows
which places have many people.

If there are values above and below zero, the scale has its middle at zero.

**Data:** One row per place, with a rate or an average.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot, one row per place
- `geojson` (dict, str or path, required): Outlines of the places: GeoJSON, the path or web address of a GeoJSON file, or a GeoDataFrame. Needs degrees of longitude and latitude
- `place_col` (str, required): Column name for the places. Case and accents may differ from the map
- `value_col` (str, required): Column name for the color
- `title` (str, default `'How do places compare?'`): Main title of plot
- `subtitle` (str, default `None`): Subtitle shown below main title. If None, names the columns
- `footer` (str, default `None`): Text to show at bottom of plot, such as the source of the map
- `geojson_key` (str, default `None`): Property of the map that holds the names of the places. If None, uses the one that matches the data best
- `max_labels` (int, default `5`): Most places to label, starting with the highest, or with those farthest from zero if there are values on both sides. Labels without room are left out
- `colorscale` (str or list, default `None`): Plotly colorscale for the values. If None, uses shades of the color of the Visualizer, or its diverging colorscale if there are values on both sides of zero

```python
fig = viz.plot_region_map(
    provinces, philippines, place_col='province', value_col='growth (%)',
    title='Where is the population growing?', subtitle='Change from the 2020 to the 2024 census',
    footer='Population: PSA censuses. Outlines: geoBoundaries (NAMRIA, PSA, OCHA), CC BY 3.0 IGO',
)
```

## plot_bubble_map: bubble map

Draws a circle at every position, with an area that follows the value. It needs no outlines. Without a `geojson`, it
shows lines of latitude and longitude.

**Data:** One row per position, with its latitude and longitude in degrees. Add up several rows of one position first.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot, one row per position
- `lat_col` (str, required): Column name for the latitude or longitude, in degrees
- `lon_col` (str, required): Column name for the latitude or longitude, in degrees
- `size_col` (str, default `None`): Column name for the area of the circles, without negative values. If None, all have the same size
- `text_col` (str, default `None`): Column name for the names of the positions
- `color_col` (str, default `None`): Column name for the color. Numbers with more than 10 different values get a continuous scale
- `title` (str, default `'Where does it happen?'`): Main title of plot
- `subtitle` (str, default `None`): Subtitle shown below main title. If None, tells what the circles mean
- `footer` (str, default `None`): Text to show at bottom of plot, such as the source of the map
- `geojson` (dict, str or path, default `None`): Land to draw below the circles: GeoJSON, the path or web address of a GeoJSON file, or a GeoDataFrame. If None, shows lines of latitude and longitude
- `max_labels` (int, default `15`): Most names to show, starting with the largest. Names that would overlap are left out

```python
stores = pd.DataFrame(
    [
        ('Manila', 14.60, 120.98, 920), ('Cebu City', 10.32, 123.89, 540), ('Davao City', 7.07, 125.61, 430),
        ('Iloilo City', 10.72, 122.56, 260), ('Baguio', 16.41, 120.59, 210), ('Cagayan de Oro', 8.48, 124.65, 190),
        ('Zamboanga City', 6.91, 122.07, 120), ('Naga', 13.62, 123.19, 90), ('Tacloban', 11.24, 125.00, 75),
    ],
    columns=['city', 'lat', 'lon', 'sales'],
)
fig = viz.plot_bubble_map(
    stores, lat_col='lat', lon_col='lon', size_col='sales', text_col='city', geojson=philippines,
    title='Which stores sell the most?', subtitle='Made-up sales in thousands',
    footer='Outlines: geoBoundaries (NAMRIA, PSA, OCHA), CC BY 3.0 IGO',
)
```
