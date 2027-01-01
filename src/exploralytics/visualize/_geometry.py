"""Layout calculations behind the waffle, treemap bar and density plots."""

import numpy as np


def whole_percentages(values) -> list[int]:
    """
    Convert values to whole percentages that sum to exactly 100.

    Rounds down, then gives the leftover points to the largest remainders.
    """
    shares = np.asarray(values, dtype=float)
    shares = shares / shares.sum() * 100
    result = np.floor(shares).astype(int)
    leftover = 100 - result.sum()
    result[np.argsort(-(shares - result), kind="stable")[:leftover]] += 1
    return result.tolist()


def squarify(values, x: float, y: float, width: float, height: float) -> list[tuple]:
    """
    Split a rectangle into tiles with areas proportional to values.

    Parameters
    ----------
    values : list of float
        Positive values, sorted from highest to lowest
    x, y, width, height : float
        Rectangle to fill, in units where one x unit looks as long as one y unit

    Returns
    -------
    list of tuple
        One (x, y, width, height) per value, in the same order
    """
    areas = [v * width * height / sum(values) for v in values]
    tiles = []
    while areas:
        side = min(width, height)

        # Grow the strip along the shorter side while its tiles get squarer
        def worst_ratio(strip):
            thickness = sum(strip) / side
            return max(max(thickness ** 2 / a, a / thickness ** 2) for a in strip)

        count = 1
        while count < len(areas) and worst_ratio(areas[:count + 1]) <= worst_ratio(areas[:count]):
            count += 1
        strip, areas = areas[:count], areas[count:]

        thickness = sum(strip) / side
        offset = 0
        for area in strip:
            length = area / thickness
            if width >= height:
                tiles.append((x, y + offset, thickness, length))
            else:
                tiles.append((x + offset, y, length, thickness))
            offset += length
        if width >= height:
            x, width = x + thickness, width - thickness
        else:
            y, height = y + thickness, height - thickness
    return tiles


def hexbin(x, y, hex_width: float, row_height: float) -> tuple:
    """
    Count points per hexagon, for pointy-top hexagons.

    Parameters
    ----------
    x, y : numpy.ndarray
        Point coordinates
    hex_width : float
        Width of a hexagon in x units
    row_height : float
        Distance between every second row of hexagons in y units. Hexagons are
        regular when this looks sqrt(3) times as long as hex_width.

    Returns
    -------
    tuple of numpy.ndarray
        Hexagon center x, center y and point count
    """
    u, v = x / hex_width, y / row_height

    # Hexagon centers form two offset rectangular grids. Pick the nearer center.
    u1, v1 = np.round(u), np.round(v)
    u2, v2 = np.floor(u) + 0.5, np.floor(v) + 0.5
    first = (u - u1) ** 2 + 3 * (v - v1) ** 2 <= (u - u2) ** 2 + 3 * (v - v2) ** 2
    centers = np.column_stack([np.where(first, u1, u2), np.where(first, v1, v2)])
    centers, counts = np.unique(centers, axis=0, return_counts=True)
    return centers[:, 0] * hex_width, centers[:, 1] * row_height, counts
