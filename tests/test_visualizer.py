import importlib
import json
import re
import runpy
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import pytest

import exploralytics
from exploralytics import Visualizer
from exploralytics.visualize._geo import back_to_front, match_places, short_number, simplify, tick_values
from exploralytics.visualize._geometry import hexbin, squarify, whole_percentages
from exploralytics.visualize._stopwords import ENGLISH, FILIPINO, NEGATIONS
from exploralytics.visualize._text import (
    WordCounts, find_themes, group_related, layout_islands, place_labels, reduce_to_plane, split_phrases
)
from exploralytics.visualize.utils import _wrap_html, category_label, format_values, highlight_bars_colors, identify_num_rows, ordered_categories

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def df():
    rng = np.random.default_rng(0)
    return pd.DataFrame({
        "a": rng.normal(size=20),
        "b": rng.normal(size=20),
        "small_int": np.arange(20, dtype="int32"),
        "group": list("wxyz") * 5,
        "text": ["good food", "good service, bad food", "Hindi masarap ang food", None] * 5,
        "half": ["first"] * 10 + ["second"] * 10,
        "date": pd.date_range("2024-01-15", periods=20, freq="7D"),
    })


@pytest.fixture
def totals():
    return pd.DataFrame({"group": ["low", "high", "mid"], "value": [1.0, 3.0, 2.0], "later": [2.0, 0.0, 2.5]})


def square(name, x, y, size=1, hole=None, **properties):
    """An area of a map, from its bottom left corner in degrees."""
    def ring(x, y, size):
        return [[x, y], [x + size, y], [x + size, y + size], [x, y + size], [x, y]]

    rings = [ring(x, y, size)] + ([ring(*hole)] if hole else [])
    return {
        "type": "Feature",
        "properties": {"name": name, **properties},
        "geometry": {"type": "Polygon", "coordinates": rings},
    }


def area_map(*features):
    return {"type": "FeatureCollection", "features": list(features)}


TOTALS_MAP = area_map(square("Low", 0, 0), square("High", 0, 1), square("mid", 1, 0), square("Empty", 1, 1))


# Every plot method goes here: name -> call(viz, df, totals, **common options)
PLOTS = {
    "plot_landscape_map": lambda v, df, totals, **kw: v.plot_landscape_map(totals, TOTALS_MAP, "group", "value", **kw),
    "plot_region_map": lambda v, df, totals, **kw: v.plot_region_map(totals, TOTALS_MAP, "group", "value", **kw),
    "plot_bubble_map": lambda v, df, totals, **kw: v.plot_bubble_map(totals, "value", "later", "later", "group", **kw),
    "plot_word_cloud": lambda v, df, totals, **kw: v.plot_word_cloud(df, "text", **kw),
    "plot_embeddings": lambda v, df, totals, **kw: v.plot_embeddings(df, df[["a", "b", "small_int"]], "text", **kw),
    "plot_top_words": lambda v, df, totals, **kw: v.plot_top_words(df, "text", **kw),
    "plot_word_comparison": lambda v, df, totals, **kw: v.plot_word_comparison(df, "text", "half", **kw),
    "plot_word_pairs": lambda v, df, totals, **kw: v.plot_word_pairs(df, "text", **kw),
    "plot_word_spread": lambda v, df, totals, **kw: v.plot_word_spread(df, "text", **kw),
    "plot_missing_values": lambda v, df, totals, **kw: v.plot_missing_values(df, **kw),
    "plot_histograms": lambda v, df, totals, **kw: v.plot_histograms(df, **kw),
    "plot_correlation_map": lambda v, df, totals, **kw: v.plot_correlation_map(df, **kw),
    "plot_correlation_with_target": lambda v, df, totals, **kw: v.plot_correlation_with_target(df, "a", **kw),
    "plot_hbar": lambda v, df, totals, **kw: v.plot_hbar(totals, "group", "value", **kw),
    "plot_dot": lambda v, df, totals, **kw: v.plot_dot(totals, "group", "value", **kw),
    "plot_split_violin": lambda v, df, totals, **kw: v.plot_split_violin(df, "group", "a", "half", **kw),
    "plot_waffle": lambda v, df, totals, **kw: v.plot_waffle(totals, "group", "value", **kw),
    "plot_heatmap_with_totals": lambda v, df, totals, **kw: v.plot_heatmap_with_totals(df, "group", "half", **kw),
    "plot_stream": lambda v, df, totals, **kw: v.plot_stream(df, "date", "group", "small_int", **kw),
    "plot_treemap_bar": lambda v, df, totals, **kw: v.plot_treemap_bar(df, "half", "group", "date", "small_int", **kw),
    "plot_dumbbell": lambda v, df, totals, **kw: v.plot_dumbbell(totals, "group", "value", "later", **kw),
    "plot_tornado": lambda v, df, totals, **kw: v.plot_tornado(totals, "group", "value", "later", 2, **kw),
    "plot_sunburst": lambda v, df, totals, **kw: v.plot_sunburst(df, ["half", "group"], "small_int", **kw),
    "plot_raincloud": lambda v, df, totals, **kw: v.plot_raincloud(df, "group", "a", **kw),
    "plot_scatter_density": lambda v, df, totals, **kw: v.plot_scatter_density(df, "a", "b", **kw),
}


def test_every_plot_method_is_covered():
    assert set(PLOTS) == {n for n in vars(Visualizer) if n.startswith("plot_")}


@pytest.mark.parametrize("name", PLOTS)
def test_returns_titled_figure_without_changing_input(name, df, totals):
    before = df.copy(), totals.copy()
    fig = PLOTS[name](Visualizer(title_bold=True), df, totals, title="T", subtitle="S")
    assert isinstance(fig, go.Figure)
    assert len(fig.data) > 0
    assert fig.layout.title.text == "<b>T</b><br><sup>S</sup>"
    pd.testing.assert_frame_equal(df, before[0])
    pd.testing.assert_frame_equal(totals, before[1])


@pytest.mark.parametrize("name", PLOTS)
def test_footer_is_inside_the_figure(name, df, totals):
    fig = PLOTS[name](Visualizer(texts_font_style="Arial"), df, totals, footer="Source: X")
    footer = next(a for a in fig.layout.annotations if a.text == "Source: X")
    assert footer.font.family == "Arial"
    assert footer.y == 0
    assert -fig.layout.margin.b < footer.yshift < 0


def test_histograms_skip_non_numeric_columns(df):
    fig = Visualizer().plot_histograms(df, num_cols=2)
    assert [t.name for t in fig.data] == ["a", "b", "small_int"]


def test_histograms_specific_cols_accept_any_numeric_dtype(df):
    fig = Visualizer().plot_histograms(df, specific_cols=["a", "small_int"])
    assert [t.name for t in fig.data] == ["a", "small_int"]


def test_correlation_map_shows_lower_triangle():
    data = pd.DataFrame({"a": [1, 2, 3], "b": [2, 4, 6], "c": [3, 2, 1]})
    cells = Visualizer().plot_correlation_map(data, footer="2024")
    assert [list(row) for row in cells.data[0].text] == [["", "", ""], ["1.00", "", ""], ["-1.00", "-1.00", ""]]
    assert cells.layout.annotations[0].text == "2024"


def test_correlation_map_colors_are_centered_on_zero(df):
    heatmap = Visualizer().plot_correlation_map(df).data[0]
    assert (heatmap.zmin, heatmap.zmax) == (-1, 1)


def test_hbar_counts_categories(df):
    bar = Visualizer().plot_hbar(df, "group").data[0]
    assert dict(zip(bar.y, bar.x)) == {"w": 5, "x": 5, "y": 5, "z": 5}


def test_hbar_highlights_highest_and_lowest(totals):
    fig = Visualizer().plot_hbar(totals, "group", "value", highlight_top_n=(1, "green"), highlight_low_n=(1, "red"))
    colors = dict(zip(fig.data[0].y, fig.data[0].marker.color))
    assert colors["high"] == "green"
    assert colors["low"] == "red"


def test_dot_top_n_keeps_highest(totals):
    assert list(Visualizer().plot_dot(totals, "group", "value", top_n=2).data[0].x) == ["high", "mid"]


@pytest.mark.parametrize("count, cols, rows", [(4, 2, 2), (5, 2, 3), (1, 3, 1)])
def test_identify_num_rows(count, cols, rows):
    assert identify_num_rows(["c"] * count, cols) == rows


def test_highlight_more_bars_than_exist():
    assert highlight_bars_colors(None, (9, "red"), 3) == ["red"] * 3


def test_versions_match():
    declared = re.search(r'^version = "([^"]+)"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"), re.M)
    assert declared.group(1) == exploralytics.__version__


def test_every_chart_is_documented():
    charts = {name for name in dir(Visualizer) if name.startswith("plot_")}
    tour = (ROOT / "examples" / "tour.ipynb").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    pages = [path.read_text(encoding="utf-8") for path in (ROOT / "docs" / "source").rglob("*.rst")]
    assert charts == set(re.findall(r"fig = viz\.(plot_\w+)", tour))
    assert charts == {f"plot_{name}" for page in pages for name in re.findall(r"^\.\. chart:: (\w+)", page, re.M)}
    assert charts == {f"plot_{path.stem}" for path in (ROOT / "docs" / "images").glob("*.png")}
    assert charts <= set(re.findall(r"`(plot_\w+)`", readme))


def test_coding_agents_get_the_current_reference(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "docs"))
    skill = ROOT / "skills" / "exploralytics"
    reference = importlib.import_module("make_ai_files").make_reference()
    written = {path.name: path.read_text(encoding="utf-8") for path in (skill / "references").iterdir()}
    assert reference == written, "Run `python docs/make_ai_files.py`"
    charts = {name for name in dir(Visualizer) if name.startswith("plot_")}
    assert charts == {name for text in written.values() for name in re.findall(r"^## (plot_\w+)", text, re.M)}
    guide = (skill / "SKILL.md").read_text(encoding="utf-8")
    assert charts == set(re.findall(r"`(plot_\w+)`", guide))
    assert charts == set(re.findall(r"plot_\w+", exploralytics.__doc__))
    assert set(written) == set(re.findall(r"\(references/(\S+?)\)", guide))
    assert all(text.count("```") % 2 == 0 for text in written.values())


def test_examples_need_only_the_sample_data(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "docs"))
    monkeypatch.setattr(go.Figure, "show", lambda fig: None)
    tour = importlib.import_module("tour")
    sample = {}
    for cell in tour.read_sample_data():
        tour.run(cell, sample)
    for chart in tour.read_charts().values():
        tour.run(chart["code"], dict(sample))


def test_split_violin_puts_groups_on_opposite_sides(df):
    fig = Visualizer().plot_split_violin(df, "group", "a", "half")
    assert {(t.name, t.side) for t in fig.data} == {("first", "negative"), ("second", "positive")}
    assert [t.name for t in fig.data if t.showlegend] == ["first", "second"]
    assert sum(len(t.y) for t in fig.data) == len(df)
    assert "first: n=3 | second: n=2" in fig.layout.xaxis.ticktext[0]


def test_split_violin_needs_two_groups(df):
    with pytest.raises(ValueError, match="exactly 2"):
        Visualizer().plot_split_violin(df, "half", "a", "group")


def test_waffle_fills_one_square_per_percent(totals):
    fig = Visualizer().plot_waffle(totals, "group", "value")
    assert [t.name for t in fig.data] == ["high", "mid", "low"]
    assert [int(t.z.sum()) for t in fig.data] == [50, 33, 17]


def test_waffle_rejects_negative_totals():
    with pytest.raises(ValueError, match="Negative"):
        Visualizer().plot_waffle(pd.DataFrame({"g": ["a", "b"], "v": [3, -1]}), "g", "v")


def test_heatmap_totals_match_cells(df):
    heatmap, top, right = Visualizer().plot_heatmap_with_totals(
        df, "group", "half", "small_int", y_order=["second", "first"]
    ).data
    assert list(heatmap.y) == ["second", "first"]
    assert list(top.y) == list(heatmap.z.sum(axis=0))
    assert list(right.x) == list(heatmap.z.sum(axis=1)) == [145, 45]


def test_stream_layers_are_as_thick_as_their_values():
    data = pd.DataFrame({
        "date": ["2024-01-05", "2024-01-20", "2024-01-09", "2024-03-01"],  # No February
        "group": ["a", "a", "b", "b"],
        "value": [1, 2, 4, 6],
    })
    base, b, a = Visualizer().plot_stream(data, "date", "group", "value").data
    assert (b.name, a.name) == ("b", "a")
    assert list(np.subtract(b.y, base.y)) == [4, 0, 6]
    assert list(np.subtract(a.y, b.y)) == [3, 0, 0]
    assert list(np.add(a.y, base.y)) == [0, 0, 0]


def test_treemap_bar_tiles_fill_each_bar(df):
    fig = Visualizer().plot_treemap_bar(df, "half", "group", "date", "small_int")
    tiles = [(t.customdata[i][0], t.base[i], t.x[i], t.width[i], t.customdata[i][2])
             for t in fig.data[:-1] for i in range(len(t.x))]
    for bar, total in (("first", 45), ("second", 145)):
        own = [t for t in tiles if t[0] == bar]
        assert sum(t[4] for t in own) == total
        assert sum(t[2] * t[3] for t in own) == pytest.approx(total * 0.8)
        assert max(t[1] + t[2] for t in own) == pytest.approx(total)


def test_correlation_with_target_bar_colors():
    data = pd.DataFrame({
        "target": [-1, 0, 1],
        "positive": [-1, 0, 1],
        "negative": [1, 0, -1],
        "zero": [1, 0, 1],
    })
    viz = Visualizer()
    bars = viz.plot_correlation_with_target(data, "target").data[0]
    assert list(bars.y) == ["negative", "zero", "positive"]
    assert list(bars.marker.color) == ["#FF9999", "#2E75B6", "#2E75B6"]

    custom = viz.plot_correlation_with_target(
        data, "target", positive_color="teal", negative_color="orange"
    )
    assert list(custom.data[0].marker.color) == ["orange", "teal", "teal"]


def test_dumbbell_sorts_by_change_and_colors_direction(totals):
    fig = Visualizer().plot_dumbbell(totals, "group", "value", "later")
    up, down, start, _, labels = fig.data
    assert list(start.y) == ["low", "mid", "high"]
    assert list(down.y) == ["high", "high", None]
    assert up.line.color != down.line.color
    assert [t.strip() for t in labels.text] == ["+1.00", "+0.50", "-3.00"]


def test_dumbbell_top_n_keeps_the_biggest_moves():
    moves = pd.DataFrame({
        "group": ["a", "b", "c", "d", "e"],
        "start": [10, 10, 10, 10, 10],
        "end": [11, 16, 12, 4, 10.5],
    })
    every = Visualizer().plot_dumbbell(moves, "group", "start", "end")
    kept = Visualizer().plot_dumbbell(moves, "group", "start", "end", top_n=2)
    assert list(every.data[2].y) == ["b", "c", "a", "e", "d"]
    # +6 and -6 moved most, still drawn by change
    assert list(kept.data[2].y) == ["b", "d"]


def test_dumbbell_top_n_takes_each_row_once_when_the_index_repeats():
    moves = pd.DataFrame({
        "group": ["a", "b", "c", "d", "e"],
        "start": [10, 10, 10, 10, 10],
        "end": [11, 16, 12, 4, 10.5],
    }).set_index(pd.Index([0, 0, 1, 1, 2]))
    every = Visualizer().plot_dumbbell(moves, "group", "start", "end")
    kept = Visualizer().plot_dumbbell(moves, "group", "start", "end", top_n=2)
    assert list(every.data[2].y) == ["b", "c", "a", "e", "d"]
    assert list(kept.data[2].y) == ["b", "d"]


def test_dumbbell_top_n_above_the_number_of_rows_keeps_them_all():
    moves = pd.DataFrame({"group": list("abc"), "start": [1, 2, 3], "end": [2, 4, 1]})
    assert list(Visualizer().plot_dumbbell(moves, "group", "start", "end", top_n=10).data[2].y) == ["b", "a", "c"]


def test_dumbbell_rejects_repeated_categories(totals):
    with pytest.raises(ValueError, match="one row per category"):
        Visualizer().plot_dumbbell(pd.concat([totals, totals]), "group", "value", "later")


def test_tornado_sorts_by_swing_around_baseline(totals):
    fig = Visualizer().plot_tornado(totals, "group", "value", "later", baseline=2)
    bars = fig.data[:2]
    assert list(bars[0].y) == ["high", "low", "mid"]
    ends = [{bar.customdata[i][0]: bar.base + bar.x[i] for bar in bars} for i in range(3)]
    assert ends == [{"value": 3, "later": 0}, {"value": 1, "later": 2}, {"value": 2, "later": 2.5}]


def test_tornado_draws_each_driver_once_when_index_repeats(totals):
    fig = Visualizer().plot_tornado(totals.set_index(pd.Index([0, 0, 1])), "group", "value", "later", baseline=2)
    assert list(fig.data[0].y) == ["high", "low", "mid"]


def test_tornado_top_n_keeps_the_biggest_swings():
    drivers = pd.DataFrame({"driver": list("abcd"), "low": [100] * 4, "high": [105, 120, 108, 60]})
    every = Visualizer().plot_tornado(drivers, "driver", "low", "high", 100)
    kept = Visualizer().plot_tornado(drivers, "driver", "low", "high", 100, top_n=2)
    assert list(every.data[0].y) == ["d", "b", "c", "a"]
    assert list(kept.data[0].y) == ["d", "b"]


def test_tornado_draws_shorter_bar_in_front():
    data = pd.DataFrame({"driver": ["x", "y"], "low": [110, 140], "high": [130, 115]})
    back, front = Visualizer(color="green").plot_tornado(data, "driver", "low", "high", 100).data[:2]
    assert dict(zip(back.y, back.x)) == {"x": 30, "y": 40}
    assert dict(zip(front.y, front.x)) == {"x": 10, "y": 15}
    assert dict(zip(back.y, back.marker.color))["x"] == "green" == dict(zip(front.y, front.marker.color))["y"]


def test_sunburst_children_inherit_color_and_sum_to_parent(df):
    wedges = Visualizer().plot_sunburst(df, ["half", "group"], "small_int").data[0]
    color = dict(zip(wedges.ids, wedges.marker.colors))
    value = dict(zip(wedges.ids, wedges["values"]))
    children = [i for i in wedges.ids if i.startswith("first/")]
    assert {color[i] for i in children} == {color["first"]} != {color["second"]}
    assert sum(value[i] for i in children) == value["first"] == 45


def test_raincloud_shows_every_point_in_order(df):
    fig = Visualizer().plot_raincloud(df, "group", "a", order=["z", "w"])
    assert [(t.name, len(t.x), t.points) for t in fig.data] == [("z", 5, "all"), ("w", 5, "all")]
    assert list(fig.layout.yaxis.categoryarray) == ["w", "z"]


def test_scatter_density_counts_every_point(df):
    *_, hexes, points = Visualizer().plot_scatter_density(df, "a", "b").data
    assert hexes.customdata.sum() == len(points.x) == 20


def test_hexbin_assigns_points_to_nearest_center():
    x, y = np.random.default_rng(1).uniform(0, 10, (2, 500))
    cx, cy, counts = hexbin(x, y, 1, np.sqrt(3))
    distance = np.hypot(x[:, None] - cx, y[:, None] - cy)
    assert distance.min(axis=1).max() <= 1 / np.sqrt(3)
    assert list(np.bincount(distance.argmin(axis=1), minlength=len(cx))) == list(counts)


def test_squarify_areas_match_values():
    tiles = squarify([6, 3, 2, 1], 0, 0, 4, 3)
    assert [w * h for _, _, w, h in tiles] == pytest.approx([6, 3, 2, 1])


@pytest.mark.parametrize("values, expected", [([1, 1, 1], [34, 33, 33]), ([5], [100]), ([999, 1], [100, 0])])
def test_whole_percentages_sum_to_100(values, expected):
    assert whole_percentages(values) == expected


def test_split_violin_lists_both_groups_when_first_category_lacks_one(df):
    data = df[~((df["group"] == "w") & (df["half"] == "first"))]
    fig = Visualizer().plot_split_violin(data, "group", "a", "half")
    assert [t.name for t in fig.data if t.showlegend] == ["first", "second"]


def test_sunburst_numeric_level_keeps_category_colors():
    data = pd.DataFrame({"Count": [2023, 2024, 2024], "sub": ["a", "a", "b"]})
    wedges = Visualizer(color="#123456").plot_sunburst(data, ["Count", "sub"]).data[0]
    assert dict(zip(wedges.ids, wedges.marker.colors))["2024"] == "#123456"


@pytest.mark.parametrize("call, message", [
    (lambda v, df: v.plot_stream(df, "date", "group", "small_int", freq="YS"), "at least 2 periods"),
    (lambda v, df: v.plot_scatter_density(df, "a", "a"), "different columns"),
    (lambda v, df: v.plot_scatter_density(df, "date", "a"), "must be numerical"),
    (lambda v, df: v.plot_scatter_density(df.head(0), "a", "b"), "nothing to show"),
])
def test_unusable_input_raises_clear_error(call, message, df):
    with pytest.raises(ValueError, match=message):
        call(Visualizer(), df)


def test_legend_gets_more_room_when_it_wraps(totals):
    names = {"value": "A long name for the first value", "later": "A long name for the second value"}
    short = Visualizer(width=500).plot_dumbbell(totals, "group", "value", "later")
    long = Visualizer(width=500).plot_dumbbell(totals.rename(columns=names), "group", *names.values())
    assert long.layout.margin.t > short.layout.margin.t


def test_footer_clears_long_labels(totals):
    long = totals.assign(group=[f"{name} {'x' * 40}" for name in totals["group"]])
    viz = Visualizer(width=700)
    margins = [viz.plot_dot(d, "group", "value", footer="F").layout.margin.b for d in (totals, long)]
    # Labels tilted by 30 degrees reach down half their length
    assert margins[0] < 42 * 7 / 2 < margins[1]


@pytest.mark.parametrize("values, expected", [
    ([1234.5, 2], ["1,234", "2"]),
    ([1.5, -2], ["1.50", "-2.00"]),
    ([0.0031, 0.0012], ["0.00310", "0.00120"]),
    ([5, -0.001], ["5.00", "0.00"]),
    ([], []),
])
def test_format_values(values, expected):
    assert format_values(values) == expected


def test_category_labels_and_order():
    labels = [category_label(c) for c in (pd.Timestamp("2024-01-02"), 2020.0, 0.5, "x")]
    assert labels == ["2024-01-02", "2020", "0.5", "x"]
    assert ordered_categories(pd.Series(["b", 1, "a", None], dtype=object)) == [1, "a", "b"]


@pytest.mark.parametrize("low, expected", [(0, ["#E5E4E2"] * 3), (1, ["#E5E4E2"] * 2 + ["red"])])
def test_highlight_lowest_bars(low, expected):
    assert highlight_bars_colors(None, (low, "red"), 3) == expected


@pytest.mark.parametrize("name", PLOTS)
def test_font_applies_to_all_text(name, df, totals):
    assert PLOTS[name](Visualizer(texts_font_style="Arial"), df, totals).layout.font.family == "Arial"


def test_demo_runs(monkeypatch):
    shown = []
    monkeypatch.setattr(go.Figure, "show", lambda fig: shown.append(fig))
    runpy.run_path(str(ROOT / "main.py"), run_name="__main__")
    assert len(shown) == 3


@pytest.fixture
def many():
    return pd.DataFrame([
        {"date": date, "year": "2024", "category": f"c{i}", "tile": "t", "value": 20 - i}
        for date in pd.date_range("2024-01-01", periods=3, freq="MS") for i in range(10)
    ])


def test_extra_categories_are_folded_into_other(many):
    stream = Visualizer().plot_stream(many, "date", "category", "value")
    assert [t.name for t in stream.data[1:]] == [f"c{i}" for i in range(7)] + ["Other (3 categories)"]
    assert list(stream.data[-1].customdata) == [13 + 12 + 11] * 3
    bars = Visualizer().plot_treemap_bar(many, "year", "category", "tile", "value")
    assert bars.data[-2].name == "Other (3 categories)"
    assert [row[4] for row in bars.data[-2].customdata] == ["c7", "c8", "c9"]


def test_single_extra_category_keeps_its_name(many):
    data = many[many["category"] < "c8"]
    assert Visualizer().plot_stream(data, "date", "category", "value").data[-1].name == "c7"


def test_palette_skips_color_close_to_instance_color():
    assert "#F47230" not in Visualizer(color="#E4572E")._palette()
    assert len(Visualizer(color="green")._palette()) == 7


def test_stream_keeps_thin_layers_visible(many):
    data = many[many["category"] < "c2"].astype({"value": float})
    data.loc[data["category"] == "c1", "value"] = 0.01
    *_, thick, thin = Visualizer().plot_stream(data, "date", "category", "value").data
    assert thick.line.color == "white"
    assert thin.line.color == thin.fillcolor


def test_long_footer_wraps_earlier_next_to_long_labels(totals):
    long = totals.assign(group=[f"{name} {'x' * 40}" for name in totals["group"]])
    lines = []
    for data in (totals, long):
        fig = Visualizer(width=700, height=450).plot_hbar(data, "group", "value", footer="word " * 60)
        lines.append(fig.layout.annotations[0].text.split("<br>"))
        assert " ".join(lines[-1]).split() == ["word"] * 60
    assert len(lines[1]) > len(lines[0]) > 1


@pytest.mark.parametrize("text, expected", [
    ("one two three", "one two<br>three"),
    ('<a href="https://example.com/a b">one</a> two three', '<a href="https://example.com/a b">one</a> two<br>three'),
    ("one<br>two three", "one<br>two three"),
    ("a < b", "a < b"),
])
def test_wrap_html_counts_visible_text(text, expected):
    assert _wrap_html(text, 9) == expected


def test_footer_leaves_room_for_the_plot(totals):
    long = totals.assign(group=[f"{name} {'x' * 90}" for name in totals["group"]])
    fig = Visualizer(width=700, height=450).plot_dot(long, "group", "value", footer="F")
    assert fig.layout.margin.b == 225


def test_waffle_figure_grows_with_its_rows():
    data = pd.DataFrame({"g": [f"c{i}" for i in range(30)]})
    assert Visualizer(width=700, height=450).plot_waffle(data, "g").layout.height > 700


def test_wrap_html_splits_a_word_longer_than_the_line():
    word = "https://example.com/" + "a" * 40
    wrapped = _wrap_html(f"See {word} there", 20)
    lines = wrapped.split("<br>")
    assert len(lines) > 1
    assert max(len(re.sub(r"<[^>]*>", "", line)) for line in lines) <= 20
    assert wrapped.replace("<br>", "").replace(" ", "") == f"See{word}there"


def test_wrap_html_does_not_cut_an_entity():
    assert _wrap_html("x" * 9 + "&amp;" + "y" * 5, 10) == "x" * 9 + "&amp;<br>yyyyy"
    assert _wrap_html("R&amp;D team", 8) == "R&amp;D team"


def test_wrap_html_keeps_the_tags_of_a_split_word():
    url = "https://example.com/" + "b" * 30
    link = f'<a href="{url}">{url}</a>'
    wrapped = _wrap_html(link, 20)
    lines = wrapped.split("<br>")
    assert len(lines) > 1
    assert all(line.startswith(f'<a href="{url}">') and line.endswith("</a>") for line in lines)
    assert max(len(re.sub(r"<[^>]*>", "", line)) for line in lines) <= 20
    assert "".join(re.sub(r"<[^>]*>", "", line) for line in lines) == url


def test_missing_values_shows_incomplete_columns_first():
    data = pd.DataFrame({"some": [1, None, 3, 4], "none": [1, 2, 3, 4], "most": [None, None, None, "x"]})
    fig = Visualizer().plot_missing_values(data)
    assert list(fig.layout.yaxis.ticktext) == ["most", "some"]
    assert list(fig.data[0].x) == [0.75, 0.25]
    assert list(fig.data[0].text) == ["75.0% (3)", "25.0% (1)"]
    assert "2 of 3 columns" in fig.layout.title.text
    assert list(Visualizer().plot_missing_values(data, top_n=1).data[0].x) == [0.75]


def test_missing_values_does_not_round_away_the_exceptions():
    data = pd.DataFrame({"one": [None] + [1] * 4999, "all_but_one": [1] + [None] * 4999})
    assert list(Visualizer().plot_missing_values(data).data[0].text) == [">99.9% (4,999)", "<0.1% (1)"]


def test_missing_values_says_when_there_are_none(totals):
    fig = Visualizer().plot_missing_values(totals)
    assert "No missing values" in [a.text for a in fig.layout.annotations]


@pytest.mark.parametrize("call", [
    lambda v, df: v.plot_histograms(df, specific_cols=["grop"]),
    lambda v, df: v.plot_correlation_with_target(df, "grop"),
    lambda v, df: v.plot_hbar(df, "grop"),
    lambda v, df: v.plot_dot(df, "grop", "a"),
    lambda v, df: v.plot_split_violin(df, "grop", "a", "half"),
    lambda v, df: v.plot_waffle(df, "grop"),
    lambda v, df: v.plot_heatmap_with_totals(df, "grop", "half"),
    lambda v, df: v.plot_stream(df, "date", "grop", "a"),
    lambda v, df: v.plot_treemap_bar(df, "half", "grop", "date", "a"),
    lambda v, df: v.plot_dumbbell(df, "grop", "a", "b"),
    lambda v, df: v.plot_tornado(df, "grop", "a", "b", 0),
    lambda v, df: v.plot_sunburst(df, ["half", "grop"]),
    lambda v, df: v.plot_raincloud(df, "grop", "a"),
    lambda v, df: v.plot_scatter_density(df, "grop", "a"),
    lambda v, df: v.plot_top_words(df, "grop"),
    lambda v, df: v.plot_word_comparison(df, "text", "grop"),
    lambda v, df: v.plot_word_pairs(df, "grop"),
    lambda v, df: v.plot_word_spread(df, "grop"),
    lambda v, df: v.plot_word_cloud(df, "grop"),
    lambda v, df: v.plot_embeddings(df, df[["a", "b"]], color_col="grop"),
    lambda v, df: v.plot_landscape_map(df, TOTALS_MAP, "grop", "a"),
    lambda v, df: v.plot_region_map(df, TOTALS_MAP, "grop", "a"),
    lambda v, df: v.plot_bubble_map(df, "a", "b", text_col="grop"),
])
def test_misspelled_column_is_named_with_a_suggestion(call, df):
    with pytest.raises(KeyError, match="no column 'grop'. Did you mean 'group'.*Columns: a, b"):
        call(Visualizer(), df)


@pytest.mark.parametrize("name", PLOTS)
def test_data_without_rows_is_rejected(name, df, totals):
    with pytest.raises(ValueError, match="nothing to show"):
        PLOTS[name](Visualizer(), df.head(0), totals.head(0))


@pytest.mark.parametrize("call, message", [
    (lambda v, df: v.plot_histograms(df[["group"]]), "no numerical columns"),
    (lambda v, df: v.plot_correlation_map(df[["a", "group"]]), "at least 2 numerical columns, found 1"),
    (lambda v, df: v.plot_correlation_with_target(df, "group"), "'group' must be numerical"),
    (lambda v, df: v.plot_correlation_with_target(df[["a", "group"]], "a"), "compare with 'a'"),
    (lambda v, df: v.plot_hbar(df.assign(a=np.nan), "group", "a"), "no row has a value in: group, a"),
    (lambda v, df: v.explore(df[["date"]]), "'date' holds dates"),
    (lambda v, df: v.explore(pd.concat([df, df], axis=1)), "must be unique"),
])
def test_unsuitable_columns_raise_clear_error(call, message, df):
    with pytest.raises(ValueError, match=message):
        call(Visualizer(), df)


def test_data_must_be_a_dataframe():
    with pytest.raises(TypeError, match="pandas DataFrame, not list"):
        Visualizer().plot_hbar([1, 2], "a")


@pytest.fixture
def messy():
    rng = np.random.default_rng(0)
    n = 200
    plan = rng.choice(["basic", "plus", "pro"], n)
    price = pd.Series(plan).map({"basic": 10, "plus": 20, "pro": 40}) + rng.normal(size=n)
    return pd.DataFrame({
        "customer_id": rng.integers(0, 50, n),
        "row": np.arange(n),
        "plan": plan,
        "price": price,
        "tax": price * 0.12 + rng.normal(scale=0.1, size=n),
        "visits": pd.array(rng.integers(0, 9, n), dtype="Int64"),
        "ratio": np.where(np.arange(n) == 3, np.inf, rng.normal(size=n)),
        "active": rng.random(n) > 0.5,
        "churned": rng.integers(0, 2, n),
        "email": [f"{i}@example.com" for i in range(n)],
        "country": "PH",
        "joined": pd.date_range("2024-01-01", periods=n),
        "tags": [["a"]] * n,
        "notes": [None] * n,
    }).set_index(rng.permutation(n))


def test_explore_picks_charts_and_explains_skipped_columns(messy):
    before = messy.copy(deep=True)
    charts = Visualizer().explore(messy, footer="Source: X")
    assert list(charts) == [
        "missing_values", "histograms", "hbar_plan", "hbar_active", "hbar_churned",
        "correlation_map", "scatter_density", "raincloud",
    ]
    assert all("Source: X" in [a.text for a in fig.layout.annotations] for fig in charts.values())
    assert [t.name for t in charts["histograms"].data] == ["price", "tax", "visits", "ratio"]
    assert "price and tax" in charts["scatter_density"].layout.title.text
    assert "by plan" in charts["raincloud"].layout.title.text
    assert set(charts.skipped) == {"customer_id", "row", "email", "country", "joined", "tags", "notes"}
    pd.testing.assert_frame_equal(messy, before)


def test_explore_finds_no_relationships_in_noise():
    rng = np.random.default_rng(1)
    data = pd.DataFrame({"x": rng.normal(size=300), "y": rng.normal(size=300), "g": rng.choice(list("abc"), 300)})
    assert list(Visualizer().explore(data)) == ["histograms", "hbar_g", "correlation_map"]


def test_explore_lists_what_does_not_fit():
    rng = np.random.default_rng(1)
    data = pd.DataFrame({f"n{i}": rng.normal(size=30) for i in range(10)})
    data = data.assign(g1=list("abc") * 10, g2=list("de") * 15)
    charts = Visualizer().explore(data, max_bar_charts=1)
    assert len(charts["histograms"].data) == 9
    assert len(charts["histograms_2"].data) == 1
    assert "hbar_g1" in charts and "max_bar_charts" in charts.skipped["g2"]


def test_exploration_saves_one_page(messy, tmp_path):
    charts = Visualizer().explore(messy.rename(columns={"email": "<b>email"}))
    charts.write_html(tmp_path / "report.html", title="A & B", include_plotlyjs="cdn")
    page = (tmp_path / "report.html").read_text(encoding="utf-8")
    assert page.count("Plotly.newPlot(") == len(charts)
    assert page.count("cdn.plot.ly") == 1
    assert "A &amp; B" in page and "&lt;b&gt;email" in page


def test_exploration_shows_every_chart(messy, monkeypatch):
    shown = []
    monkeypatch.setattr(go.Figure, "show", lambda fig, **kw: shown.append(fig))
    charts = Visualizer().explore(messy)
    assert not shown
    charts._ipython_display_()
    assert len(shown) == len(charts)


def words_of(*texts, **options):
    return dict(WordCounts(pd.Series(texts, name="t"), **options).in_rows())


@pytest.mark.parametrize("text, expected", [
    ("Peace and security. Now!", [["peace", "and", "security"], ["now"]]),
    ("Mag-order na, araw-araw", [["mag-order", "na"], ["araw-araw"]]),
    ("It’s the store's <br />caf\u00e9 &amp; bar", [["it", "the", "store"], ["caf\u00e9", "bar"]]),
    ("see https://x.com/a me@x.com @user #sale", [["see"], ["sale"]]),
])
def test_split_phrases(text, expected):
    assert [part for part in split_phrases(text) if part] == expected


def test_common_english_and_filipino_words_are_left_out():
    assert words_of("Ang ganda ng product, and it is so sulit po! 2 days lang") == {
        "ganda": 1, "product": 1, "sulit": 1, "days": 1
    }


def test_filipino_linkers_and_chat_spellings_are_left_out():
    assert words_of("Pwede bang palitan? Parang sira akong nabili, sakin lng nmn") == {
        "palitan": 1, "sira": 1, "nabili": 1
    }


def test_phrases_are_adjacent_in_the_text():
    assert words_of("peace and security", ngram=2) == {}
    assert words_of("peace and security", ngram=3) == {"peace and security": 1}
    assert words_of("late. Delivery was fast", ngram=2) == {}


def test_negations_only_start_phrases():
    assert words_of("hindi masarap") == {"masarap": 1}
    assert words_of("hindi masarap, it is not", ngram=2) == {"hindi masarap": 1}


def test_extra_stopwords_apply_to_words_and_phrases():
    assert words_of("Good food", stopwords=["GOOD"]) == {"food": 1}
    assert words_of("good food, fast service", ngram=2, stopwords="good food") == {"fast service": 1}


def test_stopword_lists_are_clean():
    for words in (ENGLISH, FILIPINO, NEGATIONS):
        assert all(word == word.lower().strip() for word in words)
    assert not NEGATIONS & (ENGLISH | FILIPINO)
    # These can be the point of a text, see the rules in _stopwords.py
    assert not {"gusto", "kulang", "mahusay", "marami", "sana", "bago", "man", "kita", "una",
                "iba", "pro"} & (ENGLISH | FILIPINO)


def test_top_words_counts_rows_not_uses():
    data = pd.DataFrame({"t": ["scam scam scam", "scam", "good", "good", "good food", None, "!!"]})
    fig = Visualizer().plot_top_words(data, "t")
    assert list(fig.layout.yaxis.ticktext) == ["good", "scam"]
    assert list(fig.data[0].x) == [3 / 5, 2 / 5]
    assert fig.data[0].customdata[1][1] == "In 2 of 5 rows<br>Used 4 times"


@pytest.fixture
def opinions():
    return pd.DataFrame({
        "t": ["fast delivery"] * 30 + ["late delivery"] * 30 + ["fast"] * 3 + ["refund"] * 30,
        "g": ["happy"] * 30 + ["sad"] * 33 + ["other"] * 30,
    }).set_index(pd.Index([0] * 93))


def test_word_comparison_puts_each_word_on_its_side(opinions):
    fig = Visualizer().plot_word_comparison(opinions, "t", "g", groups=("sad", "happy"))
    left, right = fig.data
    assert (left.name, right.name) == ("More in sad", "More in happy")
    assert [row[0] for row in left.customdata] == ["late"]
    assert [row[0] for row in right.customdata] == ["fast"]
    assert left.x[0] == pytest.approx(-30 / 33)
    assert right.x[0] == pytest.approx(1 - 3 / 33)
    assert list(fig.layout.yaxis.ticktext) == ["late", "fast"]


def test_word_comparison_ignores_chance(opinions):
    data = opinions.assign(g=["a", "b", "a"] * 31)
    fig = Visualizer().plot_word_comparison(data, "t", "g")
    assert "No clear differences" in [a.text for a in fig.layout.annotations]


@pytest.mark.parametrize("groups, message", [
    (None, "Choose two groups of 'g'"),
    (("sad", "sad"), "Choose two groups"),
    (("sad", "angry"), "no group 'angry'. Groups: happy, other, sad"),
])
def test_word_comparison_needs_two_known_groups(groups, message, opinions):
    with pytest.raises(ValueError, match=message):
        Visualizer().plot_word_comparison(opinions, "t", "g", groups=groups)


def test_word_pairs_show_share_of_rows_with_both():
    data = pd.DataFrame({"t": ["ink paper", "ink paper", "paper", "chair desk", "desk chair"]})
    cells = Visualizer().plot_word_pairs(data, "t").data[0]
    share = {(a, b): cells.z[i][j] for i, a in enumerate(cells.y) for j, b in enumerate(cells.x)}
    assert share["ink", "paper"] == share["paper", "ink"] == pytest.approx(2 / 3)
    assert share["chair", "desk"] == 1
    assert share["ink", "desk"] == 0
    assert np.isnan(share["ink", "ink"])
    assert {frozenset(cells.x[:2]), frozenset(cells.x[2:])} == {frozenset(["ink", "paper"]), frozenset(["chair", "desk"])}


def test_group_related_keeps_every_item():
    similarity = np.array([[1, 0, .9, 0], [0, 1, 0, .8], [.9, 0, 1, .1], [0, .8, .1, 1]])
    assert group_related(similarity) in ([0, 2, 3, 1], [1, 3, 2, 0])


def test_word_spread_finds_words_repeated_in_few_rows():
    data = pd.DataFrame({"t": ["alpha beta gamma delta"] * 40 + ["scam " * 40]})
    _, spread, repeated = Visualizer().plot_word_spread(data, "t").data
    assert [row[0] for row in spread.customdata] == ["alpha", "beta", "delta", "gamma"]
    assert [row[0] for row in repeated.customdata] == ["scam"]
    assert (repeated.x[0], repeated.y[0]) == (40, 1)


def test_expected_rows_never_exceed_rows_or_uses():
    words = WordCounts(pd.Series(["a few words here", "one", "two words"]))
    expected = words.expected_rows([1, 10, 1000])
    assert (expected <= [1, 3, 3]).all()
    assert expected[-1] == pytest.approx(3)


def test_labels_do_not_overlap():
    assert place_labels([0, 5, 200], [0, 0, 0], ["word", "near", "far"]) == ["top center", None, "top center"]


@pytest.mark.parametrize("call, message", [
    (lambda v, d: v.plot_top_words(d, "t", ngram=0), "ngram must be"),
    (lambda v, d: v.plot_top_words(d, "t"), "no word in 't' is used in more than one row"),
    (lambda v, d: v.plot_word_spread(d, "t", ngram=2), "no phrase is used 5 times"),
    (lambda v, d: v.plot_word_pairs(d.assign(t="ulam"), "t"), "at least 2 words"),
    (lambda v, d: v.plot_top_words(d.assign(t="?!"), "t"), "'t' has no words"),
])
def test_text_without_enough_words_raises_clear_error(call, message):
    with pytest.raises(ValueError, match=message):
        call(Visualizer(), pd.DataFrame({"t": ["kape", "tsaa"]}))


def test_explore_shows_words_of_text_columns():
    data = pd.DataFrame({
        "review": [f"Order {i} came with a broken box again" for i in range(40)],
        "name": [f"Juan {i}" for i in range(40)],
        "essay": [" ".join(f"word{i}x{j}" for j in range(20)) for i in range(40)],
    })
    charts = Visualizer().explore(data)
    assert list(charts) == ["top_words_review"]
    assert "review" in charts["top_words_review"].layout.title.text
    assert set(charts.skipped) == {"name", "essay"}


def test_labels_stay_inside_and_off_other_points():
    assert place_labels([5, 200, 395], [0, 0, 0], ["left edge", "middle", "right edge"], width=400) == [None, "top center", None]
    assert place_labels([100, 100], [0, 12], ["word", "near"], avoid_points=True) == [None, "top center"]
    sides = ("middle right", "middle left")
    assert place_labels([5, 395], [0, 0], ["left edge", "right edge"], width=400, positions=sides) == list(sides)


def test_find_themes_stops_at_the_threshold():
    similarity = np.array([[1, .9, 0, 0], [.9, 1, 0, .1], [0, 0, 1, .2], [0, .1, .2, 1]])
    assert sorted(map(sorted, find_themes(similarity, 0.5))) == [[0, 1], [2], [3]]
    assert sorted(map(sorted, find_themes(similarity, 0.15))) == [[0, 1], [2, 3]]


def test_islands_keep_words_apart():
    groups, labels = [[0, 1, 2], [3, 4], [5]], ["delivery", "fast", "box", "paper", "ink", "seller"]
    _, boxes = layout_islands(groups, labels, [60, 30, 20, 50, 20, 40], aspect=1.6, gap=30)
    island = {word: i for i, group in enumerate(groups) for word in group}
    for a in range(6):
        for b in range(a):
            gap = 0 if island[a] == island[b] else 30
            apart_x = max(boxes[a][0] - boxes[b][1], boxes[b][0] - boxes[a][1])
            apart_y = max(boxes[a][2] - boxes[b][3], boxes[b][2] - boxes[a][3])
            assert max(apart_x, apart_y) >= gap - 1e-6


def test_word_cloud_puts_related_words_on_one_island():
    data = pd.DataFrame({"t": ["ink paper"] * 20 + ["chair desk"] * 15 + ["refund"] * 10})
    viz = Visualizer(width=900, height=500)
    fig = viz.plot_word_cloud(data, "t")
    assert [list(trace.text) for trace in fig.data] == [["ink", "paper"], ["chair", "desk"], ["refund"]]
    assert fig.data[2].name == "Other words"
    assert fig.data[0].textfont.size[0] > fig.data[1].textfont.size[0] > fig.data[2].textfont.size[0]
    for trace in fig.data:
        assert all(0 < x < fig.layout.xaxis.range[1] for x in trace.x)
        assert all(0 < y < fig.layout.yaxis.range[1] for y in trace.y)
    assert fig.to_json() == viz.plot_word_cloud(data, "t").to_json()


def test_word_cloud_makes_room_for_a_long_footer():
    data = pd.DataFrame({"t": ["ink paper", "ink paper"]})
    fig = Visualizer(width=500, height=400).plot_word_cloud(data, "t", footer="Source " * 80)
    assert fig.layout.margin.b > 110
    assert fig.layout.yaxis.range[1] == 400 - fig.layout.margin.t - fig.layout.margin.b


def test_word_cloud_accepts_named_colors_and_words_in_every_row():
    fig = Visualizer(color="teal").plot_word_cloud(pd.DataFrame({"t": ["ulam", "ulam"]}), "t", footer="F")
    assert list(fig.data[0].text) == ["ulam"]


@pytest.mark.parametrize("shape", [(50, 4), (6, 40)])
def test_reduce_to_plane_matches_svd(shape):
    vectors = np.random.default_rng(0).normal(size=shape)
    points, kept = reduce_to_plane(vectors)
    centered = vectors - vectors.mean(axis=0)
    u, s, _ = np.linalg.svd(centered, full_matrices=False)
    np.testing.assert_allclose(np.abs(points), np.abs(u[:, :2] * s[:2]), atol=1e-8)
    assert kept == pytest.approx((s[:2] ** 2).sum() / (s ** 2).sum())


def test_embeddings_keep_rows_with_their_group_and_scale():
    data = pd.DataFrame({"t": ["<b>one", "two", "three", None], "g": ["x", "x", "y", None], "v": [[0, 0], [1, 0], [0, 2], [3, 3]]})
    fig = Visualizer().plot_embeddings(data, "v", "t", "g")
    assert {t.name: list(zip(t.x, t.y)) for t in fig.data} == {"x": [(0, 0), (1, 0)], "y": [(0, 2)], "No value": [(3, 3)]}
    assert "&lt;b&gt;one" in fig.data[0].customdata[0][0]
    assert fig.layout.yaxis.scaleanchor == "x"  # Distances are the same in both directions


def test_embeddings_color_by_number(df):
    fig = Visualizer().plot_embeddings(df, df[["a", "b"]], color_col="small_int")
    assert list(fig.data[0].marker.color) == list(range(20))


def test_embeddings_tsne_separates_groups():
    pytest.importorskip("sklearn")
    vectors = np.random.default_rng(0).normal(size=(40, 8)) + np.repeat([[0], [20]], 20, axis=0)
    x, y = (np.array(Visualizer().plot_embeddings(pd.DataFrame({"i": range(40)}), vectors, method="tsne").data[0][k]) for k in "xy")
    points = np.column_stack([x, y])
    distance = np.linalg.norm(points[:, None] - points, axis=2)
    assert distance[:20, :20].max() < distance[:20, 20:].min()


def test_embeddings_tsne_says_what_to_install(df, monkeypatch):
    monkeypatch.setitem(__import__("sys").modules, "sklearn.manifold", None)
    with pytest.raises(ImportError, match="pip install scikit-learn"):
        Visualizer().plot_embeddings(df, df[["a", "b", "small_int"]], method="tsne")


@pytest.mark.parametrize("vectors, options, message", [
    (np.ones((3, 4)), {}, "one vector per row, found 3 for 20"),
    (np.ones((20, 1)), {}, "at least 2 numbers"),
    (np.full((20, 3), np.nan), {}, "missing or infinite"),
    ([[1, 2]] * 19 + [[1]], {}, "same length"),
    (np.ones((20, 3)), {"method": "umap"}, "must be 'pca' or 'tsne'"),
])
def test_unusable_vectors_raise_clear_error(vectors, options, message, df):
    with pytest.raises(ValueError, match=message):
        Visualizer().plot_embeddings(df, vectors, **options)


def test_identical_vectors_still_make_a_map(df):
    assert len(Visualizer().plot_embeddings(df, np.ones((20, 5))).data[0].x) == 20


def tops(fig):
    """The name and highest y of each place, in drawing order. The top of a place is drawn after its walls."""
    return {t.text.split("</b>")[0][3:]: max(y for y in t.y if y is not None) for t in fig.data if t.text}


def test_landscape_heights_follow_the_values(totals):
    fig = Visualizer().plot_landscape_map(totals, TOTALS_MAP, "group", "value")
    lowest = {}
    for trace in fig.data[:-1]:
        name = trace.text.split("</b>")[0][3:]
        lowest[name] = min(lowest.get(name, np.inf), min(y for y in trace.y if y is not None))
    size = {name: top - lowest[name] for name, top in tops(fig).items()}
    ground = size["Empty"]
    assert [round((size[name] - ground) / (size["low"] - ground), 2) for name in ("low", "mid", "high")] == [1, 2, 3]
    assert "Empty</b><br>value: No data" in fig.data[-2].text + "".join(t.text for t in fig.data[:-2])
    assert "Grey areas have no data" in fig.layout.title.text


def test_landscape_draws_places_in_the_south_last(totals):
    order = list(tops(Visualizer().plot_landscape_map(totals, TOTALS_MAP, "group", "value")))
    assert order.index("high") < order.index("low")
    assert order.index("Empty") < order.index("mid")


def test_back_to_front_handles_long_and_curved_outlines():
    def ring(*points):
        return np.array([*points, points[0]], dtype=float)

    # An L whose foot is in front of the square, though most of the L is farther north
    corner = ring((0, 0), (30, 0), (30, 5), (5, 5), (5, 90), (0, 90))
    inside = ring((10, 10), (20, 10), (20, 20), (10, 20))
    assert back_to_front([corner, inside]) == [1, 0]
    # A ring around a square is both behind it and in front of it
    around = ring((0, 0), (40, 0), (40, 40), (0, 40))
    assert back_to_front([inside, around]) == [1, 0]


def test_landscape_shows_places_inside_a_hole():
    data = pd.DataFrame({"place": ["outer", "inner"], "value": [1, 2]})
    shapes = area_map(square("outer", 0, 0, 3, hole=(1, 1, 1)), square("inner", 1, 1))
    fig = Visualizer().plot_landscape_map(data, shapes, "place", "value")
    assert list(tops(fig)) == ["outer", "inner"]
    top = [t for t in fig.data if t.text and "outer" in t.text][-1]
    assert list(top.x).count(None) == 1  # The outline and the hole


@pytest.mark.parametrize("values, message", [([1, -2, 3], "plot_region_map"), ([0, 0, 0], "zero everywhere")])
def test_landscape_needs_positive_values(values, message, totals):
    with pytest.raises(ValueError, match=message):
        Visualizer().plot_landscape_map(totals.assign(value=values), TOTALS_MAP, "group", "value")


def test_region_map_centers_the_scale_on_zero(totals):
    fig = Visualizer().plot_region_map(totals.assign(value=[-1, 4, 2]), TOTALS_MAP, "group", "value")
    scale = fig.data[-1].marker
    assert (scale.cmin, scale.cmax) == (-4, 4)
    fig = Visualizer().plot_region_map(totals, TOTALS_MAP, "group", "value")
    assert (fig.data[-1].marker.cmin, fig.data[-1].marker.cmax) == (1, 3)
    assert {t.text: t.fillcolor for t in fig.data[:-1]}["<b>Empty</b><br>value: No data"] == "#E0E0E0"


def test_region_map_of_equal_values(totals):
    fig = Visualizer().plot_region_map(totals.assign(value=5), TOTALS_MAP, "group", "value")
    assert len({t.fillcolor for t in fig.data[:-1]}) == 2  # One color, and grey for no data


def test_map_joins_areas_with_the_same_name():
    shapes = area_map(square("a", 0, 0), square("a", 3, 0), square("b", 0, 3), square(None, 3, 3), square(None, 6, 3))
    fig = Visualizer().plot_region_map(pd.DataFrame({"place": ["a"], "value": [1]}), shapes, "place", "value")
    assert len(fig.data) == 5  # a, b, two areas without a name, and the scale


def test_map_names_match_without_case_and_accents():
    features = [square("Parañaque", 0, 0, code=7)]
    labels, keys = match_places(features, ["  PARANAQUE "], "city")
    assert labels == ["Parañaque"]
    assert match_places(features, [7.0], "code")[1] == ["7"]


@pytest.mark.parametrize("names, options, message", [
    (["Low", "Hihg", "zzz"], {}, r"2 of 3 places in 'place' are not on the map: 'Hihg' \(did you mean 'High'\?\), 'zzz'"),
    (["x", "y", "z"], {}, r"No place in 'place' is on the map, such as 'x'.*name \('Low'\)"),
    (["Low", "low ", "High"], {}, "one row per category"),
    (["Low", "High", "mid"], {"geojson_key": "code"}, "no property 'code'. It has: name"),
])
def test_places_that_do_not_fit_the_map_are_explained(names, options, message):
    data = pd.DataFrame({"place": names, "value": [1, 2, 3]})
    for method in (Visualizer().plot_region_map, Visualizer().plot_landscape_map):
        with pytest.raises(ValueError, match=message):
            method(data, TOTALS_MAP, "place", "value", **options)


def test_map_can_be_a_file_an_address_or_a_geodataframe(tmp_path, totals):
    path = tmp_path / "map.geojson"
    path.write_text(json.dumps(TOTALS_MAP), encoding="utf-8")
    frame = type("GeoDataFrame", (), {"__geo_interface__": TOTALS_MAP})()
    figures = [
        Visualizer().plot_region_map(totals, source, "group", "value").to_json()
        for source in (TOTALS_MAP, path, str(path), path.as_uri(), frame)
    ]
    assert len(set(figures)) == 1


@pytest.mark.parametrize("geojson, message", [
    ({"type": "Topology"}, "TopoJSON"),
    ({"type": "FeatureCollection", "features": []}, "FeatureCollection with Polygon"),
    ([1], "FeatureCollection with Polygon"),
    (area_map(square("low", 500000, 1600000), square("high", 0, 0), square("mid", 1, 1)), "degrees"),
])
def test_unusable_maps_raise_clear_error(geojson, message, totals):
    with pytest.raises(ValueError, match=message):
        Visualizer().plot_region_map(totals, geojson, "group", "value")


def test_map_across_the_180th_meridian_stays_in_one_piece():
    shapes = area_map(square("west", 178, -17), square("east", -180, -17))
    data = pd.DataFrame({"place": ["west", "east"], "value": [1, 2]})
    west, east = sorted(Visualizer().plot_region_map(data, shapes, "place", "value").data[:-1], key=lambda t: -("west" in t.text))
    assert 0 < min(east.x) - max(west.x) < max(west.x) - min(west.x) + 1


def test_map_labels_stay_apart_and_inside():
    names = [f"Place number {i}" for i in range(16)]
    shapes = area_map(*(square(name, i % 4, i // 4) for i, name in enumerate(names)))
    data = pd.DataFrame({"place": names, "value": range(1, 17)})
    for viz in (Visualizer(), Visualizer(width=700, height=450)):
        fig = viz.plot_landscape_map(data, shapes, "place", "value")
        labels = fig.layout.annotations
        assert labels[0].text == "<b>Place number 15</b><br>16"
        for side in ("left", "right"):
            heights = sorted(label.ay for label in labels if label.xanchor == side)
            assert all(b - a > 30 for a, b in zip(heights, heights[1:]))
        assert all(0 < label.ax < fig.layout.xaxis.range[1] for label in labels)


def test_bubble_areas_follow_the_values():
    data = pd.DataFrame({"lat": [1, 2, 3, 4], "lon": [5, 6, 7, 8], "sales": [1, 4, 16, None], "shop": list("abcd")})
    fig = Visualizer().plot_bubble_map(data, "lat", "lon", "sales", "shop")
    bubbles = fig.data[0]
    assert list(bubbles.marker.size / bubbles.marker.size[-1]) == [4, 2, 1]
    assert list(bubbles.text) == ["c 16", "b 4", "a 1"]
    assert list(fig.layout.xaxis.ticktext) == ["5°E", "5.5°E", "6°E", "6.5°E", "7°E"]


def test_bubble_map_size_legend_has_the_scale_of_the_map():
    data = pd.DataFrame({"lat": [1, 2], "lon": [5, 6], "sales": [100, 400]})
    fig = Visualizer().plot_bubble_map(data, "lat", "lon", "sales")
    largest = max(fig.data[0].marker.size)
    values = [float(note.text) for note in fig.layout.annotations if note.xshift]
    widths = [circle.x1 - circle.x0 for circle in fig.layout.shapes]
    assert len(values) >= 2
    assert widths == pytest.approx([largest * np.sqrt(value / 400) for value in values])
    assert not Visualizer().plot_bubble_map(data, "lat", "lon").layout.shapes


def test_bubble_map_draws_land_below():
    data = pd.DataFrame({"lat": [0.5], "lon": [0.5]})
    land, bubbles = Visualizer().plot_bubble_map(data, "lat", "lon", geojson=TOTALS_MAP).data
    assert min(land.x[:5]) < bubbles.x[0] < max(land.x[:5])


@pytest.mark.parametrize("change, message", [
    ({"lat": [120.9]}, "other way around"), ({"sales": [-1]}, "negative"), ({"lat": ["14"]}, "'lat' must be numerical"),
])
def test_unusable_positions_raise_clear_error(change, message):
    data = pd.DataFrame({"lat": [14.6], "lon": [120.9], "sales": [1]}).assign(**change)
    with pytest.raises(ValueError, match=message):
        Visualizer().plot_bubble_map(data, "lat", "lon", "sales")


def test_simplify_keeps_corners():
    edge = np.array([[0, 0], [1, 0.01], [2, 0], [2, 2], [1, 2.01], [0, 2], [0, 0]], dtype=float)
    assert simplify(edge, 0.1).tolist() == [[0, 0], [2, 0], [2, 2], [0, 2], [0, 0]]


def test_map_numbers():
    numbers = (14_001_751, 999_960, 310_400, 10_480, 4200, 12.34, 0, -2_500_000, 3e9)
    assert [short_number(n) for n in numbers] == ["14.0M", "1.0M", "310K", "10.5K", "4,200", "12.3", "0", "-2.5M", "3.0B"]
    assert tick_values(-24, 24) == [-20, -10, 0, 10, 20]
    assert tick_values(0, 14e6, root=True) == [200000, 2e6, 5e6, 1e7]


def test_word_spread_labels_keep_clear_of_the_line_and_points():
    # Words on the line, and three that one or two rows repeat. Two of those are close together
    rows = [" ".join(f"word{i:02d}" for i in range(30) if row % (i + 2) == 0) for row in range(300)]
    rows[0] += " scam" * 40 + " legit" * 44
    rows[1] += " scam legit"
    fig = Visualizer(width=760, height=480).plot_word_spread(pd.DataFrame({"t": rows}), "t", min_uses=5)
    line, spread, repeated = fig.data
    assert {"scam", "legit"} <= set(repeated.text)

    def to_pixels(axis, values, size):
        low, high = axis.range
        return (np.log10(np.array(values, dtype=float)) - low) / (high - low) * size

    margin = fig.layout.margin
    width, height = 760 - 160, 480 - margin.t - 80
    points = [(to_pixels(fig.layout.xaxis, t.x, width), to_pixels(fig.layout.yaxis, t.y, height)) for t in fig.data]
    line_y = np.interp(np.arange(width), *points[0])
    labels = 0
    for (x, y), trace in zip(points[1:], (spread, repeated)):
        for left, bottom, text, position in zip(x, y, trace.text, trace.textposition):
            if position != "top center" or not text:
                continue
            labels += 1
            half = len(text) * 7.5 / 2
            under = line_y[max(int(left - half), 0):int(left + half)]
            assert not ((under > bottom + 10) & (under < bottom + 20)).any()
    assert labels