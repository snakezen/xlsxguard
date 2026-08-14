from dataclasses import dataclass
from typing import Any

from .policy import Policy, PolicyError
from .workbook_model import WorkbookModel


@dataclass(frozen=True)
class Change:
    type: str
    sheet: str | None
    location: str
    before: Any
    after: Any
    allowed: bool

    def as_dict(self) -> dict[str, Any]:
        return {"type": self.type, "sheet": self.sheet, "location": self.location,
                "before": self.before, "after": self.after, "allowed": self.allowed}


def compare(before: WorkbookModel, after: WorkbookModel, policy: Policy) -> list[Change]:
    for rng in policy.allowed_cells:
        if rng.sheet not in before.sheets and rng.sheet not in after.sheets:
            raise PolicyError(f"cell range refers to unknown sheet: {rng.sheet}")
    changes: list[Change] = []
    before_names, after_names = list(before.sheets), list(after.sheets)
    if len(before_names) == len(after_names):
        for old, new in zip(before_names, after_names):
            if old != new:
                changes.append(Change("sheet_rename", None, f'"{old}" -> "{new}"', old, new, False))
    else:
        for name in before.sheets.keys() - after.sheets.keys():
            changes.append(Change("sheet_deleted", name, f'Sheet "{name}"', name, None, False))
        for name in after.sheets.keys() - before.sheets.keys():
            changes.append(Change("sheet_added", name, f'Sheet "{name}"', None, name, False))

    common = before.sheets.keys() & after.sheets.keys()
    for name in common:
        old, new = before.sheets[name], after.sheets[name]
        coords = old.cells.keys() | new.cells.keys()
        for coord in sorted(coords):
            a, b = old.cells.get(coord), new.cells.get(coord)
            if a == b:
                continue
            formula_changed = (a.formula if a else None) != (b.formula if b else None)
            if formula_changed:
                changes.append(Change("formula", name, coord, a.formula if a else None, b.formula if b else None, False))
            else:
                changes.append(Change("cell_value", name, coord, a.value if a else None, b.value if b else None,
                                      policy.cell_allowed(name, coord)))
        if old.merged_ranges != new.merged_ranges:
            changes.append(Change("merged_cells", name, "merged ranges", list(old.merged_ranges), list(new.merged_ranges), False))
        if old.row_dimensions != new.row_dimensions:
            changes.append(Change("row_height", name, "row dimensions", old.row_dimensions, new.row_dimensions, False))
        if old.column_dimensions != new.column_dimensions:
            changes.append(Change("column_width", name, "column dimensions", old.column_dimensions, new.column_dimensions, False))
    return changes
