"""Command-line interface for offline snapshot comparison."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .engine import analyze


def _load(path: str) -> dict:
    with Path(path).open("r", encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected a JSON object")
    return value


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fsa-mpef")
    sub = parser.add_subparsers(dest="command", required=True)
    compare = sub.add_parser("compare", help="compare a captured snapshot offline")
    compare.add_argument("--snapshot", required=True)
    compare.add_argument("--policy", required=True)
    compare.add_argument("--output", help="write JSON report to this path; stdout otherwise")
    args = parser.parse_args(argv)
    try:
        report = analyze(_load(args.snapshot), _load(args.policy))
        rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
        if args.output:
            Path(args.output).write_text(rendered, encoding="utf-8")
        else:
            sys.stdout.write(rendered)
        return 0 if report["overall_status"] == "equal" else 2
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"fsa-mpef: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
