import ast
import os

import networkx as nx
import numpy as np
import pytest

import linguistica as lxa
from linguistica import manifold
from linguistica.datasets import brown as corpus_path

data_dir = os.path.join(os.path.dirname(__file__), "data")


def test_words_to_neighbors():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    number_of_neighbors = lxa_object.parameters()["n_neighbors"]
    test_object = lxa_object.words_to_neighbors()
    number_of_words = len(test_object)
    correct_count = 0

    expected_object_path = os.path.join(data_dir, "words_to_neighbors.txt")
    expected_object = ast.literal_eval(open(expected_object_path).read())

    # test if each word has a similar set of neighbor words
    # across test_object and expected_object

    for word in test_object.keys():
        word_set1 = set(test_object[word])
        word_set2 = set(expected_object[word])
        if len(word_set1 & word_set2) >= (number_of_neighbors - 4):
            correct_count += 1

    correct_ratio = correct_count / number_of_words

    # test if the ratio of words having a similar set of neighbor words is
    # high enough to pass the test

    assert correct_ratio >= 0.5


def test_words_to_contexts():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = lxa_object.words_to_contexts()

    expected_object_path = os.path.join(data_dir, "words_to_contexts.txt")
    expected_object = ast.literal_eval(open(expected_object_path).read())
    assert test_object == expected_object


def test_contexts_to_words():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = lxa_object.contexts_to_words()

    expected_object_path = os.path.join(data_dir, "contexts_to_words.txt")
    expected_object = ast.literal_eval(open(expected_object_path).read())
    assert test_object == expected_object


def test_neighbor_graph():
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    test_object = lxa_object.neighbor_graph()

    expected_object = nx.Graph()
    words_to_neighbors_path = os.path.join(data_dir, "words_to_neighbors.txt")
    words_to_neighbors = ast.literal_eval(open(words_to_neighbors_path).read())

    for word in words_to_neighbors:
        neighbors = words_to_neighbors[word]

        for neighbor in neighbors:
            expected_object.add_edge(word, neighbor)

    test_edges = set(test_object.edges())
    expected_edges = set(expected_object.edges())

    number_of_hits = 0

    for test_edge in test_edges:
        test_edge_reversed = (test_edge[1], test_edge[0])
        if test_edge in expected_edges or test_edge_reversed in expected_edges:
            number_of_hits += 1

    hit_ratio = number_of_hits / len(expected_edges)

    assert hit_ratio > 0.5


def test_compute_closest_neighbors_with_identical_words():
    # Words 0, 1, and 2 have identical coordinates.
    coordinates = np.array([[0.0], [0.0], [0.0], [1.0], [3.0]])
    distances = manifold.compute_words_distance(coordinates)
    nearest_neighbors = manifold.compute_closest_neighbors(distances, 2)
    # Each row starts with the word itself. Ties are in the order of the words.
    assert nearest_neighbors.tolist() == [
        [0, 1, 2],
        [1, 0, 2],
        [2, 0, 1],
        [3, 0, 1],
        [4, 3, 0],
    ]


def test_words_without_shared_contexts():
    # In a small corpus, many words share no contexts with any other word. They
    # must be kept, but with no neighbors, and not be neighbors of other words.
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    parameters = lxa_object.parameters()
    words = lxa_object.wordlist()[: parameters["max_word_types"]]
    words_to_neighbors = lxa_object.words_to_neighbors()
    words_to_contexts = lxa_object.words_to_contexts()
    contexts_to_words = lxa_object.contexts_to_words()

    comparable_words = {
        word
        for word in words
        if any(len(contexts_to_words[c]) > 1 for c in words_to_contexts[word])
    }
    assert 0 < len(comparable_words) < len(words)

    assert set(words_to_neighbors) == set(words)
    for word, neighbors in words_to_neighbors.items():
        if word in comparable_words:
            assert len(set(neighbors)) == parameters["n_neighbors"]
            assert set(neighbors) <= comparable_words - {word}
        else:
            assert neighbors == []


def test_neighbors_only_from_connected_words():
    # 20 groups of 3 words, e.g. "w0a", "w0b", and "w0c". The groups have no
    # contexts in common, and there are more groups than eigenvectors.
    corpus = "\n".join(
        f"left{i} w{i}{x} right{i}" for i in range(20) for x in "abc" for _ in range(3)
    )
    words_to_neighbors = lxa.from_corpus(corpus).words_to_neighbors()
    for i in range(20):
        group = {f"w{i}{x}" for x in "abc"}
        for word in group:
            assert set(words_to_neighbors[word]) == group - {word}


def test_neighbors_in_group_smaller_than_n_eigenvectors():
    # Two clusters of words, connected by one context that a0 and b0 share (so a0
    # and b0 may be neighbors, but no other words from different clusters). With
    # all 11 eigenvectors, all pairs of the 11 words would be equally distant.
    a_words, b_words = [f"a{i}" for i in range(6)], [f"b{i}" for i in range(5)]
    lines = [
        f"{x}{n} {w}"
        for x, ws in (("p", a_words), ("q", b_words))
        for w in ws
        for n in range(4)
    ]
    lines += ["bridge a0", "bridge b0"]
    lxa_object = lxa.from_corpus("\n".join(lines * 3), n_neighbors=4)
    words_to_neighbors = lxa_object.words_to_neighbors()
    for cluster in (a_words, b_words):
        for word in cluster[1:]:
            assert set(words_to_neighbors[word]) <= set(cluster) - {word}


def test_neighbors_with_more_clusters_than_n_eigenvectors():
    # Clusters of 4 words, each with its own contexts, all connected by "hub"
    n_clusters = 15
    lines = [
        f"c{i}x{context} w{i}x{word}"
        for i in range(n_clusters)
        for word in range(4)
        for context in range(4)
    ]
    lines += [f"c{i}x0 hub" for i in range(n_clusters)]
    lxa_object = lxa.from_corpus("\n".join(lines * 3), n_neighbors=3)
    words_to_neighbors = lxa_object.words_to_neighbors()
    for i in range(n_clusters):
        cluster = {f"w{i}x{word}" for word in range(4)}
        for word in cluster:
            assert set(words_to_neighbors[word]) == cluster - {word}


def test_output_all_results_with_small_corpus(tmp_path):
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    lxa_object.output_all_results(directory=tmp_path)
    assert (tmp_path / "words_to_neighbors.txt").is_file()
    # The last file to be written
    assert (tmp_path / "predecessors.txt").is_file()


def make_symmetric_matrix(eigenvalues):
    rng = np.random.default_rng(0)
    n = len(eigenvalues)
    orthogonal, _ = np.linalg.qr(rng.normal(size=(n, n)))
    return orthogonal @ np.diag(np.array(eigenvalues, dtype=float)) @ orthogonal.T


def test_compute_eigenvectors():
    matrix = make_symmetric_matrix(range(1, 51))
    for n_eigenvectors in (1, 5, 6, 11, 20, 25):
        eigenvalues, eigenvectors = manifold.compute_eigenvectors(
            matrix, n_eigenvectors
        )
        assert eigenvectors.shape == (50, n_eigenvectors)
        np.testing.assert_allclose(eigenvalues, range(51 - n_eigenvectors, 51))
        np.testing.assert_allclose(
            matrix @ eigenvectors, eigenvectors * eigenvalues, atol=1e-8
        )
        np.testing.assert_allclose(
            eigenvectors.T @ eigenvectors, np.eye(n_eigenvectors), atol=1e-8
        )


def test_compute_eigenvectors_only_eigenvalues_above_one():
    eigenvalues, _ = manifold.compute_eigenvectors(
        make_symmetric_matrix([0, 0.5, 0.9, 1, 1, 1.1, 1.5, 2]), 11
    )
    np.testing.assert_allclose(eigenvalues, [1.1, 1.5, 2])


def test_compute_eigenvectors_does_not_split_equal_eigenvalues():
    matrix = make_symmetric_matrix([1, 2, 3, 4, 5, 6, 7, 7, 7, 8, 9, 10])
    for n_eigenvectors, expected_eigenvalues in (
        (3, [8, 9, 10]),
        (4, [7, 7, 7, 8, 9, 10]),
        (5, [7, 7, 7, 8, 9, 10]),
        (6, [7, 7, 7, 8, 9, 10]),
    ):
        eigenvalues, _ = manifold.compute_eigenvectors(matrix, n_eigenvectors)
        np.testing.assert_allclose(eigenvalues, expected_eigenvalues)


def test_compute_eigenvectors_invalid_number():
    for n_eigenvectors in (0, -1):
        with pytest.raises(ValueError, match="n_eigenvectors must be at least 1"):
            manifold.compute_eigenvectors(np.eye(3), n_eigenvectors)


def test_n_eigenvectors_has_effect():
    results = [
        lxa.read_corpus(
            corpus_path, max_word_tokens=50000, n_eigenvectors=n
        ).words_to_neighbors()
        for n in (6, 11, 20)
    ]
    assert results[0] != results[1]
    assert results[1] != results[2]


def test_very_small_corpora():
    # More eigenvectors are asked for than there are words.
    corpus = "\n".join(["the cat sat", "the dog sat", "a cat ran", "a dog ran"] * 3)
    words_to_neighbors = lxa.from_corpus(corpus).words_to_neighbors()
    assert set(words_to_neighbors) == {"the", "a", "cat", "dog", "sat", "ran"}
    assert "dog" in words_to_neighbors["cat"]

    # No words share any contexts.
    lxa_object = lxa.from_corpus("one two three")
    assert lxa_object.words_to_neighbors() == {"one": [], "two": [], "three": []}
    assert lxa_object.neighbor_graph().number_of_nodes() == 0
