import re
import runpy
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import pytest

import exploralytics
from exploralytics import Visualizer
from exploralytics.visualize._geometry import hexbin, squarify, whole_percentages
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
        "half": ["first"] * 10 + ["second"] * 10,
        "date": pd.date_range("2024-01-15", periods=20, freq="7D"),
    })


@pytest.fixture
def totals():
    return pd.DataFrame({"group": ["low", "high", "mid"], "value": [1.0, 3.0, 2.0], "later": [2.0, 0.0, 2.5]})


# Every plot method goes here: name -> call(viz, df, totals, **common options)
PLOTS = {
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
