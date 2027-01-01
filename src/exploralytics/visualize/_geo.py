"""Places, outlines and labels behind the maps."""

import difflib
import heapq
import html
import json
import os
import re
import unicodedata
import urllib.request
from collections import Counter

import numpy as np

from ._text import text_width
from .utils import category_label

LABEL_SIZE = 12  # Font size of the labels on maps


def load_features(geojson) -> list[dict]:
    """
    List the areas of a GeoJSON map.

    Parameters
    ----------
    geojson : dict, str or path
        GeoJSON, the path or web address of a GeoJSON file, or a GeoDataFrame

    Returns
    -------
    list of dict
        Features with a Polygon or MultiPolygon
    """
    if isinstance(geojson, (str, os.PathLike)):
        source = os.fspath(geojson)
        if re.match(r"(https?|file)://", source):
            with urllib.request.urlopen(source, timeout=30) as response:
                geojson = json.load(response)
        else:
            with open(source, encoding="utf-8") as file:
                geojson = json.load(file)
    geojson = getattr(geojson, "__geo_interface__", geojson)
    if isinstance(geojson, dict) and geojson.get("type") == "Topology":
        raise ValueError("geojson is a TopoJSON file, convert it to GeoJSON first")
    features = geojson.get("features") if isinstance(geojson, dict) else None
    areas = [
        feature for feature in features or []
        if (feature.get("geometry") or {}).get("type") in ("Polygon", "MultiPolygon")
        and feature["geometry"]["coordinates"]
    ]
    if not areas:
        raise ValueError("geojson must be a GeoJSON FeatureCollection with Polygon or MultiPolygon areas")
    return areas


def name_key(name) -> str:
    """Simplify a name for matching, so that case, accents and extra spaces do not matter."""
    plain = unicodedata.normalize("NFKD", category_label(name))
    return " ".join("".join(c for c in plain if not unicodedata.combining(c)).casefold().split())


def match_places(features: list, names: list, column: str, key: str = None) -> tuple[list, list]:
    """
    Name each area of a map, and check that every name in the data is one of them.

    Parameters
    ----------
    features : list of dict
        Areas from load_features
    names : list
        Names in the data
    column : str
        Column of the names, for error messages
    key : str, optional
        Property of the areas that holds the names. If None, uses the one that fits best

    Returns
    -------
    tuple
        The label and the matching key of each area
    """
    # The id of a feature is next to its properties, not one of them
    described = [
        {**({"id": feature["id"]} if "id" in feature else {}), **(feature.get("properties") or {})}
        for feature in features
    ]
    options = list(dict.fromkeys(name for properties in described for name in properties))
    wanted = {name_key(name): name for name in names}

    def keys_of(option):
        return ["" if properties.get(option) is None else name_key(properties[option]) for properties in described]

    if key is None:
        scores = {option: len(wanted.keys() & set(keys_of(option))) for option in options}
        key = max(scores, key=scores.get, default=None)
        if key is None or not scores[key]:
            examples = ", ".join(f"{option} ({described[0].get(option)!r})" for option in options[:8])
            raise ValueError(
                f"No place in '{column}' is on the map, such as {names[0]!r}. "
                f"The map describes its areas by: {examples or 'nothing'}"
            )
    elif key not in options:
        raise ValueError(f"The map has no property '{key}'. It has: {', '.join(map(str, options))}")

    keys = keys_of(key)
    missing = [place for place in wanted if place not in set(keys)]
    if missing:
        labels = {place: properties.get(key) for place, properties in zip(keys, described) if place}
        shown = []
        for place in missing[:5]:
            close = difflib.get_close_matches(place, labels, n=1)
            shown.append(f"{wanted[place]!r}" + (f" (did you mean {labels[close[0]]!r}?)" if close else ""))
        more = f" and {len(missing) - 5} more" if len(missing) > 5 else ""
        raise ValueError(
            f"{len(missing)} of {len(wanted)} places in '{column}' are not on the map: {', '.join(shown)}{more}. "
            f"Rename them to match '{key}' of the map, or leave out those rows"
        )
    return ["" if properties.get(key) is None else category_label(properties[key]) for properties in described], keys


def read_outlines(feature: dict) -> list[list]:
    """List the polygons of an area. Each is a list of rings: the outline, then any holes."""
    geometry = feature["geometry"]
    polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
    outlines = [
        [np.array([point[:2] for point in ring], dtype=float) for ring in polygon if len(ring) >= 4]
        for polygon in polygons
    ]
    return [polygon for polygon in outlines if polygon]


def flatten_earth(longitudes, latitudes, tilt: float = 1):
    """
    Choose how to put longitudes and latitudes on a plane without stretching the middle of the map.

    Returns a function that converts an array of points. Maps that cross the 180th meridian,
    such as one of Fiji, stay in one piece.
    """
    longitudes, latitudes = np.asarray(longitudes), np.asarray(latitudes)
    if not (np.abs(latitudes) <= 90.01).all() or not (np.abs(longitudes) <= 360).all():
        raise ValueError("Maps need coordinates in degrees of longitude and latitude (EPSG:4326)")
    moved = np.where(longitudes < 0, longitudes + 360, longitudes)
    crosses = np.ptp(moved) < np.ptp(longitudes) * 0.9
    squeeze = max(np.cos(np.radians((latitudes.min() + latitudes.max()) / 2)), 0.1)

    def convert(points):
        x = np.where(points[:, 0] < 0, points[:, 0] + 360, points[:, 0]) if crosses else points[:, 0]
        return np.column_stack([x * squeeze, points[:, 1] * tilt])

    return convert


def fit_points(
    groups: list, width: float, height: float, side: float, bottom: float, top: float, lifts: list = None, tilt: float = 1
):
    """
    Choose how to put longitudes and latitudes in a figure, in pixels.

    Parameters
    ----------
    groups : list of numpy.ndarray
        Points that must fit, as longitude and latitude
    width, height : float
        Size of the figure
    side, bottom, top : float
        Space to leave free
    lifts : list of float, optional
        Height in pixels that each group is raised by
    tilt : float, optional
        How long a distance to the north looks (default: 1)

    Returns
    -------
    function
        Converts an array of points
    """
    everything = np.concatenate(groups)
    convert = flatten_earth(everything[:, 0], everything[:, 1], tilt)
    flat = [convert(group) for group in groups]
    lifts = [0] * len(groups) if lifts is None else lifts
    corner = np.min([group.min(axis=0) for group in flat], axis=0)
    size = np.max([group.max(axis=0) for group in flat], axis=0) - corner
    size = np.maximum(size, 0.01)  # A single point has no size
    space = height - bottom - top
    scale = min(
        max(width - 2 * side, width * 0.3) / size[0],
        *((space - lift) / max(group[:, 1].max() - corner[1], 0.01) for group, lift in zip(flat, lifts)),
    )
    reach = max((group[:, 1].max() - corner[1]) * scale + lift for group, lift in zip(flat, lifts))
    start = np.array([(width - size[0] * scale) / 2, bottom + (space - reach) / 2])
    return lambda points: (convert(points) - corner) * scale + start


def ring_area(ring: np.ndarray) -> float:
    """Area of a closed ring, positive if it runs counterclockwise."""
    x, y = (ring - ring[0]).T
    return float((x[:-1] * y[1:] - x[1:] * y[:-1]).sum() / 2)


def simplify(ring: np.ndarray, tolerance: float) -> np.ndarray:
    """Leave out points that are closer to the line than the tolerance (Douglas-Peucker)."""
    keep = np.zeros(len(ring), dtype=bool)
    # Start from the point farthest away, as the first and last point are the same
    middle = int(np.argmax(((ring - ring[0]) ** 2).sum(axis=1)))
    keep[[0, middle, -1]] = True
    parts = [(0, middle), (middle, len(ring) - 1)]
    while parts:
        start, end = parts.pop()
        if end - start < 2:
            continue
        line, points = ring[end] - ring[start], ring[start + 1:end] - ring[start]
        length = np.hypot(*line)
        if length > 0:
            distance = np.abs(line[0] * points[:, 1] - line[1] * points[:, 0]) / length
        else:
            distance = np.hypot(*points.T)
        farthest = int(distance.argmax())
        if distance[farthest] > tolerance:
            split = start + 1 + farthest
            keep[split] = True
            parts += [(start, split), (split, end)]
    return ring[keep]


def tidy_polygons(polygons: list, tolerance: float = 0.4, smallest: float = 3) -> list:
    """
    Simplify the polygons of one area, in pixels, and leave out those too small to see.

    Always keeps the largest one. Outlines run counterclockwise and holes clockwise.
    """
    sizes = [abs(ring_area(polygon[0])) for polygon in polygons]
    result = []
    for polygon, size in zip(polygons, sizes):
        if size < smallest and size < max(sizes):
            continue
        rings = []
        for i, ring in enumerate(polygon):
            if i and abs(ring_area(ring)) < smallest:
                continue
            short = simplify(ring, tolerance)
            if len(short) < 4:
                short = ring
            rings.append(short if (ring_area(short) > 0) == (i == 0) else short[::-1])
        result.append(rings)
    return result


def joined(rings: list, lift: float = 0) -> tuple[list, list]:
    """Put rings in one pair of x and y lists, with a gap after each."""
    x, y = [], []
    for ring in rings:
        x += [*ring[:, 0].round(2).tolist(), None]
        y += [*(ring[:, 1] + lift).round(2).tolist(), None]
    return x[:-1], y[:-1]


def find_walls(rings: list, height: float) -> dict:
    """
    List the sides of a raised polygon that face a reader in the south.

    Returns the outlines of the walls by the direction they face, "east" or "west".
    """
    walls = {"east": [], "west": []}
    for ring in rings:
        steps = np.diff(ring, axis=0)
        # The inside is on the left of every line, so those that go right have it behind them
        facing = np.where(steps[:, 0] <= 0, "", np.where(steps[:, 1] > 0, "east", "west"))
        start = 0
        for end in range(1, len(facing) + 1):
            if end < len(facing) and facing[end] == facing[start]:
                continue
            if facing[start]:
                foot = ring[start:end + 1]
                walls[facing[start]].append(np.vstack([foot, foot[::-1] + [0, height], foot[:1]]))
            start = end
    return walls


def _crossings(ring: np.ndarray, position: float, axis: int = 0) -> np.ndarray:
    """Find where a ring crosses a vertical line (axis 0) or a horizontal one (axis 1), sorted."""
    a, b = ring[:-1], ring[1:]
    hit = (a[:, axis] > position) != (b[:, axis] > position)
    a, b = a[hit], b[hit]
    share = (position - a[:, axis]) / (b[:, axis] - a[:, axis])
    return np.sort(a[:, 1 - axis] + share * (b[:, 1 - axis] - a[:, 1 - axis]))


def back_to_front(outlines: list, step: float = 1.5) -> list[int]:
    """
    Order outlines so that those nearer to a reader in the south are drawn later.

    Looks at which outline is behind which along vertical lines, as the middle or the
    edge of an outline alone gives the wrong order for long or curved ones.
    """
    left, right = min(o[:, 0].min() for o in outlines), max(o[:, 0].max() for o in outlines)
    lines = np.arange(left + step / 2, right, step)
    along = [[] for _ in lines]
    for i, outline in enumerate(outlines):
        first, last = np.searchsorted(lines, [outline[:, 0].min(), outline[:, 0].max()])
        for line in range(first, last):
            ends = _crossings(outline, lines[line])
            along[line] += [(-(low + high) / 2, i) for low, high in zip(ends[::2], ends[1::2])]

    behind = Counter()
    for line in along:
        order = [i for _, i in sorted(line)]
        behind.update((a, b) for a, b in zip(order, order[1:]) if a != b)
    # Curved borders put two outlines both behind and in front of each other. The longer part wins
    after, waiting = [[] for _ in outlines], [0] * len(outlines)
    for (a, b), count in behind.items():
        if count > behind.get((b, a), 0):
            after[a].append(b)
            waiting[b] += 1

    top = [-outline[:, 1].max() for outline in outlines]
    ready = [(top[i], i) for i in range(len(outlines)) if not waiting[i]]
    heapq.heapify(ready)
    rest = sorted(range(len(outlines)), key=top.__getitem__)
    result, done = [], set()
    while len(result) < len(outlines):
        if ready:
            _, i = heapq.heappop(ready)
        else:  # Outlines that surround each other: take the one that reaches farthest back
            i = next(i for i in rest if i not in done)
        if i in done:
            continue
        done.add(i)
        result.append(i)
        for other in after[i]:
            waiting[other] -= 1
            if not waiting[other]:
                heapq.heappush(ready, (top[other], other))
    return result


def point_inside(ring: np.ndarray) -> tuple[float, float]:
    """Find a point well inside a ring, near its middle."""
    y = (ring[:, 1].min() + ring[:, 1].max()) / 2
    ends = _crossings(ring, y, axis=1)
    if len(ends) < 2:
        return tuple(ring.mean(axis=0))
    gaps = ends[1::2] - ends[::2]
    widest = int(gaps.argmax())
    return float(ends[2 * widest] + gaps[widest] / 2), float(y)


def _cross(a, b, c, d) -> bool:
    """Tell whether the line from a to b crosses the line from c to d."""
    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]) > 0

    return side(a, b, c) != side(a, b, d) and side(c, d, a) != side(c, d, b)


def labels_beside(points: list, sizes: list, outlines: list, width: float, height: float, corner: tuple = (0, 0)) -> list:
    """
    Place labels next to a map, each joined to its point by a line.

    Parameters
    ----------
    points : list of tuple
        Points that the labels are about, the most important first
    sizes : list of tuple
        Width and height of each label
    outlines : list of numpy.ndarray
        Everything that is drawn, which labels may not cover
    width, height : float
        Size of the figure
    corner : tuple of float, optional
        Width and height of the bottom left corner, which stays free

    Returns
    -------
    list of tuple or None
        The x and y of the inner edge of each label and the side of the map it is on, "left"
        or "right". None if there is no room nearby
    """
    # Left and right edge of the map in rows of 4 pixels
    row = 4
    rows = int(height // row) + 1
    left, right = np.full(rows, np.inf), np.full(rows, -np.inf)
    for outline in outlines:
        a, b = outline[:-1], outline[1:]
        pieces = int(np.abs(b - a).max(initial=0) // row) + 2
        share = np.linspace(0, 1, pieces)[:, None, None]
        x, y = (a + (b - a) * share).reshape(-1, 2).T
        index = np.clip(y // row, 0, rows - 1).astype(int)
        np.minimum.at(left, index, x)
        np.maximum.at(right, index, x)

    boxes, lines, placed = [], [], []
    for (x, y), (label_width, label_height) in zip(points, sizes):
        best = None
        for shift in range(-140, 141, 10):
            middle = y + shift
            low, high = middle - label_height / 2, middle + label_height / 2
            if low < 0 or high > height:
                continue
            near = slice(max(int((low - 6) // row), 0), int((high + 6) // row) + 1)
            for side, edge in (("left", min(left[near].min(), x) - 24), ("right", max(right[near].max(), x) + 24)):
                box = (edge - label_width, edge, low, high) if side == "left" else (edge, edge + label_width, low, high)
                if box[0] < 0 or box[1] > width or (box[0] < corner[0] and low < corner[1]):
                    continue
                if any(box[1] > o[0] - 6 and box[0] < o[1] + 6 and high > o[2] - 4 and low < o[3] + 4 for o in boxes):
                    continue
                cost = np.hypot(edge - x, middle - y)
                if cost > max(width * 0.25, 150):  # Hard to follow
                    continue
                line = ((edge, middle), (x, y))
                crossing = any(_cross(*line, *other) for other in lines) or any(
                    _cross(*line, (o[0], o[2]), (o[1], o[3])) or _cross(*line, (o[0], o[3]), (o[1], o[2])) for o in boxes
                ) or any(
                    _cross(*other, (box[0], low), (box[1], high)) or _cross(*other, (box[0], high), (box[1], low))
                    for other in lines
                )
                if crossing:
                    continue
                if best is None or cost < best[0]:
                    best = cost, (edge, middle, side), box, line
        if best is None:
            placed.append(None)
            continue
        placed.append(best[1])
        boxes.append(best[2])
        lines.append(best[3])
    return placed


def tick_values(low: float, high: float, root: bool = False) -> list[float]:
    """Choose round values for a scale. With root=True, for one that goes by the square root from zero."""
    if not high > low:
        return [low]
    if root:
        ticks, last = [], np.inf
        for power in range(int(np.floor(np.log10(high))), int(np.floor(np.log10(high))) - 4, -1):
            for digit in (5, 2, 1):
                value = digit * 10.0 ** power
                if value <= high and last - np.sqrt(value / high) >= 0.2:
                    ticks.append(value)
                    last = np.sqrt(value / high)
        return ticks[::-1]
    rough = (high - low) / 4
    size = 10.0 ** np.floor(np.log10(rough))
    step = next(size * digit for digit in (1, 2, 5, 10) if size * digit >= rough * 0.8)
    return [round(i * step, 12) + 0.0 for i in range(int(np.ceil(low / step - 1e-9)), int(np.floor(high / step + 1e-9)) + 1)]


def short_number(value: float) -> str:
    """Format a number for a label, such as 14.0M, 310K, 10.5K, 4,200 or 2.5."""
    size = abs(value)
    for limit, unit in ((999_950_000, "B"), (999_500, "M")):
        if size >= limit:
            return f"{value / {'B': 1e9, 'M': 1e6}[unit]:,.1f}{unit}"
    if size >= 99_950:
        return f"{value / 1000:.0f}K"
    if size >= 10_000:
        return f"{value / 1000:.1f}K"
    if size >= 999.5:
        return f"{value:,.0f}"
    return f"{value:.3g}"


def label_places(places: list, outlines: list, width: float, height: float, corner: tuple) -> list[dict]:
    """
    Create annotations with the name and value of places, next to the map.

    Parameters
    ----------
    places : list of dict
        The name, value and anchor of each place, the most important first
    outlines, width, height, corner
        See labels_beside
    """
    texts = [(place["name"], short_number(place["value"])) for place in places]
    # Bold names are wider
    sizes = [(max(text_width(name) * 1.08, text_width(value)) * LABEL_SIZE, LABEL_SIZE * 2.6) for name, value in texts]
    spots = labels_beside([place["anchor"] for place in places], sizes, outlines, width, height, corner)
    return [
        dict(
            x=place["anchor"][0],
            y=place["anchor"][1],
            ax=spot[0],
            ay=spot[1],
            axref="x",
            ayref="y",
            text=f"<b>{html.escape(name)}</b><br>{value}",
            xanchor="right" if spot[2] == "left" else "left",
            align="right" if spot[2] == "left" else "left",
            font_size=LABEL_SIZE,
            arrowcolor="#9AA0AC",
            arrowwidth=1,
            arrowhead=6,
            arrowsize=0.6,
        )
        for place, (name, value), spot in zip(places, texts, spots) if spot
    ]
