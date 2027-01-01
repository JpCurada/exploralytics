Maps
====

These charts show where things happen. They are new in version 1.5.0. The examples use the :ref:`provinces <sample-provinces>` data.

Get a map
---------

Exploralytics works with any country or city, so you bring the outlines as a **GeoJSON** file with longitudes and
latitudes. Pass its path, its web address, the loaded dictionary or a GeoDataFrame. Good places to find one:

- `geoBoundaries <https://www.geoboundaries.org>`_ has the regions and provinces of most countries, and often the towns.
- `Natural Earth <https://www.naturalearthdata.com>`_ has the countries of the world.

Names have to match those on the map, apart from case and accents. If some do not, the error lists them with the
closest name, so that none goes missing from your map unnoticed. Most maps ask you to credit the source, which fits
in the ``footer``.

Landscape map
-------------

Every place rises with its value, which makes large differences visible at a glance. Colors follow the square root of
the value, to keep small places apart. Heights are exact.

High places hide what is behind them, and every island of a place has the height of the whole place. To compare
places closely, use the region map. Use ``dark=False`` for a light background.

.. chart:: landscape_map
   :data: One row per place, with a total such as population or sales.

Region map
----------

Colors every place by its value. Use it for rates, such as growth, density or an average. With totals, it mostly shows
which places have many people.

If there are values above and below zero, the scale has its middle at zero.

.. chart:: region_map
   :data: One row per place, with a rate or an average.

Bubble map
----------

Draws a circle at every position, with an area that follows the value. It needs no outlines. Without a ``geojson``, it
shows lines of latitude and longitude.

.. chart:: bubble_map
   :data: One row per position, with its latitude and longitude in degrees. Add up several rows of one position first.
