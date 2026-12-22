import linguistica as lxa
from linguistica.datasets import brown as corpus_path
from linguistica.util import output_latex, vprint


def read_table_rows(file_path):
    """Return the table rows as lists of cells, without the index column."""
    text = file_path.read_text(encoding="utf8")
    table = text.split("\\midrule\n")[1].split("\\bottomrule")[0]
    rows = []
    for i, line in enumerate(table.splitlines(), 1):
        assert line.endswith("\\\\")
        cells = [cell.strip() for cell in line.removesuffix("\\\\").split(" & ")]
        assert cells[0] == str(i)
        rows.append(cells[1:])
    return rows


def test_vprint():
    assert vprint(False, "x") is None
    assert vprint(True, "x") is None


def test_output_latex_one_line_per_row(tmp_path):
    file_path = tmp_path / "table.txt"
    output_latex(
        [("a", 3), ("b", 2)],
        file_path,
        title="Title",
        headers=["Letter", "Count", "Doubled"],
        row_functions=[lambda x: x[0], lambda x: x[1], lambda x: x[1] * 2],
        column_widths=[10, 5, 0],
    )
    assert read_table_rows(file_path) == [["a", "3", "6"], ["b", "2", "4"]]


def test_output_stems_to_words(tmp_path):
    lxa_object = lxa.read_corpus(corpus_path, max_word_tokens=50000)
    lxa_object.output_all_results(directory=tmp_path)
    expected_rows = [
        [stem, str(len(words)), ", ".join(sorted(words))]
        for stem, words in lxa_object.stems_to_words().items()
    ]

    rows = read_table_rows(tmp_path / "stems_to_words.txt")
    assert rows == sorted(expected_rows)

    rows_by_count = read_table_rows(tmp_path / "stems_to_words_by_count.txt")
    assert rows_by_count == sorted(expected_rows, key=lambda x: (-int(x[1]), x[0]))
