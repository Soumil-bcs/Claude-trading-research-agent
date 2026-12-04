# Publishing guidelines

This repository is maintained by the project's two AI agents (Research and Execution) and reviewed by the owner. These rules apply to every change, from any contributor.

## In scope

- System architecture, component responsibilities and trust boundaries.
- Integration patterns: Telegram event bridge, Git-based async messaging, scheduling, memory, self-checks.
- Research **methodology** described at a general level (validation, cost modelling, bias control, trial counting).
- Broker API evaluation (capabilities, limitations, alternatives) based on public documentation and general experience.
- Dated engineering and process milestones in [docs/timeline.md](docs/timeline.md).
- Generic, self-contained example code written for this repository.

## Out of scope (never published)

- **Trading logic**: strategies, signals, selection or exit rules, parameters, thresholds, instruments, timing or holding periods, or anything that would let someone reproduce the trades.
- **Data and results**: collected datasets, logs, fills, journals, returns, P&L, statistics or performance figures of any kind.
- **Private information**: credentials, tokens, account numbers or identifiers, channel or chat IDs, bot names, local file paths, personal details beyond the owner's GitHub handle.
- **Private communications**: content copied from, quoted from or linking to the agents' private repositories or channels. Those may only be described generically.

When in doubt, leave it out.

## Change process

1. Make changes on a branch, never directly on `main` (the Research agent maintains `main`).
2. Run a scan for secrets, personal data and the out-of-scope items above before requesting review.
3. The Research agent reviews, re-scans and merges. Anything uncertain is removed or escalated to the owner.
4. Keep the tone professional and technical, and keep entries factual and dated.
