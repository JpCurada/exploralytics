"""Choosing charts for a DataFrame, used by Visualizer.explore."""
import html
import re

import numpy as np
import pandas as pd

from .utils import category_label, check_data

CHARTS_PER_GRID = 9
MAX_BARS = 15
MAX_GROUPS = 8          # Most categories in one raincloud
MAX_POINTS = 5000       # Most points in one raincloud, which draws each of them
LONG_TEXT = 60          # Characters
SENTENCE = 5            # Words in a text that is not a name or code
MAX_TEXTS = 20_000      # Most rows to count words in
MIN_EXPLAINED = 0.1     # Share of variation a relationship must explain to be shown

ID_NAME = re.compile(r"(^|[\W_])(id|ID|Id)$|[a-z]I[dD]$")


class Exploration(dict):
    """
    Figures chosen by ``Visualizer.explore``, by name.

    Works as a dictionary. Showing it in a notebook shows every figure.

    Attributes
    ----------
    skipped : dict
        Columns without a chart of their own, and the reason
    """

    def __init__(self, figures: dict, skipped: dict):
        super().__init__(figures)
        self.skipped = skipped

    def show(self, **kwargs) -> None:
        """Show every figure. Takes the same options as the ``show`` method of a figure."""
        for fig in self.values():
            fig.show(**kwargs)

    def write_html(self, path, title: str = "Data exploration", include_plotlyjs=True) -> None:
        """
        Save every figure, and the skipped columns, as one web page.

        Parameters
        ----------
        path : str or pathlib.Path
            File to write
        title : str, optional
            Title of the page (default: "Data exploration")
        include_plotlyjs : bool or str, optional
            True makes the page work offline (default). "cdn" makes the file about 4 MB
            smaller, but it then needs an internet connection
        """
        parts = []
        for index, fig in enumerate(self.values()):
            parts.append(fig.to_html(full_html=False, include_plotlyjs=include_plotlyjs if index == 0 else False))
        if self.skipped:
            items = "".join(
                f"<li><b>{html.escape(column)}</b>: {html.escape(reason)}</li>"
                for column, reason in self.skipped.items()
            )
            parts.append(f"<h2>Columns without a chart</h2><ul>{items}</ul>")
        page = (
            '<!DOCTYPE html><html><head><meta charset="utf-8">'
            f"<title>{html.escape(title)}</title>"
            "<style>body{font-family:sans-serif;margin:24px}</style></head>"
            f"<body><h1>{html.escape(title)}</h1>{''.join(parts)}</body></html>"
        )
        with open(path, "w", encoding="utf-8") as file:
            file.write(page)

    def _ipython_display_(self) -> None:
        self.show()
        print(self)

    def __repr__(self) -> str:
        lines = [f"Exploration with {len(self)} charts: {', '.join(self)}"]
        if self.skipped:
            lines.append("Columns without a chart:")
            lines += [f"  {column}: {reason}" for column, reason in self.skipped.items()]
        return "\n".join(lines)


def _sort_column(name: str, values: pd.Series) -> tuple:
    """Return the kind of a column, "number", "category", "text" or "skip", and why it is skipped."""
    present = values.dropna()
    if present.empty:
        return "skip", "has no values"
    try:
        unique = present.nunique()
    except TypeError:  # Lists and other values that cannot be compared
        return "skip", "holds values that cannot be counted"
    if unique == 1:
        return "skip", "has only one distinct value"
    if pd.api.types.is_datetime64_any_dtype(values) or isinstance(values.dtype, pd.PeriodDtype):
        return "skip", "holds dates, try plot_stream"
    if pd.api.types.is_timedelta64_dtype(values):
        return "skip", "holds time spans, convert them to numbers first"
    if pd.api.types.is_bool_dtype(values):
        return "category", None
    if pd.api.types.is_numeric_dtype(values):
        if pd.api.types.is_integer_dtype(values):
            numbers_rows = unique == len(values) > 2 and present.max() - present.min() == unique - 1
            if ID_NAME.search(name) or numbers_rows:
                return "skip", "looks like an ID"
        return ("category" if unique == 2 else "number"), None
    texts = present.astype(str)
    if texts.str.len().median() > LONG_TEXT:
        return "text", None
    if unique > len(present) / 2:
        if texts.str.count(r"\S+").median() >= SENTENCE:
            return "text", None
        return "skip", "has a different value in most rows"
    return "category", None


def _strongest_pair(numbers: pd.DataFrame):
    """Find the two columns with the strongest correlation, or None if all are weak."""
    corr = numbers.corr(min_periods=20).to_numpy()
    strength = np.nan_to_num(np.abs(np.tril(corr, -1)))
    row, col = np.unravel_index(strength.argmax(), strength.shape)
    if strength[row, col] ** 2 < MIN_EXPLAINED:
        return None
    return numbers.columns[col], numbers.columns[row], corr[row, col]


def _strongest_grouping(numbers: pd.DataFrame, categories: pd.DataFrame):
    """Find the category and number where groups differ the most, or None if none do."""
    best, pair = MIN_EXPLAINED, None
    for category in categories:
        if not 2 <= categories[category].nunique() <= MAX_GROUPS:
            continue
        # One pass over the data for all numbers
        groups = numbers.groupby(categories[category])
        sizes, means, variances = groups.count(), groups.mean(), groups.var()
        within = ((sizes - 1) * variances).sum()
        between = (sizes * (means - (sizes * means).sum() / sizes.sum()) ** 2).sum()
        for number in numbers:
            if sizes[number].min() < 5 or not within[number] + between[number] > 0:
                continue
            count, num_groups = sizes[number].sum(), len(sizes)
            total = (within[number] + between[number]) / (count - 1)
            # Corrected for the number of groups, as more groups always explain more
            explained = 1 - within[number] / (count - num_groups) / total
            if explained > best:
                best, pair = explained, (category, number, explained)
    return pair


def explore(viz, df: pd.DataFrame, footer: str = None, max_bar_charts: int = 8) -> Exploration:
    """Choose and draw the charts. See Visualizer.explore."""
    check_data(df)
    data = df.reset_index(drop=True)
    data.columns = [str(column) for column in data.columns]
    repeated = data.columns[data.columns.duplicated()].unique().tolist()
    if repeated:
        raise ValueError(f"Column names must be unique, repeated: {repeated}")

    kinds, skipped = {"number": [], "category": [], "text": []}, {}
    for column in data:
        kind, reason = _sort_column(column, data[column])
        if kind == "skip":
            skipped[column] = reason
        else:
            kinds[kind].append(column)

    numbers = data[kinds["number"]].astype(float).replace([np.inf, -np.inf], np.nan)
    categories = pd.DataFrame(
        {column: data[column].map(category_label, na_action="ignore").astype(object) for column in kinds["category"]},
        index=data.index,
    )

    figures = {}
    if data.isna().any(axis=None):
        figures["missing_values"] = viz.plot_missing_values(data, footer=footer)

    for start in range(0, numbers.shape[1], CHARTS_PER_GRID):
        columns = list(numbers.columns[start:start + CHARTS_PER_GRID])
        name = "histograms" if start == 0 else f"histograms_{start // CHARTS_PER_GRID + 1}"
        figures[name] = viz.plot_histograms(
            numbers,
            specific_cols=columns,
            num_cols=min(len(columns), 3),
            title="How are the numbers distributed?",
            subtitle="Dashed line: median",
            footer=footer,
            show_median=True,
        )

    for column in list(categories)[max_bar_charts:]:
        skipped[column] = f"is beyond the first {max_bar_charts} bar charts, raise max_bar_charts to see it"
    for column in list(categories)[:max_bar_charts]:
        unique = categories[column].nunique()
        fig = viz.plot_hbar(
            categories,
            column,
            title=f"How common is each value of {column}?",
            subtitle="Number of rows" + (f", top {MAX_BARS} of {unique:,} values" if unique > MAX_BARS else ""),
            footer=footer,
            top_n=MAX_BARS,
        )
        fig.update_yaxes(type="category")  # Labels such as "1" are not numbers
        figures[f"hbar_{column}"] = fig

    for column in kinds["text"]:
        texts = data[[column]].dropna()
        sampled = len(texts) > MAX_TEXTS
        if sampled:
            texts = texts.sample(MAX_TEXTS, random_state=0)
        try:
            fig = viz.plot_top_words(
                texts,
                column,
                title=f"Which words come up the most in {column}?",
                subtitle=f"Share of a random sample of {MAX_TEXTS:,} rows that use each word" if sampled else None,
                footer=footer,
                top_n=MAX_BARS,
            )
        except ValueError:
            skipped[column] = "has no words that are used in more than one row"
        else:
            figures[f"top_words_{column}"] = fig

    if numbers.shape[1] >= 2:
        figures["correlation_map"] = viz.plot_correlation_map(numbers, footer=footer)
        pair = _strongest_pair(numbers)
        if pair:
            x_col, y_col, correlation = pair
            count = len(numbers[[x_col, y_col]].dropna())
            figures["scatter_density"] = viz.plot_scatter_density(
                numbers,
                x_col,
                y_col,
                title=f"How do {x_col} and {y_col} move together?",
                subtitle=f"The strongest correlation in the data: {correlation:.2f}",
                footer=footer,
                point_size=3 if count > 2000 else 6,
                point_opacity=float(np.clip(300 / count, 0.05, 0.7)),
            )

    grouping = _strongest_grouping(numbers, categories)
    if grouping:
        category, number, explained = grouping
        rows = pd.DataFrame({category: categories[category], number: numbers[number]}).dropna()
        subtitle = f"The biggest difference between groups: {category} explains {explained:.0%} of the variation"
        if len(rows) > MAX_POINTS:
            rows = rows.sample(MAX_POINTS, random_state=0)
            subtitle += f". Random sample of {MAX_POINTS:,} rows"
        figures["raincloud"] = viz.plot_raincloud(
            rows,
            category,
            number,
            title=f"How does {number} differ by {category}?",
            subtitle=subtitle,
            footer=footer,
        )

    if not figures:
        reasons = "; ".join(f"'{column}' {reason}" for column, reason in skipped.items())
        raise ValueError(f"There is nothing to show: {reasons}")
    return Exploration(figures, skipped)
