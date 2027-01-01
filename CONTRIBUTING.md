# Contributing to Exploralytics

Thank you for helping out. Bug reports, chart ideas, documentation fixes and code are all welcome, and you do not need to be an expert.

- **Found a bug or want a chart?** [Open an issue](https://github.com/JpCurada/exploralytics/issues/new/choose).
- **Want to write code?** Pick an issue labeled [good first issue](https://github.com/JpCurada/exploralytics/labels/good%20first%20issue) and comment that you are working on it. For anything bigger, open an issue first so we can agree on the approach.

## Set up

You need Python 3.9 or newer. Fork the repository on GitHub, then:

```bash
git clone https://github.com/YOUR-USERNAME/exploralytics.git
cd exploralytics
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -e . pytest
python -m pytest
```

All tests should pass before you change anything.

## Make a change

1. Create a branch: `git checkout -b add-ridgeline-chart`
2. Make the change, and add a test that fails without it.
3. Run `python -m pytest`.
4. Add a line to the top section of `CHANGELOG.md`. Start an `## [Unreleased]` section if there is none, as the top one may already be released.
5. Open a pull request. Tests run automatically on several versions of Python and Plotly.

Commit messages start with a type, such as `feat: add ridgeline chart`. The others are `fix`, `docs`, `test`, `refactor`, `ci` and `chore`.

## Add a chart

All charts are methods of `Visualizer` in `src/exploralytics/visualize/visualizer.py`. `plot_dumbbell` is a good example to copy.

- **Parameters** come in this order: `df`, the columns, `title`, `subtitle`, `footer`, then options. Reuse existing names such as `x_col` and `top_n`.
- **Layout:** finish with `return self._apply_layout(...)`. It handles the title, legend, font and footer.
- **Colors:** use `self.color` for the main color and `self._category_colors(...)` for several categories.
- **Behavior:** return the figure without calling `.show()`, and do not change the DataFrame you are given.
- **Errors:** raise a `ValueError` with a clear message for data that cannot be drawn.
- **Python 3.9:** avoid `match` and `X | None`.

Then:

1. Add the chart to `PLOTS` in `tests/test_visualizer.py`, which runs the shared checks on it. Add a test of your own for the values it draws.
2. Add it to `examples/tour.ipynb`, in a cell with `fig = viz.plot_...` and a `title` that asks a question. The documentation takes its code and charts from there, so the cell may only use the sample data.
3. Create its image with `pip install kaleido` and `python docs/make_images.py`. Commit only the images that you meant to change.
4. Describe it on the page in `docs/source/charts` that fits, followed by `.. chart:: name` and `:data:` with the shape of the data it needs. That adds the chart, its first rows, its code and a table of its parameters, which comes from the docstring.
5. Add `name: what it is for` under the matching question in `docs/source/visualization.rst`, to the tables in `README.md` and `skills/exploralytics/SKILL.md`, and to the list in `src/exploralytics/__init__.py`.
6. Run `python docs/make_ai_files.py`, which updates the chart reference that coding agents read. Do this after every change to a docstring, a chart page or an example. A test fails if you forget.

**Look at the image.** Tests cannot see overlapping labels. Try long names, many categories and a small size such as `Visualizer(width=700, height=450)`.

## Build the documentation

```bash
pip install -r docs/requirements.txt
python -m sphinx -W docs/source docs/build
```

Then open `docs/build/index.html`. `-W` turns warnings into errors, as Read the Docs does.

| To change | Edit |
| --- | --- |
| Text of the pages | `docs/source/*.rst` and `docs/source/charts/*.rst` |
| Example code, titles and data | `examples/tour.ipynb` |
| What coding agents are told | `skills/exploralytics/SKILL.md` and `docs/make_ai_files.py` |
| Options of a method | Its docstring in `visualizer.py` |
| Colors and fonts of the site | `docs/source/conf.py` and `docs/source/_static/custom.css` |

## Code of conduct

Everyone taking part is expected to follow the [code of conduct](CODE_OF_CONDUCT.md).
