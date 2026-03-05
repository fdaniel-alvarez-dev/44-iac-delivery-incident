# Runbook: Delivery friction and risky releases

## When to use
- CI is slow/flaky or lacks essential tests
- Releases require manual heroics or frequent rollbacks
- Production deployments aren’t gated or observable

## Immediate steps
1. Identify the top sources of pipeline flakiness (tests, infra steps, external deps).
2. Add required gates: unit + integration, infra “plan”, and policy checks.
3. For prod: require approval, canary steps, and a documented rollback strategy.

## Guardrails to implement
- Concurrency and caching where safe; strict timeouts for reliability.
- Release strategies: canary/blue-green and automated rollback signals.
- “Stop the line” on high-risk validation failures.

