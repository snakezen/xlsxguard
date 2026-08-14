from .conftest import run_check


def test_bad_yaml_returns_three(workbook_pair, tmp_path):
    bad = tmp_path / "bad.yml"
    bad.write_text("version: [", encoding="utf-8")
    assert run_check(workbook_pair[0], workbook_pair[1], bad, tmp_path) == 3


def test_invalid_range_returns_three(workbook_pair, tmp_path):
    bad = tmp_path / "bad.yml"
    bad.write_text("version: 1\nallowed_changes:\n  cells: [Report!not-a-cell]\n", encoding="utf-8")
    assert run_check(workbook_pair[0], workbook_pair[1], bad, tmp_path) == 3


def test_corrupt_xlsx_returns_two(tmp_path, policy_file):
    corrupt = tmp_path / "corrupt.xlsx"
    corrupt.write_bytes(b"not an xlsx")
    assert run_check(corrupt, corrupt, policy_file, tmp_path) == 2


def test_non_xlsx_returns_two(tmp_path, policy_file):
    text_file = tmp_path / "input.xls"
    text_file.write_text("not supported", encoding="utf-8")
    assert run_check(text_file, text_file, policy_file, tmp_path) == 2
