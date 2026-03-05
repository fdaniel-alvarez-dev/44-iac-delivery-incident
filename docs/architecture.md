# Architecture

## Overview
This repo implements a small, deterministic validator + report generator to demonstrate how to:
- detect drift-prone IaC patterns,
- harden delivery pipelines with release guardrails,
- operationalize reliability via explicit incident and on-call controls.

### Data flow
1. **Inputs**: TOML files under `examples/`
2. **Checks**: stdlib-only Python loads TOML and evaluates control rules
3. **Output**: a single Markdown report (`artifacts/report.md`)
4. **Actions**: runbooks under `docs/runbooks/` linked from findings

## Threat model notes (high level)
### Assets
- Example configuration files (non-sensitive)
- Generated reports (should remain non-sensitive)
- Developer workstation environment

### Primary risks
- Accidental secrets in configs or artifacts
- “Cargo cult” guardrails copied without adaptation
- False confidence from shallow validation

### Controls in this repo
- `artifacts/` and `AGENTS.md` are gitignored
- Lint step scans for common secret indicators and placeholder text
- Validation is explicit about what it can/can’t prove (no HCL parsing)

