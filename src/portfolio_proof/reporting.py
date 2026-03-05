from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone

from .types import Finding, Inputs


PAIN_POINT_TITLES = {
    "iac_drift": "Infrastructure drift and fragile automation",
    "ci_cd_delivery": "Delivery friction and risky releases",
    "reliability_incidents": "Reliability under real on-call pressure",
}


def _md_escape(text: str) -> str:
    return text.replace("\n", " ").strip()


def render_report(inputs: Inputs, findings: list[Finding]) -> str:
    by_pain: dict[str, list[Finding]] = defaultdict(list)
    for f in findings:
        by_pain[f.pain_point].append(f)

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
    lines: list[str] = []
    lines.append("# Portfolio Proof Report")
    lines.append("")
    lines.append(f"- Generated: `{now}`")
    lines.append(f"- Inputs: `{inputs.root}`")
    lines.append("")

    high = sum(1 for f in findings if f.severity == "HIGH")
    med = sum(1 for f in findings if f.severity == "MEDIUM")
    low = sum(1 for f in findings if f.severity == "LOW")
    lines.append("## Summary")
    lines.append("")
    lines.append(f"- Findings: **{high} HIGH**, **{med} MEDIUM**, **{low} LOW**")
    lines.append("- Purpose: make changes reviewable, releases safer, and incidents boring.")
    lines.append("")

    lines.append("## Findings (mapped to pain points)")
    lines.append("")
    for key in ["iac_drift", "ci_cd_delivery", "reliability_incidents"]:
        title = PAIN_POINT_TITLES[key]
        group = by_pain.get(key, [])
        lines.append(f"### {title}")
        lines.append("")
        if not group:
            lines.append("- No findings.")
            lines.append("")
            continue
        for f in group:
            lines.append(f"- **{f.severity}** `{f.control_id}` — {_md_escape(f.title)}")
            lines.append(f"  - Detail: {_md_escape(f.detail)}")
            lines.append(f"  - Recommendation: {_md_escape(f.recommendation)}")
            lines.append(f"  - Runbook: `{f.runbook}`")
        lines.append("")

    lines.append("## Validation result")
    lines.append("")
    if high:
        lines.append("- Status: **FAIL** (HIGH severity violations present)")
        lines.append("- Next: run `python3 -m portfolio_proof validate --inputs examples/violations` to see failure mode and compare fixes.")
    else:
        lines.append("- Status: **PASS** (no HIGH severity violations)")
        lines.append("- Next: treat MEDIUM/LOW as backlog items; keep the guardrails enforced in CI.")
    lines.append("")

    lines.append("## Notes")
    lines.append("")
    lines.append("- This tool validates a **manifest model** (TOML) to keep the demo deterministic and stdlib-only.")
    lines.append("- In real systems, the same controls are enforced via CI policies, Terraform plan checks, and production change management.")
    lines.append("")
    return "\n".join(lines)

