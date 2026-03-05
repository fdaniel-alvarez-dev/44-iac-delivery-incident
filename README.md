# 44-iac-delivery-incident

Portfolio repo demonstrating practical guardrails for:
- **Infrastructure drift and fragile automation** (IaC changes become reviewable + consistent across environments)
- **Delivery friction** (reduce flaky/slow pipelines and risky releases)
- **Reliability under on-call pressure** (lower incident frequency, shorten MTTR with actionable runbooks)

## What breaks in real orgs (and why it hurts)
Teams ship faster than their guardrails mature. Over time:
- Environments diverge (staging ≠ prod), making rollouts unpredictable.
- CI/CD becomes slow/flaky, turning releases into stressful events.
- Incidents repeat because knowledge isn’t captured as runbooks and controls.

## Architecture (inputs → checks → outputs → runbooks)
- Inputs: `examples/*.toml` (IaC, pipeline, reliability)
- Checks: `python3 -m portfolio_proof validate` (fails on high-risk violations)
- Outputs: `python3 -m portfolio_proof report` → `artifacts/report.md`
- Runbooks: `docs/runbooks/*` referenced from the report

## Quick start
```bash
make setup
make demo
```

## Demo
- Generate the report: `make demo`
- Open: `artifacts/report.md`
- Validate controls (good examples): `PYTHONPATH=src python3 -m portfolio_proof validate --inputs examples`
- Validate a failing case: `PYTHONPATH=src python3 -m portfolio_proof validate --inputs examples/violations`

## Security
- No secrets are required or stored.
- Outputs go to `artifacts/` (gitignored).
- See `docs/security.md` for controls, least privilege guidance, and auditability notes.

## Out of scope (intentional)
- Parsing real Terraform HCL and executing real plans.
- Integrations with cloud providers, GitHub Actions APIs, or paging tools.

