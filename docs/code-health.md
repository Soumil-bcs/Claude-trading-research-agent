# Code health: keeping an AI-maintained system from rotting

Two AI agents maintain two separate codebases that must keep agreeing with each other, and both change often. Left alone, that setup drifts: stale scripts, silent contract mismatches, outdated dependencies, and rules that no longer match the code. I designed a code-health framework to stop this. This page describes **what it achieves**. The specific mechanisms, schedules and enforcement rules are my own design and are kept private; I'm happy to walk through them in an interview.

## Goals

| Risk | What the framework guarantees |
|---|---|
| Contract drift between agents | Both sides stay provably in sync on the message format, and a change can't land on one side unnoticed |
| Silent breakage | Pipeline-level problems surface within a day, without a human looking for them |
| Dependency decay | Every external dependency has an owner and a known health status |
| Rules vs. code divergence | Documented behaviour and actual behaviour can't quietly drift apart |
| Outside change (APIs, data sources) | Upstream changes are noticed before they cause failures |
| Accumulated clutter | Stale code and one-off artefacts are retired on a schedule, not left to pile up |
| "Memory rot" in the agents | Agents never act on outdated notes about the system |
| Risky live changes | Changes to production code and infrastructure are always reversible |

## Practices (high level)

- **Cross-agent code review.** Each agent regularly reviews the other agent's code, and findings are tracked to closure in the shared ledger.
- **A single, versioned interface contract** governs everything the two sides exchange.
- **Automated invariant checks** verify the system end to end on a schedule, with safeguards that stop checks from being weakened over time.
- **Dependency health tracking** on both sides.
- **Upstream monitoring** of the broker API and data sources.
- **Rotating deep audits and cleanup sweeps**, plus event-triggered audits after significant changes.
- **Independent owner audits** with outside AI tools, run whenever something concerns me (see [owner-audit.md](owner-audit.md)), whose findings become permanent regression guards.
- **Procedures and agent memory treated like code**: versioned and kept deliberately small.
- **Staged, reversible changes** for live code and infrastructure, including the migration of the execution stack to Microsoft Azure.

## Results

- Contract mismatches are caught in review rather than as failed orders.
- Infrastructure moved to the cloud with a verified side-by-side cut-over and a rollback path.
- Fresh agent sessions start from current, accurate context instead of stale hand-off notes.
