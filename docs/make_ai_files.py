"""Write the chart reference of skills/exploralytics, which coding agents read.

It comes from the docstrings, the pages in docs/source/charts and examples/tour.ipynb, so edit those instead.
The documentation build also turns the skill into llms.txt. Run from anywhere: python docs/make_ai_files.py
"""
import re
from pathlib import Path

from tour import ROOT, read_charts, read_parameters

from exploralytics import Visualizer  # After tour, which makes src/ importable

SKILL = ROOT / "skills" / "exploralytics"
PAGES = ROOT / "docs" / "source" / "charts"
SITE = "https://exploralytics.readthedocs.io/en/latest/"
SAMPLES = {
    "orders": "`orders` has one row per order, `viz` is a `Visualizer`.",
    "provinces": "`provinces` has one row per place, `philippines` is a GeoJSON address, `viz` is a `Visualizer`.",
    "reviews": "`reviews` has one text per row, `viz` is a `Visualizer`.",
}


def to_markdown(text):
    """Convert the few kinds of reStructuredText that the chart pages use."""
    text = re.sub(r"^\.\. _[\w-]+:\n", "", text, flags=re.M)
    text = re.sub(r"^\.\. code-block:: (\w+)\n\n((?:(?:   .*)?\n)+)",
                  lambda m: f"```{m[1]}\n" + re.sub(r"^   ", "", m[2].strip("\n"), flags=re.M) + "\n```\n\n", text, flags=re.M)
    text = re.sub(r":\w+:`([^`<]+?) *<[^`]*>`", r"\1", text)
    text = re.sub(r"`([^`<]+?) *<(http[^`>]*)>`_", r"[\1](\2)", text)
    text = re.sub(r"(?<!`)`([^`]+)`_", r"\1", text)
    text = re.sub(r"(?<!`)``(?!`)", "`", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def list_parameters(method):
    """Return the parameters of a method as a list."""
    return "**Parameters:**\n\n" + "\n".join(
        f"- `{name}` ({kind.strip()}, {f'default `{default}`' if default else 'required'}): {text}"
        for name, default, kind, text in read_parameters(method)
    )


def write_page(path):
    """Return a page of docs/source/charts as Markdown, with the parameters and code of each chart."""
    charts = read_charts()
    text = path.read_text(encoding="utf-8")
    title, rest = re.match(r"(.+)\n=+\n(.*)", text, re.S).groups()
    sections = re.split(r"^([^\n.].*)\n-{3,}\n", re.sub(r"^\.\. _[\w-]+:\n\n", "", rest, flags=re.M), flags=re.M)
    samples = next(note for sample, note in SAMPLES.items() if f"<sample-{sample}>" in sections[0])
    intro = to_markdown(re.sub(r"\s*The\s+examples\s+use\s+the\s+:ref:`[^`]+`\s+data\.", "", sections[0]))
    parts = [f"# {title}", "Made by `docs/make_ai_files.py`. Do not edit.", f"{intro}\n\nIn the examples, {samples}"]
    for heading, body in zip(sections[1::2], sections[2::2]):
        chart = re.search(r"^\.\. chart:: (\w+)\n   :data: (.*)\n", body, re.M)
        if not chart:
            parts.append(f"## {heading}\n\n{to_markdown(body)}")
            if heading == "Explore":
                parts.append(list_parameters(Visualizer.explore))
            continue
        name, data = chart.groups()
        about = to_markdown(body.replace(chart.group(), ""))
        code = charts[name]["code"].replace("\nfig.show()", "")
        parts += [
            f"## plot_{name}: {heading.lower()}", about, f"**Data:** {to_markdown(data)}",
            list_parameters(getattr(Visualizer, f"plot_{name}")), f"```python\n{code}\n```",
        ]
    return "\n\n".join(parts) + "\n"


def make_reference():
    """Return the text of each file in the references of the skill, by name."""
    return {f"{path.stem}.md": write_page(path) for path in sorted(PAGES.glob("*.rst"))}


def write_llms_files(folder: Path, site: str = ""):
    """Write llms.txt, llms-full.txt and the pages that they link to, for a website at `site`."""
    site = (site or SITE).rstrip("/") + "/"
    guide = re.sub(r"\A---\n.*?\n---\n", "", (SKILL / "SKILL.md").read_text(encoding="utf-8"), flags=re.S).strip()
    guide = guide.replace("](references/", f"]({site}ai/").replace("`references/", "`ai/")
    reference = make_reference()
    (folder / "ai").mkdir(exist_ok=True)
    (folder / "ai" / "guide.md").write_text(guide + "\n", encoding="utf-8")
    links = []
    for name, text in reference.items():
        (folder / "ai" / name).write_text(text, encoding="utf-8")
        charts = ", ".join(re.findall(r"^## (plot_\w+|Explore)", text, re.M)).replace("Explore", "explore")
        links.append(f"- [{text.splitlines()[0][2:]}]({site}ai/{name}): {charts}")
    (folder / "llms.txt").write_text("\n".join([
        "# Exploralytics", "",
        f"> Python library with {len(read_charts())} ready-made Plotly charts for pandas DataFrames, each from one method "
        "call. Install it with `pip install exploralytics`.", "",
        "Read the guide first. Then open the page of the chart you need, as it has the exact parameters.", "",
        "## Guide", "",
        f"- [How to use Exploralytics]({site}ai/guide.md): which chart answers which question, and how to shape the data",
        "", "## Charts", "", *links, "", "## Optional", "",
        f"- [Everything in one file]({site}llms-full.txt)",
        f"- [Documentation for people]({site})",
        "- [Changelog](https://github.com/JpCurada/exploralytics/blob/main/CHANGELOG.md)", "",
    ]), encoding="utf-8")
    (folder / "llms-full.txt").write_text("\n\n".join([guide, *reference.values()]), encoding="utf-8")


if __name__ == "__main__":
    for name, text in make_reference().items():
        (SKILL / "references" / name).write_bytes(text.encode("utf-8"))  # Same line ends on every system
        print(f"skills/exploralytics/references/{name}")
