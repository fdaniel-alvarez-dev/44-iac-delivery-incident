from __future__ import annotations

import os
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _run(args: list[str]) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT / "src")
    return subprocess.run(
        [sys.executable, "-m", "portfolio_proof", *args],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
    )


class TestCliSmoke(unittest.TestCase):
    def test_validate_passes_on_examples(self) -> None:
        p = _run(["validate", "--inputs", "examples"])
        self.assertEqual(p.returncode, 0, msg=(p.stdout, p.stderr))

    def test_validate_fails_on_violations(self) -> None:
        p = _run(["validate", "--inputs", "examples/violations"])
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("FAIL:", p.stdout + p.stderr)

    def test_report_generates_markdown(self) -> None:
        out = ROOT / "artifacts" / "report.md"
        if out.exists():
            out.unlink()
        p = _run(["report", "--inputs", "examples", "--output", str(out)])
        self.assertEqual(p.returncode, 0, msg=(p.stdout, p.stderr))
        self.assertTrue(out.exists())
        text = out.read_text(encoding="utf-8")
        self.assertIn("## Findings (mapped to pain points)", text)
