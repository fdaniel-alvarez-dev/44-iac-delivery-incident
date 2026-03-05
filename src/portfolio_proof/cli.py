from __future__ import annotations

import argparse
from pathlib import Path

from .engine import load_inputs, run_checks
from .reporting import render_report


def _path(p: str) -> Path:
    return Path(p).expanduser().resolve()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="portfolio_proof")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_validate = sub.add_parser("validate", help="Validate example inputs against key controls")
    p_validate.add_argument("--inputs", type=_path, default=_path("examples"))

    p_report = sub.add_parser("report", help="Generate a Markdown report under artifacts/")
    p_report.add_argument("--inputs", type=_path, default=_path("examples"))
    p_report.add_argument("--output", type=_path, default=_path("artifacts/report.md"))

    args = parser.parse_args(argv)

    inputs = load_inputs(args.inputs)
    findings = run_checks(inputs)

    if args.cmd == "validate":
        high = [f for f in findings if f.severity == "HIGH"]
        if high:
            for f in high:
                print(f"FAIL: {f.control_id}: {f.title}")
            return 2
        print("OK: no HIGH severity violations")
        return 0

    if args.cmd == "report":
        args.output.parent.mkdir(parents=True, exist_ok=True)
        report = render_report(inputs, findings)
        args.output.write_text(report, encoding="utf-8")
        return 0

    raise AssertionError("unreachable")

