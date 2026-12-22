import os
from pathlib import Path

import pytest

import linguistica as lxa
from linguistica import Lexicon, read_corpus, read_wordlist, from_corpus, from_wordlist
from linguistica.datasets import brown as corpus_path
from linguistica.datasets import cmudict as wordlist_path

data_dir = os.path.join(os.path.dirname(__file__), "data")


def test_file_path_type_error():
    with pytest.raises(TypeError):
        read_corpus(123)


def test_read_corpus_pathlike():
    assert isinstance(read_corpus(Path(corpus_path)), Lexicon)


def test_read_wordlist_pathlike():
    assert isinstance(read_wordlist(Path(wordlist_path)), Lexicon)


def test_unfound_parameter_error():
    with pytest.raises(KeyError):
        read_corpus(corpus_path, non_existing_parameter=3)


def test_unfound_file_error():
    with pytest.raises(FileNotFoundError):
        read_corpus("foo")


def test_read_wordlist():
    assert isinstance(read_wordlist(wordlist_path), Lexicon)


def test_from_corpus():
    corpus_str = open(corpus_path, encoding="utf8").read()
    assert isinstance(from_corpus(corpus_str), Lexicon)


def test_from_wordlist():
    wordlist = open(wordlist_path, encoding="utf8").readlines()
    assert isinstance(from_wordlist(wordlist), Lexicon)


def test_from_wordlist_dict_merges_case():
    lxa_object = from_wordlist({"walk": 3, "Walk": 4, "jumps": 5})
    assert lxa_object.word_unigram_counter() == {"walk": 7, "jumps": 5}
    assert lxa_object.wordlist() == ["walk", "jumps"]


def test_from_wordlist_dict_keep_case():
    lxa_object = from_wordlist({"walk": 3, "Walk": 4, "jumps": 5}, keep_case=1)
    assert lxa_object.word_unigram_counter() == {"walk": 3, "Walk": 4, "jumps": 5}
    assert lxa_object.wordlist() == ["jumps", "Walk", "walk"]


def test_read_wordlist_repeated_words(tmp_path):
    wordlist_file = tmp_path / "wordlist.txt"
    wordlist_file.write_text("Walk 3 W AO1 K\nwalk 4 W AO1 K\njump\n")

    lxa_object = read_wordlist(wordlist_file)
    assert lxa_object.word_unigram_counter() == {"walk": 7, "jump": 1}
    assert lxa_object.wordlist() == ["walk", "jump"]

    lxa_object = read_wordlist(wordlist_file, keep_case=1)
    assert lxa_object.word_unigram_counter() == {"Walk": 3, "walk": 4, "jump": 1}


def test_read_wordlist_repeated_words_phones(tmp_path):
    # Letters are only a fallback for words with no phones given on any line.
    wordlist_file = tmp_path / "wordlist.txt"
    wordlist_file.write_text("walk 3 W AO1 K\nWalk 4\nJump\njump 2 JH AH1 M P\nhi\n")
    assert read_wordlist(wordlist_file).words_to_phones() == {
        "walk": ["W", "AO1", "K"],
        "jump": ["JH", "AH1", "M", "P"],
        "hi": ["h", "i"],
    }


def test_words_to_phones_before_other_methods(tmp_path):
    wordlist_file = tmp_path / "wordlist.txt"
    wordlist_file.write_text("walk 3 W AO1 K\njump\n")
    assert read_wordlist(wordlist_file).words_to_phones() == {
        "walk": ["W", "AO1", "K"],
        "jump": ["j", "u", "m", "p"],
    }


def test_change_parameters():
    test_object = read_corpus(corpus_path)
    assert test_object.change_parameters(min_stem_length=4) is None


def test_parameters_whole_numbers():
    lxa_object = from_corpus("a b c", max_word_tokens=2.0, suffixing=True)
    lxa_object.change_parameters(n_eigenvectors=6.0)
    parameters = lxa_object.parameters()
    for name in ("max_word_tokens", "suffixing", "n_eigenvectors"):
        assert type(parameters[name]) is int
    assert lxa_object.number_of_word_tokens() == 2


@pytest.mark.parametrize("value", [2.5, "6", float("inf"), float("nan"), None])
def test_parameters_not_whole_numbers(value):
    with pytest.raises(ValueError, match="max_word_tokens must be a whole number"):
        from_corpus("a b c", max_word_tokens=value)

    # If any value is invalid, no parameters are changed.
    lxa_object = from_corpus("a b c")
    parameters = dict(lxa_object.parameters())
    with pytest.raises(ValueError, match="max_word_tokens must be a whole number"):
        lxa_object.change_parameters(n_neighbors=5, max_word_tokens=value)
    assert lxa_object.parameters() == parameters


def test_use_default_parameters():
    test_object = read_corpus(corpus_path)
    assert test_object.use_default_parameters() is None


def test_change_parameters_with_error():
    test_object = read_corpus(corpus_path)
    with pytest.raises(KeyError):
        test_object.change_parameters(non_existing_parameter=4)


def test_reset():
    test_object = read_corpus(corpus_path)
    assert test_object.reset() is None


def test_run_ngram_module():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    lxa_object.run_ngram_module()
    assert True  # test if there are errors


def test_run_signature_module():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    lxa_object.run_signature_module()
    assert True  # test if there are errors


def test_run_phon_module():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    lxa_object.run_phon_module()
    assert True  # test if there are errors


def test_run_trie_module():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    lxa_object.run_trie_module()
    assert True  # test if there are errors


def test_run_manifold_module():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    lxa_object.run_manifold_module()
    assert True  # test if there are errors
