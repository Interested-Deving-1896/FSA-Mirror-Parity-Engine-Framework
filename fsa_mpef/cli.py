"""Command-line interface for offline parity analysis and review planning."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .engine import analyze
from .reconciliation import create_reconciliation_plan


def _load(path: str) -> dict:
    with Path(path).open("r", encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected a JSON object")
    return value


def _write(value: dict, output: str | None) -> None:
    rendered = json.dumps(value, indent=2, sort_keys=True) + "\n"
    if output:
        Path(output).write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fsa-mpef")
    sub = parser.add_subparsers(dest="command", required=True)
    compare = sub.add_parser("compare", help="compare a captured snapshot offline")
    compare.add_argument("--snapshot", required=True)
    compare.add_argument("--policy", required=True)
    compare.add_argument("--output", help="write JSON report to this path; stdout otherwise")
    plan = sub.add_parser("plan", help="create an offline, review-only reconciliation plan")
    plan.add_argument("--report", action="append", required=True, help="analyzer report JSON; repeat for multiple reports")
    plan.add_argument("--output", help="write JSON plan to this path; stdout otherwise")
    args = parser.parse_args(argv)
    try:
        if args.command == "compare":
            report = analyze(_load(args.snapshot), _load(args.policy))
            _write(report, args.output)
            return 0 if report["overall_status"] == "equal" else 2
        reports = [_load(path) for path in args.report]
        result = create_reconciliation_plan(reports)
        _write(result, args.output)
        return 0 if result["status"] == "no_discrepancies_observed" else 2
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"fsa-mpef: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
