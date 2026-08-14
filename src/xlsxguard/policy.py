from dataclasses import dataclass
from pathlib import Path
import re
import yaml
from openpyxl.utils.cell import range_boundaries


class PolicyError(Exception):
    pass


@dataclass(frozen=True)
class CellRange:
    sheet: str
    min_col: int
    min_row: int
    max_col: int
    max_row: int

    def contains(self, coordinate: str) -> bool:
        from openpyxl.utils.cell import coordinate_to_tuple, column_index_from_string
        row, col = coordinate_to_tuple(coordinate)
        return self.min_row <= row <= self.max_row and self.min_col <= col <= self.max_col


@dataclass(frozen=True)
class Policy:
    allowed_cells: tuple[CellRange, ...]
    rules: dict[str, str]

    def cell_allowed(self, sheet: str, coordinate: str) -> bool:
        return any(r.sheet == sheet and r.contains(coordinate) for r in self.allowed_cells)


_ALLOWED_RULES = {"formulas", "sheets", "merged_cells", "row_heights", "column_widths"}


def _parse_cell_range(raw: object) -> CellRange:
    if not isinstance(raw, str) or "!" not in raw:
        raise PolicyError(f"invalid cell range: {raw!r}")
    sheet, address = raw.rsplit("!", 1)
    if not sheet or not re.fullmatch(r"[A-Za-z]{1,3}[1-9][0-9]*(?::[A-Za-z]{1,3}[1-9][0-9]*)?", address):
        raise PolicyError(f"invalid cell range: {raw!r}")
    try:
        min_col, min_row, max_col, max_row = range_boundaries(address)
    except ValueError as exc:
        raise PolicyError(f"invalid cell range: {raw!r}") from exc
    return CellRange(sheet, min_col, min_row, max_col, max_row)


def load_policy(path: str | Path) -> Policy:
    try:
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise PolicyError(f"policy cannot be read: {exc}") from exc
    if not isinstance(data, dict) or data.get("version") != 1:
        raise PolicyError("unsupported policy version")
    allowed = data.get("allowed_changes", {})
    rules = data.get("rules", {})
    if not isinstance(allowed, dict) or not isinstance(rules, dict):
        raise PolicyError("allowed_changes and rules must be mappings")
    unknown = set(rules) - _ALLOWED_RULES
    if unknown:
        raise PolicyError(f"unknown policy setting: {sorted(unknown)}")
    defaults = {key: "unchanged" for key in _ALLOWED_RULES}
    for key, value in rules.items():
        if value != "unchanged":
            raise PolicyError(f"unsupported rule for {key}: {value!r}")
        defaults[key] = value
    raw_cells = allowed.get("cells", [])
    if not isinstance(raw_cells, list):
        raise PolicyError("allowed_changes.cells must be a list")
    return Policy(tuple(_parse_cell_range(x) for x in raw_cells), defaults)
