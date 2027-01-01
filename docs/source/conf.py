import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE / "_ext"), str(HERE.parent), str(HERE.parents[1] / "src")]

import exploralytics  # noqa: E402

project = "Exploralytics"
author = "John Paul Curada"
copyright = "2024, John Paul Curada"
release = version = exploralytics.__version__

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinx_copybutton",
    "tour_charts",
]

autodoc_member_order = "bysource"
autodoc_preserve_defaults = True  # Show px.colors.diverging.Earth, not its list of colors
toc_object_entries_show_parents = "hide"
pygments_style = "friendly"
pygments_dark_style = "nord-darker"

html_theme = "furo"
html_title = "Exploralytics"
html_static_path = ["_static", "../images"]
html_css_files = ["custom.css"]
html_js_files = ["charts.js"]
html_logo = "_static/logo.svg"
html_favicon = "_static/logo.svg"
html_baseurl = os.environ.get("READTHEDOCS_CANONICAL_URL", "")
html_theme_options = {
    "source_repository": "https://github.com/JpCurada/exploralytics/",
    "source_branch": "main",
    "source_directory": "docs/source/",
    "light_css_variables": {
        "font-stack": "'Atkinson Hyperlegible Next', Verdana, sans-serif",
        "font-stack--headings": "'Atkinson Hyperlegible Next', Verdana, sans-serif",
        "font-stack--monospace": "'Atkinson Hyperlegible Mono', Consolas, monospace",
        "color-foreground-primary": "#26332f",
        "color-foreground-secondary": "#50605a",
        "color-foreground-muted": "#5f6f69",
        "color-background-secondary": "#eff5eb",
        "color-background-border": "#d3dfcd",
        "color-brand-primary": "#1c6b60",
        "color-brand-content": "#1c6b60",
        "color-brand-visited": "#1c6b60",
        "color-sidebar-link-text--top-level": "#26332f",
        "color-api-name": "#1c6b60",
        "color-api-pre-name": "#50605a",
        "color-heading": "#173f38",
        "color-highlight-on-target": "#e3efdb",
        "color-code-background": "#f3f6f1",
        "color-code-comment": "#50605a",
        "color-code-number": "#1f7a4d",
        "color-code-module": "#0b6a94",
        "color-code-braces": "#3f6f9e",
        "color-code-prompt": "#a84d00",
        "color-mark": "#1c6b60",
        "color-ring": "#6a7f93",
    },
    "dark_css_variables": {
        "color-foreground-primary": "#dbe5df",
        "color-foreground-secondary": "#a9b9b1",
        "color-foreground-muted": "#93a59c",
        "color-background-primary": "#18302b",
        "color-background-secondary": "#132722",
        "color-background-border": "#33504a",
        "color-brand-primary": "#a8d68b",
        "color-brand-content": "#a8d68b",
        "color-brand-visited": "#a8d68b",
        "color-sidebar-link-text--top-level": "#dbe5df",
        "color-api-name": "#a8d68b",
        "color-api-pre-name": "#a9b9b1",
        "color-heading": "#f1f6f3",
        "color-highlight-on-target": "#28483f",
        "color-code-background": "#10211d",
        "color-code-comment": "#93a59c",
        "color-code-number": "#d3b0cd",
        "color-code-module": "#8fbcbb",
        "color-code-braces": "#ebcb8b",
        "color-code-prompt": "#93a59c",
        "color-mark": "#94c973",
        "color-ring": "#9fb2c4",
    },
}
