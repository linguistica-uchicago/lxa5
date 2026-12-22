Change log
==========

v5.4.1 (2026-12-22)
-------------------

* **Bug fixes.**

  * Fixed incorrect results from `broken_words_left_to_right` and `successors`.
    `broken_words_right_to_left` and `predecessors` were not affected.
  * Fixed incorrect affixes from `words_to_sigtransforms`, which often gave
    `NULL` for words with an overt affix. The signatures themselves were correct.
  * Fixed `words_to_neighbors` and `neighbor_graph` for small corpora. Some words
    were missing, which also made `output_all_results` and the CLI crash with a
    `KeyError`, or had arbitrary neighbors, and very small corpora raised an
    error. Neighbors are now only chosen among words that are connected, directly
    or through other words, by shared contexts. Words that share no contexts with
    any other word have an empty list of neighbors, and are not in the graph.
  * The parameter `n_eigenvectors` now has an effect above 6.
    Eigenvectors are also computed with a more reliable method,
    which is slower if `max_word_types` is set to several thousand or more.
    For small corpora, the number of eigenvectors used can differ from `n_eigenvectors`.
  * Parameter values must now be whole numbers. A value such as `1e6` is converted
    to an integer, and one such as `2.5` raises a `ValueError`.
  * `max_word_tokens` is now an exact limit. Previously, reading only stopped at
    the end of a line, so that `read_corpus` could go over the limit and
    `from_corpus` ignored it altogether.
  * `from_corpus` no longer counts word bigrams and trigrams across line breaks,
    consistent with `read_corpus`.
  * `read_wordlist` now sums the counts of a word listed more than once
    (including words that differ only in case, with the default `keep_case=0`)
    instead of using only the last count.
  * `words_to_phones` no longer returns `None` for a wordlist file when called
    before other methods.
  * Fixed the output files from `output_all_results` and the CLI, in which every
    table row was printed multiple times, once for each column.
  * `output_all_results` and the CLI now write stems sorted by word count to
    `stems_to_words_by_count.txt`. Previously, this table was overwritten by the
    alphabetical one in `stems_to_words.txt`.
  * Fixed a crash in the GUI when clicking a signature to show its stems.

v5.4.0 (2026-12-22)
-------------------

* **Python support.** Added support for Python 3.15.

* **Bug fixes.**

  * `from_wordlist` no longer raises a `ValueError` when given a dict of words
    to counts with the default `keep_case=0`. Counts of words that differ only
    in case are now summed, as intended.
  * The GUI now runs the ngram module at the "Extracting word ngrams..." step,
    where it previously ran the phonology module twice.

* **Documentation.** Refreshed the pinned dependencies for the Read the Docs
  build, and documented the mypy type check in `CONTRIBUTING.md`.

v5.3.0 (2026-06-09)
-------------------

This release is a top-to-bottom modernization of the codebase, which had been
untouched since 2018.

* **Python support.** Dropped Python 2 entirely (and Python 3.4–3.11); the
  package now targets **Python 3.12–3.14**. Removed all Python 2 compatibility
  baggage (`six`, `from __future__` imports, `io.open`/`FileNotFoundError`
  shims, encoding declarations, old-style `super()` calls).

* **Packaging.** Consolidated to a single PEP 621 **`pyproject.toml`**
  (setuptools backend), replacing `setup.py`/`setup.cfg`, the
  `requirements.txt`/`dev-requirements.txt` files, and the `VERSION`/`release.py`
  version plumbing. The version is now resolved at runtime via
  `importlib.metadata`. Tooling lives in `dev`, `docs`, and `gui` extras.

* **Project layout.** Moved to a `src/linguistica/` layout with a top-level
  `tests/` directory.

* **Formatting, linting & CI.** Adopted **black** and **flake8** (88-column,
  black-compatible). Replaced Travis with **GitHub Actions** (lint, test matrix
  across Python 3.12/3.13/3.14, headless GUI smoke test, and build).

* **Type annotations.** Added PEP 484 type annotations across the non-GUI
  library modules, shipped a `py.typed` marker, and added a **mypy** type-check
  gate to the CI `lint` job.

* **API.** `read_corpus`, `read_wordlist`, and the `Lexicon` constructor now
  accept any `os.PathLike` (e.g. a `pathlib.Path`) for the input file path, not
  just a `str`; `Lexicon.output_all_results` likewise accepts a `PathLike`
  output directory.

* **GUI.** The PyQt5 GUI now runs on Python 3.14 via wheels, with
  `PyQtWebEngine` for the manifold view and the SIP build hassle gone. Added
  menu options to load the shipped datasets directly, and a parameter dialog
  that can save-and-rerun or cancel.

* **Manifold visualization.** Upgraded the bundled d3 from v3.5.6 (2015) to
  **v7.9.0**, rewriting the force-directed graph against the modern
  `d3.forceSimulation`/`d3.zoom`/`d3.drag` APIs and fixing the zoom/drag
  conflicts and layout stutter.

* **Documentation.** Migrated to a standard Sphinx `Makefile` build (no more
  committing built HTML), with sources hosted on **Read the Docs**. Switched the
  README to Markdown and added a `CONTRIBUTING.md`.

* **Bug fixes.** Fixed a manifold determinism/stability issue (pinned ARPACK
  start vector and real-valued eigenvectors), an internal lexicon state bug, and
  a case where word n-grams and word manifolds were computed for wordlist (not
  corpus) input.

v5.2.1 (2018-10-12)
-------------------

* Relax dependency requirements by removing the upper version number bounds.

v5.2.0 (2017-04-09)
-------------------

* Cross compatibility for both Python 2 and 3.
  Linguistica 5 works on Python 2.7, 3.4, 3.5, and 3.6.
  (The GUI works on Python 3 only.)
  
* Travis CI was greatly simplified.

* Minor stylistic fixes.
  `flake8` checks for code quality (and is part of Travis CI).

v5.1.1 (2017-03-05)
-------------------

* Switch from the removed `QtWebKitWidgets` to `QtWebEngineWidgets` in the GUI
  code. (`QtWebKitWidgets` was deprecated in Qt 5.5 and removed in Qt 5.6.)
  
* `linguistica` is now a terminal command for launching the command line
  interface or the graphical user interface.

v5.1.0 (2016-12-16)
-------------------

* The major modules now available:
  - `lexicon`
  - `ngram`
  - `signature`
  - `manifold`
  - `trie`
  - `phon`

* Include graphical user interface (GUI) and command line interface (CLI)
