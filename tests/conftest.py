from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

import openpyxl
import pytest


@pytest.fixture
def workbook_pair(tmp_path):
    before = tmp_path / "before.xlsx"
    after = tmp_path / "after.xlsx"
    for path in (before, after):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Report"
        ws["A1"] = "baseline"
        ws["B2"] = 10
        ws["C3"] = "=B2*2"
        ws.merge_cells("D1:E1")
        ws.row_dimensions[2].height = 20
        ws.column_dimensions["B"].width = 18
        wb.create_sheet("Summary")["B5"] = "unchanged"
        wb.save(path)
    return before, after


@pytest.fixture
def policy_file(tmp_path):
    path = tmp_path / "policy.yml"
    path.write_text("""version: 1\nallowed_changes:\n  cells: [Report!B2, Summary!B5]\nrules:\n  formulas: unchanged\n  sheets: unchanged\n  merged_cells: unchanged\n  row_heights: unchanged\n  column_widths: unchanged\n""", encoding="utf-8")
    return path


def run_check(before, after, policy, report_dir):
    from xlsxguard.cli import main
    return main(["check", str(before), str(after), "--policy", str(policy), "--report-dir", str(report_dir)])
