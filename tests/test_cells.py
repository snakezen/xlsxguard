from .conftest import run_check


def test_same_file_pass(workbook_pair, policy_file, tmp_path):
    before, _ = workbook_pair
    assert run_check(before, before, policy_file, tmp_path) == 0


def test_allowed_cell_pass(workbook_pair, policy_file, tmp_path):
    before, after = workbook_pair
    import openpyxl
    wb = openpyxl.load_workbook(after)
    wb["Report"]["B2"] = 20
    wb.save(after)
    assert run_check(before, after, policy_file, tmp_path) == 0


def test_disallowed_cell_fail(workbook_pair, policy_file, tmp_path):
    before, after = workbook_pair
    import openpyxl
    wb = openpyxl.load_workbook(after)
    wb["Report"]["A1"] = "changed"
    wb.save(after)
    assert run_check(before, after, policy_file, tmp_path) == 1


def test_empty_and_value_changes(workbook_pair, policy_file, tmp_path):
    before, after = workbook_pair
    import openpyxl
    wb = openpyxl.load_workbook(after)
    wb["Report"]["A1"] = None
    wb.save(after)
    assert run_check(before, after, policy_file, tmp_path) == 1
