"""Directives that show the charts of examples/tour.ipynb, so that no example is written twice.

.. chart:: dumbbell            The chart, its data, its code and its parameters
   :data: One row per category  What the data has to look like
.. table-code::                Code that is run, with its last line shown as a table
.. chart-list::                Small charts that link to their section, as `name: what it is for`
.. chart-picker::              A list of questions, each with its chart and code
.. tour-code:: orders          The cells of the notebook that make this DataFrame
"""
import ast
import functools
import inspect
import json
import re
from html import escape
from pathlib import Path

import pandas as pd
from docutils import nodes
from docutils.parsers.rst import directives
from sphinx.errors import ExtensionError
from sphinx.util.docutils import SphinxDirective

from exploralytics import Visualizer
from tour import SIZE, SIZES, draw_charts, read_cells, read_charts

CHARTS = read_charts()
LABELS = {
    "hbar": "Horizontal bars",
    "dot": "Dot plot",
    "scatter_density": "Scatter with density",
    "correlation_with_target": "Correlation with a target",
}


def label_of(name):
    return LABELS.get(name, name.replace("_", " ").capitalize())


class chart_html(nodes.General, nodes.Element):
    """HTML that needs to know which page it is on. `{static}` and `{chart:name}` become links."""


def visit_chart_html(self, node):
    builder = self.builder
    here = builder.current_docname

    def link(match):
        name = match.group(1)
        return f"{builder.get_relative_uri(here, builder.env.chart_pages[name])}#chart-{name}"

    html = node["html"].replace("{static}", "../" * here.count("/") + "_static")
    self.body.append(re.sub(r"{chart:(\w+)}", link, html))
    raise nodes.SkipNode


def skip_node(self, node):
    raise nodes.SkipNode


def image(name, lazy=True):
    alt = escape(f"{label_of(name)} chart titled: {CHARTS[name]['title']}")
    loading = ' loading="lazy"' if lazy else ""
    width, height = SIZES.get(name, SIZE)
    return f'<img src="{{static}}/{name}.png" width="{width}" height="{height}" alt="{alt}"{loading}>'


def code_block(code):
    return nodes.literal_block(code, code, language="python")


@functools.lru_cache(maxsize=None)
def drawn():
    """Run the notebook once per build."""
    return {name: (fig, arguments) for name, fig, arguments in draw_charts()}


def make_table(head, rows, classes):
    """Build a table of cells that are lists of nodes."""
    def make_row(cells):
        return nodes.row("", *(nodes.entry("", nodes.paragraph("", "", *cell)) for cell in cells))

    group = nodes.tgroup(
        "", *(nodes.colspec(colwidth=1) for _ in head[0]),
        nodes.thead("", *map(make_row, head)), nodes.tbody("", *map(make_row, rows)), cols=len(head[0]),
    )
    return nodes.table("", group, classes=classes)


def show_value(value):
    if isinstance(value, pd.Timestamp):
        return f"{value:%Y-%m-%d}"
    if isinstance(value, float):
        return "(missing)" if pd.isna(value) else f"{value:,.2f}"
    return "(missing)" if value is None or value is pd.NaT else str(value)


def code(text):
    return nodes.literal("", text)


def data_table(data, roles=None):
    """Show the first rows, and under each column name the parameter that takes it."""
    rows = data.head(4 if len(data) > 5 else 5)
    head = [[[nodes.Text(str(column))] for column in data.columns]]
    if roles:
        head.append([[code(roles[column])] if column in roles else [] for column in data.columns])
    cells = zip(*([[nodes.Text(show_value(value))] for value in rows[column]] for column in data.columns))
    return make_table(head, cells, ["data-table"])


def example_data(name):
    """Return the columns that a chart uses, and the parameter that takes each."""
    _, arguments = drawn()[name]
    data, roles = arguments["df"], {}
    for parameter, value in arguments.items():
        if parameter.endswith(("_col", "_cols", "target_column")) and parameter != "num_cols":
            for column in [value] if isinstance(value, str) else value:
                roles[column] = f"{roles[column]}, {parameter}" if column in roles else parameter
    if name == "missing_values":
        data = data[data.isna().any(axis=1)]
        data = data[["sub_category", "sales", *data.columns[data.isna().any()]]]
    elif name != "correlation_with_target" and roles:
        data = data[list(roles)]
    if "vectors" in arguments:
        vectors = arguments["vectors"].to_numpy().astype(int)
        data = data.assign(vectors=[f"[{', '.join(map(str, row[:6]))}, …]" for row in vectors])
        roles["vectors"] = "vectors"
    return data, roles, len(arguments["df"])


def parameter_rows(method):
    """Return the name, default and description of each parameter, from the code and its docstring."""
    section = inspect.getdoc(method).split("Parameters\n----------\n")[1].split("\n\nReturns\n")[0]
    described = {}
    for names, text in re.findall(r"^(\w+(?:, \w+)*) : .*\n((?:    .*\n?)+)", section, re.M):
        text = re.sub(r"\s*\(default: [^)]*\)", "", " ".join(text.split()))
        described.update(dict.fromkeys(names.split(", "), text))
    parameters = list(inspect.signature(method).parameters.values())[1:]
    unknown = set(described) ^ {parameter.name for parameter in parameters}
    if unknown:
        raise ExtensionError(f"The docstring of {method.__name__} does not match its parameters: {unknown}")
    return [(p.name, "" if p.default is p.empty else repr(p.default), described[p.name]) for p in parameters]


class ChartDirective(SphinxDirective):
    required_arguments = 1

    def check(self, names):
        for name in names:
            if name not in CHARTS:
                raise self.error(f"examples/tour.ipynb has no chart named '{name}'")
        self.env.note_dependency(str(Path(__file__).parents[3] / "examples" / "tour.ipynb"))
        return names


class Chart(ChartDirective):
    option_spec = {"data": directives.unchanged_required}

    def run(self):
        name, = self.check(self.arguments)
        figure = (
            f'<figure class="chart" data-chart="{name}" data-label="{label_of(name)}">'
            f'<div class="chart-plate">{image(name)}</div>'
            f'<button type="button" class="chart-button" aria-label="Make it interactive: {label_of(name)}" hidden>'
            'Make it interactive</button>'
            '<p class="chart-status" role="status"></p></figure>'
        )
        # Links lead to the heading, not to the chart below it
        self.state.parent["ids"].append(f"chart-{name}")
        source = CHARTS[name]["code"]
        needed = next((part for part in ("provinces", "reviews", "orders") if re.search(rf"\b{part}\b", source)), None)
        needs = "Run :ref:`the setup <sample-setup>`"
        needs += f" and :ref:`the sample {needed} <sample-{needed}>` first." if needed else " first."
        data, roles, size = example_data(name)
        shown = "All" if size <= 5 else "The first 4 of"
        about = f"{self.options['data']} {shown} {size:,} rows of this example"
        about += ", with the parameter that takes each column:" if roles else ":"
        if name == "missing_values":
            about = f"{self.options['data']} A few of the {size:,} rows and 14 columns of this example:"
            assert drawn()[name][1]["df"].shape[1] == 14
        parameters = make_table(
            [[[nodes.Text(text)] for text in ("Parameter", "Default", "What it does")]],
            [
                [[code(parameter)], [code(default)] if default else [nodes.Text("Required")], [nodes.Text(text)]]
                for parameter, default, text in parameter_rows(getattr(Visualizer, f"plot_{name}"))
            ],
            ["parameter-table"],
        )
        reference = f":meth:`plot_{name}() <exploralytics.Visualizer.plot_{name}>` in the API reference has the types."
        return [
            chart_html(html=figure),
            nodes.rubric("", "Data"), *self.parse_text_to_nodes(about), data_table(data, roles),
            nodes.rubric("", "Code"), *self.parse_text_to_nodes(needs), code_block(source),
            nodes.rubric("", "Parameters"), parameters, *self.parse_text_to_nodes(reference),
        ]


class TableCode(SphinxDirective):
    """Run code and show it with the table that its last line makes. Variables stay for the rest of the page."""
    has_content = True

    def run(self):
        source = "\n".join(self.content)
        namespace = self.env.temp_data.setdefault("table_code", {"pd": pd})
        *steps, last = ast.parse(source).body
        exec(compile(ast.Module(steps, []), "table-code", "exec"), namespace)
        table = eval(compile(ast.Expression(last.value), "table-code", "eval"), namespace)
        return [code_block(source), data_table(table)]


class ChartList(ChartDirective):
    required_arguments = 0
    has_content = True

    def run(self):
        items = [line.split(": ") for line in self.content if line.strip()]
        self.check([name for name, _ in items])
        items = "".join(
            f'<li><a href="{{chart:{name}}}">{image(name)}'
            f'<span class="chart-question">{escape(CHARTS[name]["title"])}</span>'
            f'<span class="chart-name">{label_of(name)}: {escape(purpose)}</span></a></li>'
            for name, purpose in items
        )
        return [chart_html(html=f'<ul class="chart-list">{items}</ul>')]


class ChartPicker(ChartDirective):
    required_arguments = 0
    has_content = True

    def run(self):
        names = self.check(" ".join(self.content).split())
        result = [chart_html(html='<fieldset class="picker"><legend>What do you want to know?</legend>')]
        for i, name in enumerate(names):
            checked = " checked" if i == 0 else ""
            result.append(chart_html(html=(
                f'<input type="radio" name="picker" id="pick-{name}"{checked}>'
                f'<label for="pick-{name}">{escape(CHARTS[name]["title"])}</label>'
                f'<div class="picker-answer"><div class="chart-plate">{image(name, lazy=i > 0)}</div>'
            )))
            # Only the call itself. The section of the chart shows how its data is prepared
            call = CHARTS[name]["code"]
            result.append(code_block(call[call.index("fig = viz."):].replace("\nfig.show()", "")))
            result.append(chart_html(html=(
                f'<p><a href="{{chart:{name}}}">Run this example: {label_of(name).lower()}</a></p></div>'
            )))
        result.append(chart_html(html="</fieldset>"))
        return result


class TourCode(SphinxDirective):
    """Show the cells of the notebook that assign a variable and draw no chart."""
    required_arguments = 1
    option_spec = {"class": directives.class_option}

    def run(self):
        name = self.arguments[0]
        cells = [c for c in read_cells() if re.search(rf"^{name} = ", c, re.M) and "fig = " not in c]
        if not cells:
            raise self.error(f"examples/tour.ipynb does not make '{name}'")
        return [code_block(re.sub(rf"\n{name}(\.head\(\))?\s*$", "", cell)) for cell in cells]


def find_pages(app, env, *_):
    """Remember which page explains each chart, and make sure that there is one for all."""
    pages = {}
    for path in sorted(Path(app.srcdir).rglob("*.rst")):
        for name in re.findall(r"^\.\. chart:: (\w+)", path.read_text(encoding="utf-8"), re.M):
            pages[name] = path.relative_to(app.srcdir).with_suffix("").as_posix()
    missing = sorted(set(CHARTS) - set(pages))
    if missing:
        raise ExtensionError(f"Add '.. chart::' to a page in docs/source/charts for: {', '.join(missing)}")
    env.chart_pages = pages


def write_figures(app, error):
    """Save the interactive charts and Plotly itself, which load when a reader asks for them."""
    if error or app.builder.format != "html":
        return
    from plotly.offline import get_plotlyjs

    folder = Path(app.outdir) / "_static" / "interactive"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "plotly.js").write_text(get_plotlyjs(), encoding="utf-8")
    for name, (fig, _) in drawn().items():
        # A script instead of JSON, so that it also loads from a file on disk
        figure = f"window.tourCharts = window.tourCharts || {{}};\nwindow.tourCharts[{json.dumps(name)}] = "
        (folder / f"{name}.js").write_text(figure + fig.to_json() + ";\n", encoding="utf-8")


def setup(app):
    app.add_node(chart_html, html=(visit_chart_html, None), **{
        builder: (skip_node, None) for builder in ("latex", "text", "man", "texinfo")
    })
    app.add_directive("chart", Chart)
    app.add_directive("table-code", TableCode)
    app.add_directive("chart-list", ChartList)
    app.add_directive("chart-picker", ChartPicker)
    app.add_directive("tour-code", TourCode)
    app.connect("env-before-read-docs", find_pages)
    app.connect("build-finished", write_figures)
    return {"version": "1", "parallel_read_safe": True, "parallel_write_safe": True}
