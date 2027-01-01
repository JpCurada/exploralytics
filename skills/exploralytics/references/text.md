# Text

Made by `docs/make_ai_files.py`. Do not edit.

These charts take a column with one text per row, such as reviews or survey answers.

Your text needs no cleaning first:

- **Common words are left out**, in English and Filipino, and in Taglish and chat spellings. The lists were
  [checked against NLTK and stopwords-iso](https://github.com/JpCurada/exploralytics/blob/main/src/exploralytics/visualize/_stopwords.py).
  Leave out more with `stopwords=['word', 'two words']`.
- **Numbers, links and mentions** are left out too.
- **Rows are counted, not uses**, so one person who repeats a word does not decide the result.

"Deliver" and "delivery" are counted apart. The charts work best for languages written in the Latin
alphabet, with spaces between words.

In the examples, `reviews` has one text per row, `viz` is a `Visualizer`.

## plot_top_words: top words

Shows the share of rows that use each word. `ngram=2` counts phrases of two words.

**Data:** One text per row.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot, one text per row
- `text_col` (str, required): Column name with the text
- `title` (str, default `None`): Main title of plot
- `subtitle` (str, default `None`): Subtitle shown below main title. If None, tells how many rows have text
- `footer` (str, default `None`): Text to show at bottom of plot
- `ngram` (int, default `1`): Number of words per phrase. Phrases are words that stand next to each other in the text, and neither start nor end with a common word
- `top_n` (int, default `20`): Number of bars to show. If None, shows all
- `stopwords` (list of str, default `None`): More words or phrases to leave out

```python
fig = viz.plot_top_words(reviews, text_col='review', top_n=15, title='What do customers mention?')
```

## plot_word_comparison: word comparison

Shows the words that one group uses more than another, without differences that are likely to be chance.
With more than two groups, choose two, such as `groups=(1, 5)`. Compare texts of similar length, because
longer ones use more of most words.

**Data:** One text per row, and the group it belongs to.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot, one text per row
- `text_col` (str, required): Column name with the text
- `group_col` (str, required): Column name with the groups
- `title` (str, default `None`): Main title of plot
- `subtitle` (str, default `None`): Subtitle shown below main title
- `footer` (str, default `None`): Text to show at bottom of plot
- `groups` (tuple, default `None`): The two groups to compare. Needed if group_col has more than two
- `ngram` (int, default `1`): Number of words per phrase
- `top_n` (int, default `10`): Most words to show per group
- `stopwords` (list of str, default `None`): More words or phrases to leave out

```python
fig = viz.plot_word_comparison(
    reviews, text_col='review', group_col='verdict', top_n=7, title='What do happy and unhappy customers mention?',
)
```

## plot_word_pairs: word pairs

Shows which common words are used in the same rows. Related words are next to each other, so themes
appear as blocks.

**Data:** One text per row.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot, one text per row
- `text_col` (str, required): Column name with the text
- `title` (str, default `'Which words are used together?'`): Main title of plot
- `subtitle` (str, default `None`): Subtitle shown below main title
- `footer` (str, default `None`): Text to show at bottom of plot
- `top_n` (int, default `20`): Number of words to show
- `stopwords` (list of str, default `None`): More words to leave out
- `colorscale` (str or list, default `'Blues'`): Colorscale of the cells, which should run from light to dark

```python
fig = viz.plot_word_pairs(reviews, text_col='review', top_n=15, title='What gets mentioned together?')
```

## plot_word_spread: word spread

Tells words that many rows use from words that a few rows repeat. Most useful for longer texts, such as
speeches or articles.

**Data:** One text per row.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot, one text per row
- `text_col` (str, required): Column name with the text
- `title` (str, default `None`): Main title of plot
- `subtitle` (str, default `None`): Subtitle shown below main title
- `footer` (str, default `None`): Text to show at bottom of plot
- `ngram` (int, default `1`): Number of words per phrase
- `top_n` (int, default `300`): Number of words to show, the most used ones
- `min_uses` (int, default `5`): Fewest uses a word needs to be shown
- `stopwords` (list of str, default `None`): More words or phrases to leave out

```python
fig = viz.plot_word_spread(reviews, text_col='review', title='Which words do only a few customers repeat?')
```

## plot_word_cloud: word cloud

Draws words as a map. Bigger words are in more rows, and words that are often used together share an
island and a color. Use it for a first impression, and Top words to compare exact values.

**Data:** One text per row.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot, one text per row
- `text_col` (str, required): Column name with the text
- `title` (str, default `'What do people talk about?'`): Main title of plot
- `subtitle` (str, default `'Bigger words are in more rows. Words on the same island are used together'`): Subtitle shown below main title
- `footer` (str, default `None`): Text to show at bottom of plot
- `top_n` (int, default `60`): Number of words to show
- `stopwords` (list of str, default `None`): More words to leave out

```python
fig = viz.plot_word_cloud(reviews, text_col='review', title='What do customers talk about?')
```

## plot_embeddings: embeddings

Puts similar rows close together, from vectors that you bring. With the vectors of a language model, this
finds texts with the same meaning in different words. This needs `pip install sentence-transformers`:

```python
from sentence_transformers import SentenceTransformer

vectors = SentenceTransformer('all-MiniLM-L6-v2').encode(reviews['review'].tolist())
viz.plot_embeddings(reviews, vectors, text_col='review', color_col='category')
```

The example below needs no model. Its vectors only tell which words a review has:

`method='pca'` is the default. It keeps the overall picture and tells how much of the differences it
shows. `method='tsne'` separates groups more clearly, but the distance between groups then means little.
Vectors with two values, such as the output of UMAP, are used as they are.

**Data:** One row per item, and one vector per row in the same order.

**Parameters:**

- `df` (pandas.DataFrame, required): Data to plot, one row per vector
- `vectors` (array-like or str, required): Vectors in the order of the rows, or the name of a column that holds them. Vectors with two values are used as the position
- `text_col` (str, default `None`): Column name with text for the labels and the hover text
- `color_col` (str, default `None`): Column name for the color. Numbers with more than 10 different values get a continuous scale
- `title` (str, default `'What is similar to what?'`): Main title of plot
- `subtitle` (str, default `None`): Subtitle shown below main title. If None, explains how to read the distances
- `footer` (str, default `None`): Text to show at bottom of plot
- `method` (str, default `'pca'`): How to bring the vectors down to two dimensions. "pca" (default) keeps the overall picture. "tsne" separates groups more clearly, but the distance between groups means little, and it needs scikit-learn
- `max_labels` (int, default `30`): Most labels to show. Labels that would overlap are left out

```python
sample = reviews.sample(250, random_state=1)
vectors = sample['review'].str.lower().str.get_dummies(sep=' ')
fig = viz.plot_embeddings(
    sample, vectors, text_col='review', color_col='verdict', max_labels=8, title='Which reviews are alike?',
)
```
