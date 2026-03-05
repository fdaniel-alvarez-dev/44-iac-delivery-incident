# Runbook: IaC drift and fragile automation

## When to use
- Environments differ unexpectedly (staging works, prod fails)
- Terraform/provider/tool versions aren’t consistent
- Reviews are hard because changes aren’t standardized

## Immediate steps
1. Compare environment manifests (versions, regions, module/provider pins).
2. Ensure a single “source of truth” for versions (lock files + explicit pins).
3. Require `plan` output review for all changes affecting production.

## Guardrails to implement
- Standardize versions across environments (Terraform + providers + modules).
- Add policy-as-code checks for “deny by default” risky patterns.
- Enforce drift checks in CI on a schedule and on PRs.

