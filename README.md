# XlsxGuard

XlsxGuard catches unintended changes in generated Excel workbooks.

Define what is allowed to change. Everything else must remain unchanged.

It compares `.xlsx` workbooks semantically, independent of whether the edit was made by Python, RPA, VBA, or AI. v0.1 checks cell values, formulas, sheets, merged ranges, row heights, and column widths. It never writes the compared workbooks.

## Usage

```bash
python -m pip install -e ".[test]"
xlsxguard check before.xlsx after.xlsx --policy policy.yml
```

The command writes `audit-report.txt` and `audit-report.json` to the current directory. Exit codes are 0 for PASS, 1 for policy violation, 2 for invalid/unsupported XLSX input, and 3 for policy/configuration errors.

## Policy

See `examples/policy.yml`. Only explicitly listed cell ranges may change; formulas, sheets, merged cells, row heights, and column widths remain unchanged in v0.1.
