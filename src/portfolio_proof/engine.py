from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

from .rules import check_delivery, check_iac, check_reliability
from .types import Finding, Inputs


def _load_toml(path: Path) -> dict:
    with path.open("rb") as f:
        return tomllib.load(f)


def load_inputs(inputs_dir: Path) -> Inputs:
    if not inputs_dir.exists():
        raise FileNotFoundError(f"inputs directory not found: {inputs_dir}")

    iac = _load_toml(inputs_dir / "iac_manifest.toml")
    pipeline = _load_toml(inputs_dir / "pipeline.toml")
    reliability = _load_toml(inputs_dir / "reliability.toml")

    return Inputs(
        root=inputs_dir,
        iac=iac,
        pipeline=pipeline,
        reliability=reliability,
    )


def run_checks(inputs: Inputs) -> list[Finding]:
    findings: list[Finding] = []
    findings.extend(check_iac(inputs))
    findings.extend(check_delivery(inputs))
    findings.extend(check_reliability(inputs))
    return sorted(findings, key=lambda f: ({"HIGH": 0, "MEDIUM": 1, "LOW": 2}[f.severity], f.control_id))

