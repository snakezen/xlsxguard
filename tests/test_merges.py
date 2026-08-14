from .conftest import run_check
import openpyxl


def test_merged_change_fails(workbook_pair, policy_file, tmp_path):
    before, after = workbook_pair
    wb = openpyxl.load_workbook(after)
    ws = wb["Report"]
    ws.unmerge_cells("D1:E1")
    ws.merge_cells("D1:F1")
    wb.save(after)
    assert run_check(before, after, policy_file, tmp_path) == 1
