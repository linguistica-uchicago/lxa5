# Expected results for the tests

Each `.txt` file here holds the expected result of the `Lexicon` method of the
same name, e.g., `stems_to_words.txt` for `stems_to_words()`. The input is the
first 50,000 word tokens of the bundled Brown corpus, with all other parameters
at their default values.

## TXT instead of JSON

The files contain Python literals, as written by `pprint`. JSON cannot represent
most of these results, because it has no sets or tuples, and its keys must be
strings. For example, `phone_bigram_counter.txt` has tuples as keys:

```python
{('#', '$'): 107,
 ('#', '&'): 8,
 ...
```

The tests load the files with `ast.literal_eval()`, which gives back the original
Python objects for a direct comparison.

## Updating the files

Do this only if a change in results is intended. Run the following from the root
of the repository. It rewrites only the files whose results have changed:

```python
import ast
from pathlib import Path
from pprint import pformat

import linguistica as lxa
from linguistica.datasets import brown

lexicon = lxa.read_corpus(brown, max_word_tokens=50000)

for path in sorted(Path("tests/data").glob("*.txt")):
    result = getattr(lexicon, path.stem)()
    if result != ast.literal_eval(path.read_text(encoding="utf-8")):
        path.write_text(pformat(result) + "\n", encoding="utf-8")
        print("updated", path)
```

Check the diff before committing. The items of a set may appear in a different
order, which makes no difference to the tests.

`words_to_neighbors.txt` may be rewritten even if nothing relevant has changed,
because the order of (nearly) equally close neighbors can vary across platforms
and library versions. For the same reason, the tests that use this file only
check that the results are similar.
