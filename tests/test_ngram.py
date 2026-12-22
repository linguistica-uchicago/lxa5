import ast
import os

import linguistica as lxa
from linguistica.datasets import brown as corpus_path
from linguistica.datasets import cmudict as wordlist_path

data_dir = os.path.join(os.path.dirname(__file__), "data")


def test_wordlist_from_corpus_file():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = lxa_object.wordlist()

    expected_object_path = os.path.join(data_dir, "wordlist.txt")
    expected_object = ast.literal_eval(open(expected_object_path).read())
    assert test_object == expected_object


def test_wordlist_from_wordlist_file():
    lxa_object = lxa.read_wordlist(wordlist_path)
    test_object = lxa_object.wordlist()

    assert isinstance(test_object, list)  # TODO: not actually testing contents...


def test_word_unigram_counter():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = lxa_object.word_unigram_counter()

    expected_object_path = os.path.join(data_dir, "word_unigram_counter.txt")
    expected_object = ast.literal_eval(open(expected_object_path).read())
    assert test_object == expected_object


def test_word_bigram_counter():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = lxa_object.word_bigram_counter()

    expected_object_path = os.path.join(data_dir, "word_bigram_counter.txt")
    expected_object = ast.literal_eval(open(expected_object_path).read())
    assert test_object == expected_object


def test_word_trigram_counter():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = lxa_object.word_trigram_counter()

    expected_object_path = os.path.join(data_dir, "word_trigram_counter.txt")
    expected_object = ast.literal_eval(open(expected_object_path).read())
    assert test_object == expected_object


def test_max_word_tokens_is_exact():
    for max_word_tokens in (1, 50000):
        lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=max_word_tokens)
        assert lxa_object.number_of_word_tokens() == max_word_tokens


def test_max_word_tokens_from_corpus():
    text = "the cat sat on the mat"
    for corpus_object in (text, text.split()):
        lxa_object = lxa.from_corpus(corpus_object, max_word_tokens=4)
        assert lxa_object.word_unigram_counter() == {
            "the": 1,
            "cat": 1,
            "sat": 1,
            "on": 1,
        }
        assert ("on", "the") not in lxa_object.word_bigram_counter()
        assert ("sat", "on", "the") not in lxa_object.word_trigram_counter()


def test_max_word_tokens_larger_than_corpus():
    assert lxa.from_corpus("a b c", max_word_tokens=9).number_of_word_tokens() == 3


def test_from_corpus_list_items_with_line_breaks():
    # The items are word tokens, e.g. from readlines() for a file with one word
    # token per line. Line breaks within them are not meaningful.
    lxa_object = lxa.from_corpus(["the\n", "cat\n", "sat\n"])
    assert lxa_object.word_bigram_counter() == {("the", "cat"): 1, ("cat", "sat"): 1}


def test_from_corpus_same_as_read_corpus(tmp_path):
    # ngrams do not cross line breaks, regardless of the kind of line break.
    corpus = "The cat sat.\nOn the mat,\r\nthe dog\tran\n\nto the cat"
    corpus_file = tmp_path / "corpus.txt"
    corpus_file.write_bytes(corpus.encode("utf8"))
    from_file = lxa.read_corpus(corpus_file)
    from_object = lxa.from_corpus(corpus)

    assert (".", "on") not in from_object.word_bigram_counter()
    assert ("dog", "ran") in from_object.word_bigram_counter()
    assert from_object.word_unigram_counter() == from_file.word_unigram_counter()
    assert from_object.word_bigram_counter() == from_file.word_bigram_counter()
    assert from_object.word_trigram_counter() == from_file.word_trigram_counter()
