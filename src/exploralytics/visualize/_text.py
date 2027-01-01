"""Counting words and phrases in a column of text."""
import html
import re
from collections import Counter

import numpy as np
import pandas as pd

from ._stopwords import ENGLISH, FILIPINO, NEGATIONS

NOT_WORDS = re.compile(r"<[^>]+>|https?://\S+|www\.\S+|\S+@\S+\.\S+|@\w+")
# Phrases do not continue past these
BREAKS = re.compile(r"[.!?,;:()\[\]{}\"“”…|/\n\r•]+|\s[-–—]+\s|—")
WORD = re.compile(r"[^\W_]+(?:['-][^\W_]+)*")


def split_phrases(text: str) -> list:
    """Split a text into parts without punctuation, each a list of lower case words."""
    text = html.unescape(NOT_WORDS.sub(" | ", text)).replace("’", "'").lower()
    return [
        [re.sub(r"'s$", "", word) for word in WORD.findall(part)]
        for part in BREAKS.split(text)
    ]


class WordCounts:
    """
    Words or phrases of a column of text, counted per row.

    Parameters
    ----------
    texts : pandas.Series
        Column with text. Rows without any word are left out
    ngram : int
        Number of words per phrase. Phrases neither start nor end with a
        stopword, but can start with a negation, as in "not good"
    stopwords : list of str or None
        Words to leave out, besides the built-in ones

    Attributes
    ----------
    rows : list of collections.Counter
        Times each term is used, per row
    labels : list
        Index label of each row
    lengths : numpy.ndarray
        Number of words per row, including stopwords
    """

    def __init__(self, texts: pd.Series, ngram: int = 1, stopwords: list = None):
        if isinstance(ngram, bool) or not isinstance(ngram, (int, np.integer)) or ngram < 1:
            raise ValueError("ngram must be a whole number of at least 1")
        stopwords = [stopwords] if isinstance(stopwords, str) else list(stopwords or [])
        extra = {word.lower().replace("’", "'") for word in stopwords}
        skip_last = ENGLISH | FILIPINO | NEGATIONS | extra
        skip_first = skip_last if ngram == 1 else skip_last - (NEGATIONS - extra)

        def is_skipped(word, skip):
            return word in skip or len(word) == 1 or word.isdigit()

        self.ngram, self.name = ngram, texts.name
        self.rows, self.labels, lengths = [], [], []
        present = texts.dropna()
        for label, text in zip(present.index, present.astype(str)):
            parts = split_phrases(text)
            length = sum(map(len, parts))
            if not length:
                continue
            terms = Counter(
                " ".join(part[i:i + ngram])
                for part in parts
                for i in range(len(part) - ngram + 1)
                if not is_skipped(part[i], skip_first) and not is_skipped(part[i + ngram - 1], skip_last)
            )
            for word in extra:  # A phrase can also be left out as a whole
                terms.pop(word, None)
            self.rows.append(terms)
            self.labels.append(label)
            lengths.append(length)
        self.lengths = np.array(lengths, dtype=float)
        if not self.rows:
            raise ValueError(f"There is nothing to show, '{self.name}' has no words")

    @property
    def unit(self) -> str:
        """What is counted, for labels."""
        return "word" if self.ngram == 1 else "phrase"

    def in_rows(self, chosen=None) -> Counter:
        """Count the rows that use each term, among all rows or the chosen positions."""
        rows = self.rows if chosen is None else [self.rows[i] for i in chosen]
        return Counter(term for row in rows for term in row)

    def uses(self) -> Counter:
        """Count how often each term is used in total."""
        total = Counter()
        for row in self.rows:
            total.update(row)
        return total

    def most_common(self, top_n: int = None) -> list:
        """List (term, number of rows), most common first, for terms in at least two rows."""
        common = sorted(
            ((term, count) for term, count in self.in_rows().items() if count > 1),
            key=lambda item: (-item[1], item[0]),
        )
        if not common:
            raise ValueError(
                f"There is nothing to show, no {self.unit} in '{self.name}' is used in more than one row"
            )
        return common[:top_n] if top_n else common

    def expected_rows(self, uses) -> np.ndarray:
        """Number of rows that would have a term if its uses were scattered at random."""
        share = self.lengths / self.lengths.sum()
        return np.array([(-np.expm1(-use * share)).sum() for use in uses])


def group_related(similarity: np.ndarray) -> list:
    """Order items so that similar ones are next to each other, by merging the closest groups."""
    groups = [[i] for i in range(len(similarity))]
    while len(groups) > 1:
        closeness = np.array([
            [similarity[np.ix_(a, b)].mean() if i < j else -1 for j, b in enumerate(groups)]
            for i, a in enumerate(groups)
        ])
        i, j = np.unravel_index(closeness.argmax(), closeness.shape)
        first, second = groups[i], groups[j]
        # Turn the groups so that their most similar ends meet
        options = [(a, b) for a in (first, first[::-1]) for b in (second, second[::-1])]
        a, b = max(options, key=lambda option: similarity[option[0][-1], option[1][0]])
        groups = [group for k, group in enumerate(groups) if k not in (i, j)] + [a + b]
    return groups[0]


def place_labels(x, y, labels, width: float = None, positions=("top center",), avoid_points: bool = False, radius=0) -> list:
    """
    Choose where each label fits next to its point, in pixels, without covering an earlier one.

    Parameters
    ----------
    x, y : array-like
        Points in pixels, from the bottom left
    labels : list of str
        One label per point
    width : float, optional
        Pixels available, for labels near the left and right edge
    positions : tuple of str, optional
        Plotly text positions to try, in order
    avoid_points : bool, optional
        Whether labels may not cover other points either
    radius : float or array-like, optional
        Size of each point, if they are more than dots

    Returns
    -------
    list of str or None
        The position of each label, or None if it does not fit
    """
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    radius = np.broadcast_to(np.asarray(radius, dtype=float), x.shape)
    boxes, chosen = [], []
    for center, middle, label, reach in zip(x, y, labels, radius * 1.25):  # Plotly keeps this distance
        size = len(label) * 7.5
        options = {
            "top center": (center - size / 2, center + size / 2, middle + reach + 5, middle + reach + 21),
            "bottom center": (center - size / 2, center + size / 2, middle - reach - 21, middle - reach - 5),
            "top left": (center - reach - 5 - size, center - reach - 5, middle + reach + 5, middle + reach + 21),
            "bottom right": (center + reach + 5, center + reach + 5 + size, middle - reach - 21, middle - reach - 5),
            "middle right": (center + reach + 7, center + reach + 7 + size, middle - 8, middle + 8),
            "middle left": (center - reach - 7 - size, center - reach - 7, middle - 8, middle + 8),
        }
        fitting = None
        for position in positions:
            left, right, bottom, top = options[position]
            if width is not None and (left < 0 or right > width):
                continue
            if any(right >= b[0] and left <= b[1] and top >= b[2] and bottom <= b[3] for b in boxes):
                continue
            if avoid_points and (
                (x + radius > left - 3) & (x - radius < right + 3) & (y + radius > bottom - 2) & (y - radius < top + 2)
            ).any():
                continue
            fitting = position
            boxes.append((left, right, bottom, top))
            break
        chosen.append(fitting)
    return chosen


def find_themes(similarity: np.ndarray, threshold: float) -> list:
    """Merge the most similar groups of items while their average similarity is above a threshold."""
    groups = [[i] for i in range(len(similarity))]
    between = np.array(similarity, dtype=float)
    np.fill_diagonal(between, -np.inf)
    while len(groups) > 1:
        i, j = sorted(np.unravel_index(between.argmax(), between.shape))
        if between[i, j] < threshold:
            break
        sizes = len(groups[i]), len(groups[j])
        merged = (between[i] * sizes[0] + between[j] * sizes[1]) / sum(sizes)
        between[i], between[:, i] = merged, merged
        between[i, i] = -np.inf
        between = np.delete(np.delete(between, j, axis=0), j, axis=1)
        groups[i] += groups.pop(j)
    return groups


# Width of characters relative to the font size, for a wide font such as Verdana
NARROW, WIDE = set("fijlrt.,:;'!|()[]- "), set("mwMW@%")

def text_width(text: str) -> float:
    """Estimate the width of a text relative to its font size."""
    return sum(
        0.42 if char in NARROW else 0.97 if char in WIDE else 0.72 if char.isupper() else 0.64
        for char in text
    )


def rounded_box(x0: float, x1: float, y0: float, y1: float) -> str:
    """Describe a box with round corners as an SVG path."""
    r = min((y1 - y0) / 2, (x1 - x0) / 2, 18)
    return (
        f"M{x0 + r:.1f},{y0:.1f} L{x1 - r:.1f},{y0:.1f} Q{x1:.1f},{y0:.1f} {x1:.1f},{y0 + r:.1f} "
        f"L{x1:.1f},{y1 - r:.1f} Q{x1:.1f},{y1:.1f} {x1 - r:.1f},{y1:.1f} "
        f"L{x0 + r:.1f},{y1:.1f} Q{x0:.1f},{y1:.1f} {x0:.1f},{y1 - r:.1f} "
        f"L{x0:.1f},{y0 + r:.1f} Q{x0:.1f},{y0:.1f} {x0 + r:.1f},{y0:.1f} Z"
    )


def _find_spot(width, height, placed: np.ndarray, aspect: float, pace: float = 1.6) -> tuple:
    """Walk outwards from the center until boxes of this size do not touch any placed box."""
    step = 0
    while True:
        angle = 0.35 * step
        radius = pace * angle
        x, y = radius * np.cos(angle) * aspect, radius * np.sin(angle)
        if not len(placed):
            return x, y
        # width and height can be arrays: offsets and sizes of a group of boxes
        left, right, bottom, top = x + width[0], x + width[1], y + height[0], y + height[1]
        touching = (
            (left[:, None] < placed[:, 1]) & (right[:, None] > placed[:, 0])
            & (bottom[:, None] < placed[:, 3]) & (top[:, None] > placed[:, 2])
        )
        if not touching.any():
            return x, y
        step += 1


def layout_islands(groups: list, labels: list, sizes, aspect: float, gap: float = 34) -> tuple:
    """
    Pack words into one island per group, and the islands next to each other.

    Parameters
    ----------
    groups : list of list of int
        Positions of the words of each island, the most important island and word first
    labels : list of str
        The words
    sizes : array-like
        Font size of each word, in pixels
    aspect : float
        Width of the available space relative to its height
    gap : float, optional
        Pixels between islands

    Returns
    -------
    tuple of numpy.ndarray
        Centers, as x and y per word, and boxes, as left, right, bottom and top per word
    """
    sizes = np.asarray(sizes, dtype=float)
    half_width = np.array([text_width(label) for label in labels]) * sizes / 2 + 3
    half_height = sizes * 0.62 + 1
    centers = np.zeros((len(labels), 2))

    def boxes(words):
        x, y = centers[words].T
        return np.column_stack([
            x - half_width[words], x + half_width[words], y - half_height[words], y + half_height[words]
        ])

    done = []
    for group in groups:
        for position, word in enumerate(group):
            w, h = half_width[[word]], half_height[[word]]
            centers[word] = _find_spot((-w, w), (-h, h), boxes(group[:position]), min(aspect, 1.6))
        own = boxes(group)
        centers[group] -= [(own[:, 0].min() + own[:, 1].max()) / 2, (own[:, 2].min() + own[:, 3].max()) / 2]
        own = boxes(group) + np.array([-gap, gap, -gap, gap])
        centers[group] += _find_spot((own[:, 0], own[:, 1]), (own[:, 2], own[:, 3]), boxes(done), aspect, pace=5)
        done = done + list(group)
    return centers, boxes(list(range(len(labels))))


def reduce_to_plane(vectors: np.ndarray) -> tuple:
    """Project vectors on their two main directions (PCA). Returns points and the share of variance kept."""
    centered = vectors - vectors.mean(axis=0)
    if len(centered) > centered.shape[1]:
        values, directions = np.linalg.eigh(centered.T @ centered)
        points = centered @ directions[:, [-1, -2]]
    else:
        values, directions = np.linalg.eigh(centered @ centered.T)
        points = directions[:, [-1, -2]] * np.sqrt(np.clip(values[[-1, -2]], 0, None))
    # The sign of a direction is arbitrary, so fix it to get the same picture every time
    largest = np.abs(points).argmax(axis=0)
    points = points * np.where(points[largest, [0, 1]] < 0, -1, 1)
    total = (centered ** 2).sum()
    return points, float((points ** 2).sum() / total) if total > 0 else 0.0
