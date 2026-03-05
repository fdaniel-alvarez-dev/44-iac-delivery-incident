from __future__ import annotations

from .types import Finding, Inputs


def check_iac(inputs: Inputs) -> list[Finding]:
    iac = inputs.iac
    findings: list[Finding] = []

    required_version = (iac.get("iac") or {}).get("required_version", "")
    if not required_version:
        findings.append(
            Finding(
                pain_point="iac_drift",
                control_id="IAC-001",
                severity="HIGH",
                title="Terraform version is not pinned",
                detail="Unpinned tooling increases drift and makes failures environment-dependent.",
                runbook="docs/runbooks/iac-drift.md",
                recommendation="Pin the Terraform version and enforce it in CI.",
            )
        )

    lockfile_present = bool((iac.get("iac") or {}).get("lockfile_present", False))
    if not lockfile_present:
        findings.append(
            Finding(
                pain_point="iac_drift",
                control_id="IAC-002",
                severity="HIGH",
                title="Provider lockfile is missing",
                detail="Without lockfiles, provider selections can vary and break reproducibility.",
                runbook="docs/runbooks/iac-drift.md",
                recommendation="Commit provider lockfiles and verify them in CI.",
            )
        )

    envs = iac.get("environments") or {}
    if not envs:
        findings.append(
            Finding(
                pain_point="iac_drift",
                control_id="IAC-003",
                severity="HIGH",
                title="No environments defined",
                detail="A shared manifest helps enforce consistency across dev/staging/prod.",
                runbook="docs/runbooks/iac-drift.md",
                recommendation="Define environment baselines and validate invariants across them.",
            )
        )
        return findings

    # Drift heuristics: region, providers_hash, and module versions should match between staging and prod.
    def _env_get(name: str) -> dict:
        v = envs.get(name) or {}
        if not isinstance(v, dict):
            return {}
        return v

    dev = _env_get("dev")
    staging = _env_get("staging")
    prod = _env_get("prod")

    for key in ["region", "providers_hash"]:
        s = staging.get(key)
        p = prod.get(key)
        if s and p and s != p:
            findings.append(
                Finding(
                    pain_point="iac_drift",
                    control_id="IAC-010",
                    severity="HIGH",
                    title=f"Environment drift detected for `{key}` (staging vs prod)",
                    detail=f"staging={s!r} vs prod={p!r}. Drift makes rollouts risky and hard to debug.",
                    runbook="docs/runbooks/iac-drift.md",
                    recommendation=f"Standardize `{key}` across environments or document/automate the intended difference.",
                )
            )

    s_mods = (staging.get("module_versions") or {}) if isinstance(staging.get("module_versions"), dict) else {}
    p_mods = (prod.get("module_versions") or {}) if isinstance(prod.get("module_versions"), dict) else {}
    if s_mods and p_mods and s_mods != p_mods:
        findings.append(
            Finding(
                pain_point="iac_drift",
                control_id="IAC-011",
                severity="HIGH",
                title="Module version drift detected (staging vs prod)",
                detail=f"staging={s_mods!r} vs prod={p_mods!r}. Different modules drive different behavior.",
                runbook="docs/runbooks/iac-drift.md",
                recommendation="Pin module versions consistently and review changes via PRs and plans.",
            )
        )

    plan_review_required = bool((iac.get("iac") or {}).get("plan_review_required", False))
    if not plan_review_required:
        findings.append(
            Finding(
                pain_point="iac_drift",
                control_id="IAC-020",
                severity="MEDIUM",
                title="Terraform plan review is not required",
                detail="Skipping plan review increases the chance of unintended infra changes reaching production.",
                runbook="docs/runbooks/iac-drift.md",
                recommendation="Require plan output review and approvals for production changes.",
            )
        )

    policy_as_code = bool((iac.get("iac") or {}).get("policy_as_code", False))
    if not policy_as_code:
        findings.append(
            Finding(
                pain_point="iac_drift",
                control_id="IAC-021",
                severity="MEDIUM",
                title="Policy-as-code is not enabled",
                detail="Policy checks prevent known risky patterns from being merged/deployed.",
                runbook="docs/runbooks/iac-drift.md",
                recommendation="Add policy-as-code checks for least privilege and safe defaults.",
            )
        )

    return findings


def check_delivery(inputs: Inputs) -> list[Finding]:
    pipeline = inputs.pipeline
    findings: list[Finding] = []

    stages = pipeline.get("stages") or []
    stage_names = {s.get("name") for s in stages if isinstance(s, dict)}

    required = {
        "unit_tests": "Delivery quality gate missing: unit tests",
        "integration_tests": "Delivery quality gate missing: integration tests",
        "terraform_plan": "Delivery guardrail missing: terraform plan stage",
    }

    for name, title in required.items():
        if name not in stage_names:
            findings.append(
                Finding(
                    pain_point="ci_cd_delivery",
                    control_id="DEL-001",
                    severity="HIGH",
                    title=title,
                    detail=f"Stage `{name}` is absent. Missing gates increase release risk and rollback rates.",
                    runbook="docs/runbooks/delivery-guardrails.md",
                    recommendation="Add required test and infra validation stages and make them blocking.",
                )
            )

    for stage in stages:
        if not isinstance(stage, dict):
            continue
        name = stage.get("name", "<unknown>")
        required_flag = bool(stage.get("required", False))
        timeout = int(stage.get("timeout_minutes", 0) or 0)
        if required_flag and timeout <= 0:
            findings.append(
                Finding(
                    pain_point="ci_cd_delivery",
                    control_id="DEL-010",
                    severity="MEDIUM",
                    title=f"Stage `{name}` is required but has no timeout",
                    detail="Unbounded stages cause stuck pipelines and delivery delays.",
                    runbook="docs/runbooks/delivery-guardrails.md",
                    recommendation="Add reasonable timeouts and retry policies for stability.",
                )
            )

    release = pipeline.get("release") or {}
    rollback = (release.get("rollback_strategy") or "").strip()
    if not rollback:
        findings.append(
            Finding(
                pain_point="ci_cd_delivery",
                control_id="DEL-020",
                severity="HIGH",
                title="No rollback strategy defined",
                detail="Without a rollback plan, incidents caused by releases last longer and are riskier to mitigate.",
                runbook="docs/runbooks/delivery-guardrails.md",
                recommendation="Define automated rollback triggers and a tested rollback procedure.",
            )
        )

    if "approval_prod" not in stage_names:
        findings.append(
            Finding(
                pain_point="ci_cd_delivery",
                control_id="DEL-030",
                severity="MEDIUM",
                title="No explicit production approval gate",
                detail="Protected environments reduce accidental deployments and enforce change management.",
                runbook="docs/runbooks/delivery-guardrails.md",
                recommendation="Add an approval gate for production changes and protect the environment.",
            )
        )

    if "deploy_canary" not in stage_names:
        findings.append(
            Finding(
                pain_point="ci_cd_delivery",
                control_id="DEL-031",
                severity="MEDIUM",
                title="No canary deployment stage",
                detail="Canaries reduce blast radius and provide faster feedback before full rollout.",
                runbook="docs/runbooks/delivery-guardrails.md",
                recommendation="Add a canary step with clear success metrics and automatic halt on regression.",
            )
        )

    return findings


def check_reliability(inputs: Inputs) -> list[Finding]:
    rel = inputs.reliability
    findings: list[Finding] = []

    owners = (rel.get("service") or {}).get("owners") or []
    if not owners:
        findings.append(
            Finding(
                pain_point="reliability_incidents",
                control_id="REL-001",
                severity="HIGH",
                title="Service has no explicit owners",
                detail="Lack of ownership slows incident response and increases MTTR.",
                runbook="docs/runbooks/incident-response.md",
                recommendation="Define a clear owning team/contact and include it in alert routing.",
            )
        )

    slo = rel.get("slo") or {}
    target = float(slo.get("availability_target", 0) or 0)
    if target and target < 0.99:
        findings.append(
            Finding(
                pain_point="reliability_incidents",
                control_id="REL-010",
                severity="MEDIUM",
                title="Availability SLO target is low",
                detail=f"availability_target={target}. Low targets may hide reliability issues until they are severe.",
                runbook="docs/runbooks/incident-response.md",
                recommendation="Set an SLO that reflects user expectations and define error-budget actions.",
            )
        )

    error_budget_policy = (slo.get("error_budget_policy") or "").strip()
    if not error_budget_policy:
        findings.append(
            Finding(
                pain_point="reliability_incidents",
                control_id="REL-011",
                severity="HIGH",
                title="No error budget policy defined",
                detail="Without an error budget policy, teams don’t have a clear rule for slowing releases when reliability is degraded.",
                runbook="docs/runbooks/incident-response.md",
                recommendation="Define an error budget policy (e.g., freeze releases on burn) and enforce it.",
            )
        )

    oncall = rel.get("oncall") or {}
    rotation = (oncall.get("rotation") or "").strip()
    if not rotation:
        findings.append(
            Finding(
                pain_point="reliability_incidents",
                control_id="REL-020",
                severity="HIGH",
                title="On-call rotation is not defined",
                detail="Undefined on-call makes paging and escalation unreliable during incidents.",
                runbook="docs/runbooks/incident-response.md",
                recommendation="Define a primary/secondary rotation and ensure it is staffed and documented.",
            )
        )

    alerts = rel.get("alerts") or []
    for alert in alerts:
        if not isinstance(alert, dict):
            continue
        sev = (alert.get("severity") or "").strip().lower()
        has_runbook = bool(alert.get("has_runbook", False))
        if sev in {"critical", "high"} and not has_runbook:
            findings.append(
                Finding(
                    pain_point="reliability_incidents",
                    control_id="REL-030",
                    severity="HIGH",
                    title=f"Alert `{alert.get('name','<unknown>')}` lacks a runbook",
                    detail="High-severity alerts without runbooks create guesswork during incidents and increase MTTR.",
                    runbook="docs/runbooks/incident-response.md",
                    recommendation="Add a runbook link with step-by-step triage and mitigation actions.",
                )
            )

    im = rel.get("incident_management") or {}
    if not bool(im.get("severity_policy", False)):
        findings.append(
            Finding(
                pain_point="reliability_incidents",
                control_id="REL-040",
                severity="MEDIUM",
                title="No incident severity policy enabled",
                detail="A severity policy makes escalation and comms predictable under pressure.",
                runbook="docs/runbooks/incident-response.md",
                recommendation="Adopt a severity matrix and train on it during drills.",
            )
        )
    if not bool(im.get("postmortems_required", False)):
        findings.append(
            Finding(
                pain_point="reliability_incidents",
                control_id="REL-041",
                severity="MEDIUM",
                title="Postmortems are not required",
                detail="Without postmortems, repeat incidents become common and learning is lost.",
                runbook="docs/runbooks/incident-response.md",
                recommendation="Require blameless postmortems for significant incidents with tracked follow-ups.",
            )
        )

    status_minutes = int(im.get("status_updates_minutes", 0) or 0)
    if status_minutes <= 0:
        findings.append(
            Finding(
                pain_point="reliability_incidents",
                control_id="REL-042",
                severity="LOW",
                title="Status update cadence is not defined",
                detail="A fixed cadence reduces confusion and improves stakeholder communication.",
                runbook="docs/runbooks/incident-response.md",
                recommendation="Set a status update interval (e.g., every 30 minutes) and assign a comms owner.",
            )
        )

    return findings

