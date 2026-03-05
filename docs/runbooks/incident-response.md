# Runbook: Incident response and MTTR reduction

## When to use
- Repeated incidents with the same failure mode
- On-call escalations lack clear ownership or actionability
- Alerts fire without runbooks or severity policy

## Immediate steps
1. Triage severity using a written policy (impact, scope, urgency).
2. Stabilize service (rollback, feature flag, rate limit, or failover).
3. Communicate: status updates with a known cadence and owners.

## After the incident
- Write a blameless postmortem with concrete follow-ups.
- Add/refresh runbooks and automate the top manual steps.
- Track reliability via SLOs and error budgets.

