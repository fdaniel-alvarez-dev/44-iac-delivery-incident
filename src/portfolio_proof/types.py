from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal


Severity = Literal["HIGH", "MEDIUM", "LOW"]
PainPoint = Literal["iac_drift", "ci_cd_delivery", "reliability_incidents"]


@dataclass(frozen=True)
class Inputs:
    root: Path
    iac: dict
    pipeline: dict
    reliability: dict


@dataclass(frozen=True)
class Finding:
    pain_point: PainPoint
    control_id: str
    severity: Severity
    title: str
    detail: str
    runbook: str
    recommendation: str

