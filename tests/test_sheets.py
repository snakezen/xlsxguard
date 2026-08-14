from .conftest import run_check
import openpyxl


def test_sheet_added_deleted_and_renamed(workbook_pair, policy_file, tmp_path):
    before, after = workbook_pair
    wb = openpyxl.load_workbook(after)
    wb.create_sheet("Added")
    wb.save(after)
    assert run_check(before, after, policy_file, tmp_path) == 1

    wb = openpyxl.load_workbook(after)
    wb.remove(wb["Added"])
    wb.remove(wb["Summary"])
    wb.save(after)
    assert run_check(before, after, policy_file, tmp_path) == 1

    wb = openpyxl.load_workbook(before)
    wb["Summary"].title = "Renamed"
    wb.save(after)
    assert run_check(before, after, policy_file, tmp_path) == 1
