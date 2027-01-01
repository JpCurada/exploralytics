# Changelog
All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- `plot_bubble_map` shows a legend of circle sizes when `size_col` is given
- A skill that teaches coding agents, such as Claude Code and Codex, to use the charts: `npx skills add JpCurada/exploralytics`. The documentation has an [`llms.txt`](https://exploralytics.readthedocs.io/llms.txt) for other assistants
- `help(exploralytics)` tells which chart answers which question, and how to shape the data

### Fixed
- Labels of `plot_word_spread()` no longer cover other points or the line, and more words have room for one
- The documentation of `plot_histograms()`, `plot_correlation_map()` and `plot_correlation_with_target()` says which data raises an error

## [1.5.0] - 2027-01-01

### Added
- `plot_landscape_map()` for a map seen from the side, where every place rises with its value
- `plot_region_map()` for a flat map with places colored by their value
- `plot_bubble_map()` for circles at a latitude and longitude, such as stores
- The maps take the GeoJSON of any country, and need no new dependency. Names that are not on the map are listed with the closest match

## [1.4.0] - 2027-01-01

### Added
- `top_n` for `plot_dumbbell()` and `plot_tornado()`: keep only the categories that changed the most, or the drivers with the biggest swing. Thanks to [@SaltGardenia](https://github.com/SaltGardenia), [#8](https://github.com/JpCurada/exploralytics/pull/8)
- `positive_color` and `negative_color` for `plot_correlation_with_target()`. Thanks to [@mingqian-lab](https://github.com/mingqian-lab), [#9](https://github.com/JpCurada/exploralytics/pull/9)

### Changed
- New documentation site: charts are grouped by the question they answer, and every example shows its chart, the data it needs and all parameters. Charts can be made interactive

## [1.3.0] - 2027-01-01

### Added
- `plot_top_words()`, `plot_word_comparison()`, `plot_word_pairs()` and `plot_word_spread()` for columns with text, such as reviews. They leave out common English and Filipino words
- `plot_word_cloud()`, which puts words that are used together on the same island
- `plot_embeddings()` for a map of embedding vectors, with PCA or t-SNE. Only t-SNE needs scikit-learn
- `explore()` shows the top words of text columns, which it skipped before

### Fixed
- `plot_tornado` no longer draws drivers more than once when the index of the data has repeated labels, such as after `pd.concat`

## [1.2.0] - 2027-01-01

### Added
- `explore()` chooses the charts that suit a dataframe. It returns a dictionary of figures, which `write_html()` saves as one page
- `plot_missing_values()` for the share of missing values per column

### Changed
- A column that does not exist is now named in the error, with the closest match and the available columns. It is still a `KeyError`
- Data without anything to show now raises a clear `ValueError`. Some plots returned an empty figure before
- `plot_histograms(specific_cols=...)` also accepts a single column name

### Fixed
- `plot_correlation_map` colors now always run from -1 to 1. Weak correlations could look like negative ones before, and colors could not be compared between charts
- A word in a footer that is longer than the line, such as a web address, is split instead of running off the figure. Links stay links on every line. Thanks to [@SaltGardenia](https://github.com/SaltGardenia) for this fix, [#7](https://github.com/JpCurada/exploralytics/pull/7)

### Removed
- The `plotly-express` dependency. Plotly itself includes `plotly.express`

## [1.1.0] - 2027-01-01

### Added
- New visualization methods: `plot_split_violin()`, `plot_raincloud()`, `plot_waffle()`, `plot_sunburst()`, `plot_treemap_bar()`, `plot_stream()`, `plot_heatmap_with_totals()`, `plot_scatter_density()`, `plot_dumbbell()` and `plot_tornado()`
- `font_family` parameter for `add_footer()`
- Test suite for all plots

### Changed
- The minimum Plotly version is now 5.23.0. Earlier versions were allowed but crashed
- `plot_correlation_map` and `plot_correlation_with_target` skip columns that are not numerical

### Fixed
- `footer` no longer raises a `TypeError` in every plot method
- `plot_histograms(specific_cols=...)` and the correlation plots accept every numerical type, such as `int32`
- `plot_correlation_map` works with current versions of Plotly, which removed the function it used. Cell values are now part of the heatmap instead of layout annotations
- `highlight_low_n=(0, color)` no longer breaks the bar colors
- `texts_font_style` applies to all text, including titles, legends and value labels
- `plot_dot` and `plot_correlation_with_target` no longer cut off value labels at the edge of the plot
- The demo in `main.py` and several documentation examples called methods that do not exist
- Footers now wrap to the width of the figure, and sit inside it instead of below its visible area. `add_footer()` takes `y_offset=None` by default and widens the bottom margin

## [1.0.1] - 2025-01-10

### Changed
- Reorganized package structure to use src layout
- Updated package dependencies
- Improved import structure
- Added ReadTheDocs documentation support

### Fixed
- Fixed package installation issues
- Corrected module imports
- Improved package discoverability

## [1.0.0] - 2025-01-09

### Added
- New visualization methods:
  - `plot_correlation_map()` for creating correlation matrix heatmaps
  - `plot_correlation_with_target()` for analyzing feature correlations with a target variable
  - `plot_dot()` for creating dot plots with connecting lines
  - `plot_hbar()` for creating horizontal bar charts with highlighting options
- Customizable highlighting options for top and bottom values
- Support for reference lines and statistics (mean, median)
- Enhanced hover information with detailed tooltips
- Flexible styling options including font customization
- Footer support for all plot types

### Changed
- Migrated from setup.py to pyproject.toml
- Added GitHub Actions for automated deployment
- Updated minimum Python requirement to 3.9
- Improved plot styling and configuration options
- Enhanced documentation and examples

### Fixed
- Improved handling of missing values in correlation plots
- Better handling of categorical data in histograms
- Enhanced axis formatting and label positioning

## [0.1.0] - 2024
- Initial release with basic plotting functionality
- Basic histogram and correlation plotting
- Simple customization options

[1.5.0]: https://github.com/jpcurada/exploralytics/releases/tag/v1.5.0
[1.4.0]: https://github.com/jpcurada/exploralytics/releases/tag/v1.4.0
[1.3.0]: https://github.com/jpcurada/exploralytics/releases/tag/v1.3.0
[1.2.0]: https://github.com/jpcurada/exploralytics/releases/tag/v1.2.0
[1.1.0]: https://github.com/jpcurada/exploralytics/releases/tag/v1.1.0
[1.0.1]: https://github.com/jpcurada/exploralytics/releases/tag/v1.0.1
[1.0.0]: https://github.com/jpcurada/exploralytics/releases/tag/v1.0.0
[0.1.0]: https://github.com/jpcurada/exploralytics/releases/tag/v0.1.0