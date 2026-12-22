from __future__ import annotations

from collections import defaultdict
from typing import Any

from scipy import linalg, sparse, spatial
from scipy.sparse import csgraph
import numpy as np
import networkx as nx

from linguistica.util import Bigram, Trigram, double_sorted

# A manifold "context" is a variable-length tuple of words with a "_" slot,
# e.g. ("of", "_", "cat") or ("the", "_").
Context = tuple[str, ...]


def get_array(
    wordlist: list[str],
    bigram_to_freq: dict[Bigram, int],
    trigram_to_freq: dict[Trigram, int],
    min_context_count: int,
) -> tuple[Any, dict[str, dict[Context, int]], dict[Context, dict[str, int]]]:
    worddict = {word: wordlist.index(word) for word in wordlist}

    # convert the bigram and trigram counter dicts into list and sort them
    # throw away bi/trigrams whose frequency is below min_context_count

    bigram_to_freq_sorted = [
        (bigram, freq)
        for bigram, freq in double_sorted(
            bigram_to_freq.items(), key=lambda x: x[1], reverse=True
        )
        if freq >= min_context_count
    ]

    trigram_to_freq_sorted = [
        (trigram, freq)
        for trigram, freq in double_sorted(
            trigram_to_freq.items(), key=lambda x: x[1], reverse=True
        )
        if freq >= min_context_count
    ]

    # This is necessary so we can reference variables from inner functions
    class Namespace:
        n_contexts: int

    ns = Namespace()
    ns.n_contexts = 0

    # We use "n_contexts" to keep track of how many unique contexts there are.
    # Conveniently, n_contexts also serves to provide a unique context
    # index whenever the program encounters a new context. The dummy class
    # Namespace is to make it possible that we can refer to and update
    # n_contexts within inner functions
    # (both "contexts_increment" and "add_word")
    # inside this "GetContextArray" function.

    def contexts_increment() -> int:
        tmp = ns.n_contexts
        ns.n_contexts += 1
        return tmp

    contextdict: defaultdict[Context, int] = defaultdict(contexts_increment)
    # key: context (e.g., tuple ('of', '_', 'cat'), a 3-gram context for 'the')
    # value: context index (int)
    # This dict is analogous to worddict, where each key is a word (str)
    # and each value is a word index (int).

    # entries for sparse matrix
    rows: list[int] = []  # row numbers are word indices
    cols: list[int] = []  # column numbers are context indices
    values: list[int] = []

    words_to_contexts: dict[str, dict[Context, int]] = dict()
    contexts_to_words: dict[Context, dict[str, int]] = dict()

    for word in worddict.keys():
        words_to_contexts[word] = dict()

    def add_word(
        current_word: str, current_context: Context, occurrence_count: int
    ) -> None:
        word_no = worddict[current_word]
        context_no = contextdict[current_context]
        rows.append(word_no)
        cols.append(context_no)

        # if we use 1, we assume "type" counts.
        # What if we use occurrence_count (--> "token" counts)?
        values.append(1)

        # update words_to_contexts and contexts_to_words
        if current_context not in words_to_contexts[current_word]:
            words_to_contexts[current_word][current_context] = 0

        if current_context not in contexts_to_words:
            contexts_to_words[current_context] = dict()
        if current_word not in contexts_to_words[current_context]:
            contexts_to_words[current_context][current_word] = 0

        words_to_contexts[current_word][current_context] += occurrence_count
        contexts_to_words[current_context][current_word] += occurrence_count

    for trigram, freq in trigram_to_freq_sorted:
        word1, word2, word3 = trigram

        context1: Context = ("_", word2, word3)
        context2: Context = (word1, "_", word3)
        context3: Context = (word1, word2, "_")

        if word1 in words_to_contexts:
            add_word(word1, context1, freq)
        if word2 in words_to_contexts:
            add_word(word2, context2, freq)
        if word3 in words_to_contexts:
            add_word(word3, context3, freq)

    for bigram, freq in bigram_to_freq_sorted:
        word1, word2 = bigram

        context1 = ("_", word2)
        context2 = (word1, "_")

        if word1 in words_to_contexts:
            add_word(word1, context1, freq)
        if word2 in words_to_contexts:
            add_word(word2, context2, freq)

    # csr_matrix in scipy.sparse means compressed matrix
    context_array = sparse.csr_matrix(
        (values, (rows, cols)), shape=(len(worddict), ns.n_contexts + 1), dtype=np.int64
    )

    return context_array, words_to_contexts, contexts_to_words


def normalize(n_words: int, shared_context_matrix: np.ndarray) -> np.ndarray:
    arr = np.ones(n_words, dtype=np.int64)
    for word_no in range(n_words):
        arr[word_no] = (
            np.sum(shared_context_matrix[word_no])
            - shared_context_matrix[word_no, word_no]
        )
    return arr


def compute_incidence_graph(
    n_words: int, diameter: np.ndarray, shared_context_matrix: np.ndarray
) -> np.ndarray:
    incidence_graph = np.asarray(shared_context_matrix, dtype=np.int64)
    for word_no in range(n_words):
        incidence_graph[word_no, word_no] = diameter[word_no]
    return incidence_graph


def compute_laplacian(diameter: np.ndarray, incidence_graph: np.ndarray) -> np.ndarray:
    d = np.sqrt(np.outer(diameter, diameter))
    # we want to NOT have div-by-zero errors,
    # but if d[i,j] = 0 then incidence_graph[i,j] = 0 too.
    d[d == 0] = 1

    # broadcasts the multiplication, so A[i,j] = B[i,j] * C[i, j]
    laplacian = (1 / d) * incidence_graph
    return laplacian


def compute_eigenvectors(
    laplacian: np.ndarray, n_eigenvectors: int
) -> tuple[np.ndarray, np.ndarray]:
    """Compute the eigenvectors with the largest eigenvalues.

    Their number can differ from *n_eigenvectors* in two cases, both of which are
    typical of small corpora only:

    * Only eigenvalues above 1 are used. The others do not reflect that words share
      contexts, and would set apart words with the same contexts.
    * If the last eigenvalue is repeated, the eigenvectors for all of its copies
      are included, because any subset of them would be arbitrary.

    :param laplacian: laplacian of at least two words, all connected by shared
        contexts. Its largest eigenvalue is always 2.
    """
    if n_eigenvectors < 1:
        raise ValueError(f"n_eigenvectors must be at least 1 -- {n_eigenvectors}")

    # The laplacian is real and symmetric, with no negative eigenvalues.
    # We do not use a sparse solver (eigs or eigsh in scipy.sparse.linalg), because
    # it can miss copies of a repeated eigenvalue.
    tolerance = 1e-8
    n = laplacian.shape[0]
    all_eigenvalues = linalg.eigvalsh(laplacian)  # in ascending order
    last_eigenvalue = all_eigenvalues[max(n - n_eigenvectors, 0)]
    minimum = max(last_eigenvalue - tolerance, 1 + tolerance)
    first = int(np.searchsorted(all_eigenvalues, minimum))
    eigenvalues, eigenvectors = linalg.eigh(laplacian, subset_by_index=[first, n - 1])
    return eigenvalues, eigenvectors


def compute_words_distance(coordinates: np.ndarray) -> np.ndarray:
    # the scipy pdist function is to compute pairwise distances
    return spatial.distance.squareform(spatial.distance.pdist(coordinates, "euclidean"))


def compute_closest_neighbors(
    word_distances: np.ndarray, n_neighbors: int
) -> np.ndarray:
    # Remove rounding errors, so that ties are recognized on all platforms.
    word_distances = word_distances.round(12)

    # Each word must come first in its own row, even if other words are also at
    # distance zero.
    np.fill_diagonal(word_distances, -1)

    # A stable sort makes the order of tied neighbors deterministic.
    sorted_neighbors = word_distances.argsort(kind="stable")
    # indices of sorted rows, low to high

    # truncate columns at n_neighbors + 1
    nearest_neighbors = sorted_neighbors[:, : n_neighbors + 1]
    return nearest_neighbors


def compute_graph(words_to_neighbors: dict[str, list[str]]) -> nx.Graph:
    graph = nx.Graph()
    for word in words_to_neighbors.keys():
        neighbors = words_to_neighbors[word]
        for neighbor in neighbors:
            graph.add_edge(word, neighbor)
    return graph


def run(
    unigram_counter: dict[str, int],
    bigram_counter: dict[Bigram, int],
    trigram_counter: dict[Trigram, int],
    max_word_types: int = 1000,
    n_neighbors: int = 9,
    n_eigenvectors: int = 11,
    min_context_count: int = 3,
) -> tuple[
    dict[str, list[str]],
    dict[str, dict[Context, int]],
    dict[Context, dict[str, int]],
]:

    word_freq_pairs = double_sorted(
        unigram_counter.items(), key=lambda x: x[1], reverse=True
    )

    if len(word_freq_pairs) > max_word_types:
        wordlist = [word for word, _ in word_freq_pairs[:max_word_types]]
    else:
        wordlist = [word for word, _ in word_freq_pairs]

    n_words = len(wordlist)

    # computing the context array
    # also words_to_contexts and contexts_to_words dicts
    context_array, words_to_contexts, contexts_to_words = get_array(
        wordlist, bigram_counter, trigram_counter, min_context_count
    )

    # computing shared context master matrix
    shared_context_matrix_sparse = context_array.dot(context_array.T)
    del context_array

    # Group the words that are connected, directly or through other words, by
    # shared contexts. Large corpora typically have one group with all the words.
    # Small corpora have several, as well as words on their own.
    n_groups, group_labels = csgraph.connected_components(
        shared_context_matrix_sparse, directed=False
    )

    shared_context_matrix = shared_context_matrix_sparse.todense()
    del shared_context_matrix_sparse

    # computing diameter
    diameter = normalize(n_words, shared_context_matrix)

    # computing incidence graph
    incidence_graph = compute_incidence_graph(n_words, diameter, shared_context_matrix)
    del shared_context_matrix

    # computing laplacian matrix
    laplacian_matrix = compute_laplacian(diameter, incidence_graph)
    del diameter
    del incidence_graph

    words_to_neighbors: dict[str, list[str]] = {word: [] for word in wordlist}

    # Neighbors only come from the same group, because there is no basis for
    # comparing words from different groups. A word on its own has no neighbors.
    for group_label in range(n_groups):
        word_indices = np.flatnonzero(group_labels == group_label)
        if len(word_indices) < 2:
            continue

        # computing eigenvectors
        _, eigenvectors = compute_eigenvectors(
            laplacian_matrix[np.ix_(word_indices, word_indices)], n_eigenvectors
        )

        # computing distances between words
        word_distances = compute_words_distance(eigenvectors)

        # computing nearest neighbors now
        nearest_neighbors = compute_closest_neighbors(word_distances, n_neighbors)

        for line in word_indices[nearest_neighbors]:
            word_idx, neighbors_idx = line[0], line[1:]
            words_to_neighbors[wordlist[word_idx]] = [
                wordlist[idx] for idx in neighbors_idx
            ]

    return words_to_neighbors, words_to_contexts, contexts_to_words
