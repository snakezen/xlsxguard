import argparse
from pathlib import Path
import sys

from .diff_engine import compare
from .evaluator import evaluate
from .package_reader import WorkbookReadError, read_workbook
from .policy import PolicyError, load_policy
from .report import write_reports


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="xlsxguard")
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check")
    check.add_argument("before")
    check.add_argument("after")
    check.add_argument("--policy", required=True)
    check.add_argument("--report-dir", default=".")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command != "check":
        return 3
    try:
        before = read_workbook(args.before)
        after = read_workbook(args.after)
    except WorkbookReadError as exc:
        print(f"XlsxGuard: invalid input: {exc}", file=sys.stderr)
        return 2
    try:
        policy = load_policy(args.policy)
        changes = compare(before, after, policy)
    except PolicyError as exc:
        print(f"XlsxGuard: configuration error: {exc}", file=sys.stderr)
        return 3
    result = evaluate(changes)
    write_reports(args.report_dir, changes, result)
    print("XlsxGuard\n")
    if result.passed:
        print(f"Allowed changes       {result.allowed_changes}\nUnexpected changes   0\n\nPASS")
        return 0
    print("Unexpected changes:\n")
    for change in changes:
        if not change.allowed:
            where = change.location if change.sheet is None else f"{change.sheet}!{change.location}"
            print(f"- {where} ({change.type})")
    print("\nFAIL")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
