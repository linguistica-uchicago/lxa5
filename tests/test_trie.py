import ast
import os

import linguistica as lxa
from linguistica import trie
from linguistica.datasets import brown as corpus_path

data_dir = os.path.join(os.path.dirname(__file__), "data")


def test_broken_words_left_to_right():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = lxa_object.broken_words_left_to_right()

    expected_object_path = os.path.join(data_dir, "broken_words_left_to_right.txt")
    expected_object = ast.literal_eval(open(expected_object_path).read())
    assert test_object == expected_object


def test_broken_words_right_to_left():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = lxa_object.broken_words_right_to_left()

    expected_object_path = os.path.join(data_dir, "broken_words_right_to_left.txt")
    expected_object = ast.literal_eval(open(expected_object_path).read())
    assert test_object == expected_object


def test_successors():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = lxa_object.successors()

    expected_object_path = os.path.join(data_dir, "successors.txt")
    expected_object = ast.literal_eval(open(expected_object_path).read())
    assert test_object == expected_object


def test_predecessors():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = lxa_object.predecessors()

    expected_object_path = os.path.join(data_dir, "predecessors.txt")
    expected_object = ast.literal_eval(open(expected_object_path).read())
    assert test_object == expected_object


def test_run_with_unsorted_wordlist():
    # The input is deliberately not in alphabetical order: Lexicon passes in a
    # wordlist sorted by word frequency.
    wordlist = ["walking", "the", "walk", "government", "walked", "govern"]
    left_to_right, right_to_left, successors, predecessors = trie.run(wordlist)

    assert left_to_right == {
        "walking": ["walk", "ing"],
        "the": ["the"],
        "walk": ["walk"],
        "government": ["govern", "ment"],
        "walked": ["walk", "ed"],
        "govern": ["govern"],
    }
    assert successors == {
        "walk": {"NULL", "ing", "ed"},
        "walking": {"NULL"},
        "walked": {"NULL"},
        "the": {"NULL"},
        "govern": {"NULL", "ment"},
        "government": {"NULL"},
    }

    # No two of these words share a final string of at least 4 letters.
    assert right_to_left == {word: [word] for word in wordlist}
    assert predecessors == {word: {"NULL"} for word in wordlist}


def test_run_does_not_depend_on_word_order():
    wordlist = ["walking", "the", "walk", "government", "walked", "govern"]
    expected = trie.run(sorted(wordlist))
    assert trie.run(wordlist) == expected
    assert trie.run(wordlist[::-1]) == expected
