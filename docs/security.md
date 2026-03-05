# Security

## Principles
- **No secrets in the repo**: treat everything committed as public.
- **Least privilege by default**: for CI, use scoped tokens and short-lived credentials (OIDC when available).
- **Auditability**: changes should be reviewable (PRs, code owners, and explicit approvals for production).

## Secrets handling
- Never store `.env*`, keys, Terraform state, or credential files.
- Generated outputs go to `artifacts/` (gitignored) and should contain only sanitized data.

## CI/CD controls (recommended)
- Mandatory code review for infra changes
- Separate plan/apply permissions; apply only from protected branches
- Artifact retention and immutable build provenance where supported

## What this repo does not do
- It does not connect to cloud providers or store any credentials.
- It does not create resources or run Terraform.

