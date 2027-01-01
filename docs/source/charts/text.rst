Text
====

These charts take a column with one text per row, such as reviews or survey answers. The examples use
the :ref:`reviews <sample-reviews>` data.

Your text needs no cleaning first:

- **Common words are left out**, in English and Filipino, and in Taglish and chat spellings. The lists were
  `checked against NLTK and stopwords-iso <https://github.com/JpCurada/exploralytics/blob/main/src/exploralytics/visualize/_stopwords.py>`_.
  Leave out more with ``stopwords=['word', 'two words']``.
- **Numbers, links and mentions** are left out too.
- **Rows are counted, not uses**, so one person who repeats a word does not decide the result.

"Deliver" and "delivery" are counted apart. The charts work best for languages written in the Latin
alphabet, with spaces between words.

Top words
---------

Shows the share of rows that use each word. ``ngram=2`` counts phrases of two words.

.. chart:: top_words
   :data: One text per row.

Word comparison
---------------

Shows the words that one group uses more than another, without differences that are likely to be chance.
With more than two groups, choose two, such as ``groups=(1, 5)``. Compare texts of similar length, because
longer ones use more of most words.

.. chart:: word_comparison
   :data: One text per row, and the group it belongs to.

Word pairs
----------

Shows which common words are used in the same rows. Related words are next to each other, so themes
appear as blocks.

.. chart:: word_pairs
   :data: One text per row.

Word spread
-----------

Tells words that many rows use from words that a few rows repeat. Most useful for longer texts, such as
speeches or articles.

.. chart:: word_spread
   :data: One text per row.

Word cloud
----------

Draws words as a map. Bigger words are in more rows, and words that are often used together share an
island and a color. Use it for a first impression, and `Top words`_ to compare exact values.

.. chart:: word_cloud
   :data: One text per row.

Embeddings
----------

Puts similar rows close together, from vectors that you bring. With the vectors of a language model, this
finds texts with the same meaning in different words. This needs ``pip install sentence-transformers``:

.. code-block:: python

   from sentence_transformers import SentenceTransformer

   vectors = SentenceTransformer('all-MiniLM-L6-v2').encode(reviews['review'].tolist())
   viz.plot_embeddings(reviews, vectors, text_col='review', color_col='category')

The example below needs no model. Its vectors only tell which words a review has:

.. chart:: embeddings
   :data: One row per item, and one vector per row in the same order.

``method='pca'`` is the default. It keeps the overall picture and tells how much of the differences it
shows. ``method='tsne'`` separates groups more clearly, but the distance between groups then means little.
Vectors with two values, such as the output of UMAP, are used as they are.
