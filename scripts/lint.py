from __future__ import annotations

import os
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def check_no_placeholders() -> list[str]:
    problems: list[str] = []
    forbidden = [
        re.compile(r"\bTODO\b"),
        re.compile(r"\bTBD\b"),
        re.compile(r"\bPLACEHOLDER\b"),
    ]

    for path in ROOT.rglob("*"):
        if path.is_dir():
            continue
        if any(part in {".git", "artifacts", ".venv"} for part in path.parts):
            continue
        if path.suffix in {".png", ".jpg", ".jpeg", ".gif", ".pdf"}:
            continue
        text = _read_text(path)
        for rx in forbidden:
            if rx.search(text):
                problems.append(f"placeholder text found in {path.relative_to(ROOT)} ({rx.pattern})")
                break
    return problems


def check_gitignore_exact() -> list[str]:
    expected = """AGENTS.md
**/AGENTS.md
AGENTS*.md
.env*
*.pem
*.key
*credentials*
*.tfstate
*.tfstate.*
.terraform/
__pycache__/
node_modules/
*.pyc
.DS_Store
Thumbs.db
.idea/
.vscode/
artifacts/
"""
    actual_path = ROOT / ".gitignore"
    if not actual_path.exists():
        return [".gitignore missing"]
    actual = _read_text(actual_path)
    if actual != expected:
        return [".gitignore does not match required contents exactly"]
    return []


def check_no_secret_files_present() -> list[str]:
    problems: list[str] = []
    suspicious_globs = [
        ".env",
        ".env.local",
        ".env.production",
        "*.pem",
        "*.key",
        "*.tfstate",
    ]
    for pattern in suspicious_globs:
        for path in ROOT.glob(pattern):
            if path.is_file():
                problems.append(f"suspicious file present: {path.relative_to(ROOT)}")
    return problems


def main() -> int:
    problems: list[str] = []
    problems.extend(check_gitignore_exact())
    problems.extend(check_no_placeholders())
    problems.extend(check_no_secret_files_present())

    if problems:
        for p in problems:
            print(f"lint: {p}", file=sys.stderr)
        return 1

    print("lint: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

