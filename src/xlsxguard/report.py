import json
from pathlib import Path

from .diff_engine import Change
from .evaluator import Evaluation


def write_reports(directory: str | Path, changes: list[Change], result: Evaluation) -> None:
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    data = {"result": "PASS" if result.passed else "FAIL", "allowed_changes": result.allowed_changes,
            "unexpected_changes": result.unexpected_changes, "changes": [c.as_dict() for c in changes]}
    (directory / "audit-report.json").write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
    lines = ["XlsxGuard", "", f"Cell changes       {sum(c.type == 'cell_value' and c.allowed for c in changes)} allowed",
             f"Formula changes     {sum(c.type == 'formula' for c in changes)}",
             f"Sheet changes       {sum(c.type.startswith('sheet_') for c in changes)}",
             f"Merged changes      {sum(c.type == 'merged_cells' for c in changes)}",
             f"Dimension changes   {sum(c.type in {'row_height', 'column_width'} for c in changes)}"]
    if result.passed:
        lines += ["Unexpected changes  0", "", "PASS"]
    else:
        lines += ["", "Unexpected changes:", ""]
        lines += [f"- {c.location if c.sheet is None else c.sheet + '!' + c.location} ({c.type})" for c in changes if not c.allowed]
        lines += ["", "FAIL"]
    (directory / "audit-report.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
