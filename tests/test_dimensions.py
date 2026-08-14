from .conftest import run_check
import openpyxl


def test_row_height_change_fails(workbook_pair, policy_file, tmp_path):
    before, after = workbook_pair
    wb = openpyxl.load_workbook(after)
    wb["Report"].row_dimensions[2].height = 21
    wb.save(after)
    assert run_check(before, after, policy_file, tmp_path) == 1


def test_column_width_change_fails(workbook_pair, policy_file, tmp_path):
    before, after = workbook_pair
    wb = openpyxl.load_workbook(after)
    wb["Report"].column_dimensions["B"].width = 19
    wb.save(after)
    assert run_check(before, after, policy_file, tmp_path) == 1
