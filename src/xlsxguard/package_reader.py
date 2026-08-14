from pathlib import Path
import zipfile

from openpyxl import load_workbook

from .workbook_model import CellModel, SheetModel, WorkbookModel


class WorkbookReadError(Exception):
    pass


def read_workbook(path: str | Path) -> WorkbookModel:
    path = Path(path)
    if path.suffix.lower() != ".xlsx":
        raise WorkbookReadError("only .xlsx files are supported")
    try:
        with zipfile.ZipFile(path) as package:
            names = set(package.namelist())
            if "[Content_Types].xml" not in names or "xl/workbook.xml" not in names:
                raise WorkbookReadError("required XLSX XML is missing")
        wb = load_workbook(path, data_only=False, read_only=False)
    except (OSError, zipfile.BadZipFile, KeyError, ValueError) as exc:
        raise WorkbookReadError(f"workbook cannot be parsed: {exc}") from exc

    sheets: dict[str, SheetModel] = {}
    for ws in wb.worksheets:
        cells: dict[str, CellModel] = {}
        for row in ws.iter_rows():
            for cell in row:
                if cell.value is None:
                    continue
                if cell.data_type == "f":
                    cells[cell.coordinate] = CellModel(cell.coordinate, None, str(cell.value))
                else:
                    cells[cell.coordinate] = CellModel(cell.coordinate, cell.value, None)
        rows = {
            int(index): round(float(dim.height), 6)
            for index, dim in ws.row_dimensions.items()
            if dim.height is not None
        }
        cols = {
            str(key): round(float(dim.width), 6)
            for key, dim in ws.column_dimensions.items()
            if dim.width is not None
        }
        merges = tuple(sorted(str(rng) for rng in ws.merged_cells.ranges))
        sheets[ws.title] = SheetModel(ws.title, cells, merges, rows, cols)
    return WorkbookModel(sheets)
