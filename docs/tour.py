"""Read and run examples/tour.ipynb, which the documentation takes its charts and code from."""
import inspect
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMAGES = ROOT / "docs" / "images"
SIZE = (760, 480)  # About the width of the documentation, so that labels stay readable
SIZES = {
    "waffle": (760, 330), "treemap_bar": (760, 600), "sunburst": (760, 600),
    "landscape_map": (760, 760), "region_map": (760, 760), "bubble_map": (760, 760),
}
PUBLISHED = "https://raw.githubusercontent.com/JpCurada/exploralytics/main/examples/"

sys.path.insert(0, str(ROOT / "src"))


def read_cells():
    """Return the code cells of the notebook, without those that install packages."""
    notebook = json.loads((ROOT / "examples" / "tour.ipynb").read_text(encoding="utf-8"))
    cells = ["".join(cell["source"]) for cell in notebook["cells"] if cell["cell_type"] == "code"]
    return [cell for cell in cells if not cell.startswith("%")]


def run(cell, namespace):
    """Run a cell with the data files of this folder, instead of the ones that are published."""
    exec(cell.replace(PUBLISHED, (ROOT / "examples").as_posix() + "/"), namespace)


def chart_name(cell):
    """Return 'dumbbell' for a cell with `fig = viz.plot_dumbbell(...)`, or None."""
    found = re.search(r"^fig = viz\.plot_(\w+)", cell, re.M)
    return found and found.group(1)


def read_charts():
    """Return the code and the title of each chart, by name."""
    charts = {}
    for cell in read_cells():
        name = chart_name(cell)
        if name:
            title = re.search(r"\btitle='([^']+)'", cell).group(1)
            charts[name] = {"code": re.sub(r"\nfig\s*$", "\nfig.show()", cell), "title": title}
    return charts


def read_parameters(method):
    """Return the name, default, type and description of each parameter, from the code and its docstring."""
    section = inspect.getdoc(method).split("Parameters\n----------\n")[1].split("\n\nReturns\n")[0]
    described = {}
    for names, kind, text in re.findall(r"^(\w+(?:, \w+)*) : (.*)\n((?:    .*\n?)+)", section, re.M):
        text = re.sub(r"\s*\(default: [^)]*\)", "", " ".join(text.split()))
        described.update(dict.fromkeys(names.split(", "), (kind.replace(", optional", ""), text)))
    parameters = list(inspect.signature(method).parameters.values())[1:]
    unknown = set(described) ^ {parameter.name for parameter in parameters}
    if unknown:
        raise ValueError(f"The docstring of {method.__name__} does not match its parameters: {unknown}")
    return [(p.name, "" if p.default is p.empty else repr(p.default), *described[p.name]) for p in parameters]


def read_sample_data():
    """Return the cells that the examples need: the setup, orders, provinces and reviews."""
    return [cell for cell in read_cells() if re.search(r"^(viz|products|provinces|good) = ", cell, re.M)]


def draw_charts():
    """Run the notebook and yield the name, the figure and the arguments of each chart."""
    namespace = {}
    for cell in read_cells():
        name = chart_name(cell)
        if not name and "viz.explore(" in cell:
            continue  # Draws many charts that the documentation does not show
        if not name:
            run(cell, namespace)
            continue
        viz = namespace["viz"]
        viz.width, viz.height = SIZES.get(name, SIZE)
        method, calls = getattr(viz, f"plot_{name}"), []

        def record(*args, **kwargs):
            calls.append(inspect.signature(method).bind(*args, **kwargs).arguments)
            return method(*args, **kwargs)

        setattr(viz, f"plot_{name}", record)
        run(cell, namespace)
        yield name, namespace["fig"], calls[0]
