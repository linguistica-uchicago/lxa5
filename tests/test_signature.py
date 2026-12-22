import ast
import os

import linguistica as lxa
from linguistica import signature
from linguistica.datasets import brown as corpus_path

data_dir = os.path.join(os.path.dirname(__file__), "data")


def test_stems_to_signatures():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = lxa_object.stems_to_signatures()

    expected_object_path = os.path.join(data_dir, "stems_to_signatures.txt")
    expected_object = ast.literal_eval(open(expected_object_path).read())
    assert test_object == expected_object


def test_stems_to_words():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = lxa_object.stems_to_words()

    expected_object_path = os.path.join(data_dir, "stems_to_words.txt")
    expected_object = ast.literal_eval(open(expected_object_path).read())
    assert test_object == expected_object


def test_signatures_to_stems():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = lxa_object.signatures_to_stems()

    expected_object_path = os.path.join(data_dir, "signatures_to_stems.txt")
    expected_object = ast.literal_eval(open(expected_object_path).read())
    assert test_object == expected_object


def test_words_to_signatures():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = lxa_object.words_to_signatures()

    expected_object_path = os.path.join(data_dir, "words_to_signatures.txt")
    expected_object = ast.literal_eval(open(expected_object_path).read())
    assert test_object == expected_object


def test_signatures_to_words():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = lxa_object.signatures_to_words()

    expected_object_path = os.path.join(data_dir, "signatures_to_words.txt")
    expected_object = ast.literal_eval(open(expected_object_path).read())
    assert test_object == expected_object


def test_words_to_sigtransforms():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = lxa_object.words_to_sigtransforms()

    expected_object_path = os.path.join(data_dir, "words_to_sigtransforms.txt")
    expected_object = ast.literal_eval(open(expected_object_path).read())
    assert test_object == expected_object


def test_affixes_to_signatures():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = lxa_object.affixes_to_signatures()

    expected_object_path = os.path.join(data_dir, "affixes_to_signatures.txt")
    expected_object = ast.literal_eval(open(expected_object_path).read())
    assert test_object == expected_object


def test_signatures():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = set(lxa_object.signatures())

    expected_object_path = os.path.join(data_dir, "signatures_to_words.txt")
    expected_object = set(ast.literal_eval(open(expected_object_path).read()).keys())
    assert test_object == expected_object


def test_words_in_signatures():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = set(lxa_object.words_in_signatures())

    expected_object_path = os.path.join(data_dir, "words_to_signatures.txt")
    expected_object = set(ast.literal_eval(open(expected_object_path).read()).keys())
    assert test_object == expected_object


def test_affixes():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = set(lxa_object.affixes())

    expected_object_path = os.path.join(data_dir, "affixes_to_signatures.txt")
    expected_object = set(ast.literal_eval(open(expected_object_path).read()).keys())
    assert test_object == expected_object


def test_stems():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = set(lxa_object.stems())

    expected_object_path = os.path.join(data_dir, "stems_to_words.txt")
    expected_object = set(ast.literal_eval(open(expected_object_path).read()).keys())
    assert test_object == expected_object


def test_make_words_to_sigtransforms_suffixing():
    noun, verb, possessive = ("'s", "NULL", "s"), ("e", "ed", "ing"), ("'", "NULL")
    stems_to_words = {
        "dog": {"dog", "dog's", "dogs"},
        "bak": {"bake", "baked", "baking"},
        "dogs": {"dogs", "dogs'"},
        "cat": {"cat", "cats"},  # not in any signature
    }
    stems_to_signatures = {"dog": {noun}, "bak": {verb}, "dogs": {possessive}}

    assert signature.make_words_to_sigtransforms(
        stems_to_words, stems_to_signatures, 1
    ) == {
        "dog": {(noun, "NULL")},
        "dog's": {(noun, "'s")},
        "dogs": {(noun, "s"), (possessive, "NULL")},
        "dogs'": {(possessive, "'")},
        "bake": {(verb, "e")},
        "baked": {(verb, "ed")},
        "baking": {(verb, "ing")},
    }


def test_make_words_to_sigtransforms_prefixing():
    sig = ("NULL", "re", "un")
    assert signature.make_words_to_sigtransforms(
        {"do": {"do", "redo", "undo"}}, {"do": {sig}}, 0
    ) == {"do": {(sig, "NULL")}, "redo": {(sig, "re")}, "undo": {(sig, "un")}}


def test_words_to_sigtransforms_consistent_with_signatures():
    # Removing the affix from a word must leave a stem of that signature.
    for suffixing in (1, 0):
        lxa_object = lxa.read_corpus(
            corpus_path, max_word_tokens=50000, suffixing=suffixing
        )
        signatures_to_stems = lxa_object.signatures_to_stems()
        words_to_signatures = lxa_object.words_to_signatures()
        words_to_sigtransforms = lxa_object.words_to_sigtransforms()

        assert set(words_to_sigtransforms) == set(words_to_signatures)
        for word, sigtransforms in words_to_sigtransforms.items():
            assert {sig for sig, _ in sigtransforms} == words_to_signatures[word]
            for sig, affix in sigtransforms:
                affix = "" if affix == "NULL" else affix
                if suffixing:
                    assert word.endswith(affix)
                    stem = word[: len(word) - len(affix)]
                else:
                    assert word.startswith(affix)
                    stem = word[len(affix) :]
                assert stem in signatures_to_stems[sig]
