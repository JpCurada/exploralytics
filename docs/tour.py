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
