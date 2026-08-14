from .conftest import run_check


def test_formula_change_fails_even_in_allowed_cell(workbook_pair, policy_file, tmp_path):
    before, after = workbook_pair
    import openpyxl
    wb = openpyxl.load_workbook(after)
    wb["Report"]["B2"] = "=3+4"
    wb.save(after)
    assert run_check(before, after, policy_file, tmp_path) == 1


def test_reversed_direction_is_reported(workbook_pair, policy_file, tmp_path):
    before, after = workbook_pair
    import openpyxl
    wb = openpyxl.load_workbook(after)
    wb["Report"]["B2"] = 20
    wb.save(after)
    assert run_check(after, before, policy_file, tmp_path) == 0
    import json
    report = json.loads((tmp_path / "audit-report.json").read_text(encoding="utf-8"))
    change = next(item for item in report["changes"] if item["type"] == "cell_value")
    assert change["before"] == 20
    assert change["after"] == 10
