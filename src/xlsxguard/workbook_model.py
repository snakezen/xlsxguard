from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class CellModel:
    coordinate: str
    value: Any = None
    formula: str | None = None


@dataclass(frozen=True)
class SheetModel:
    name: str
    cells: dict[str, CellModel] = field(default_factory=dict)
    merged_ranges: tuple[str, ...] = ()
    row_dimensions: dict[int, float] = field(default_factory=dict)
    column_dimensions: dict[str, float] = field(default_factory=dict)


@dataclass(frozen=True)
class WorkbookModel:
    sheets: dict[str, SheetModel] = field(default_factory=dict)
