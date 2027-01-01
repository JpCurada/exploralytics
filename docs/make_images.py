"""Save each chart of examples/tour.ipynb as an image for the README.

Needs the kaleido package. Run from anywhere: python docs/make_images.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

notebook = json.loads((ROOT / "examples" / "tour.ipynb").read_text(encoding="utf-8"))
namespace = {}
for cell in notebook["cells"]:
    code = "".join(cell["source"])
    if cell["cell_type"] != "code" or code.startswith("%"):
        continue
    exec(code, namespace)
    chart = re.search(r"^fig = viz\.plot_(\w+)", code, re.M)
    if chart:
        path = ROOT / "docs" / "images" / f"{chart.group(1)}.png"
        namespace["fig"].write_image(path)
        print(path.relative_to(ROOT).as_posix())
