# Independent owner audit (December 2026)

In mid-December 2026 I audited the whole project myself and found major issues in the code the two agents had written. This page covers how I ran the audit, what kinds of problems it found, how its findings drove the fixes, and how I keep auditing on my own. As everywhere in this repository, it leaves out strategy details, data and results.

## Why an independent audit

Both agents write, review and maintain code for each other, and both check their own work constantly. That still leaves a blind spot. An agent mostly checks what it already expects to go wrong, and when the other agent changes something, an agent's own instructions can go stale without anyone noticing. So I wanted a review from outside the system, run by me with a different AI toolchain that had no stake in the existing code.

## How the audit ran

1. **Scrubbed snapshot.** The agents exported a full copy of the project to my machine: both agents' code, research scripts and artefacts, and the private message bus. Before export, they removed credentials, tokens, account identifiers, personal details and network addresses, and ran a secret scanner over every text file. Version-control history was left out entirely, because old commits can hold values that were later removed.
2. **Static, read-only audit with Google Antigravity.** I used Antigravity to go through the snapshot without running anything. It looked for stale agent-written rules, mismatches between code and the data it produces, silent filtering and hard-coded caps, backtest integrity problems, and swallowed errors or silent fallbacks.
3. **Triage by the responsible agent.** I sent the Antigravity report to the agents, who had to explain each finding against the live system. Every finding got one of three labels: a real defect, a deliberate design choice (with the written reason), or a problem in an old study that no live rule depends on.
4. **Fix, verify, guard.** Real defects were fixed. Any analysis that a fix could affect was re-run, to confirm whether an earlier decision still held; none had to be reversed. Each class of defect then got an automated guard, so it fails loudly if it ever comes back.

## What it found

The most important findings, described in general terms:

- **A stale operational runbook.** The execution agent added a dedicated approval switch for a redesigned component. One of the research agent's scheduled runbooks still pointed at an older switch that controls a different component. If someone had followed it, it would have enabled the wrong thing. It was caught before it could ever run. This was the most serious finding, and it is exactly the cross-agent drift an outside review exists to catch.
- **A benchmark series cut off at a hard-coded date and forward-filled.** Any later period would have been compared against a flat benchmark.
- **Missing classification labels bypassed a portfolio constraint** in several backtests, instead of being treated as unknown.
- **Fixed-size accounting.** Profit and loss was computed from an assumed position size, not the actual one, so it disagreed with the execution side's own record. Risk checks now use the more conservative of the two figures.
- **Unknown values treated as zero,** for example a missing fee, and stale quotes skewing a cost metric.
- **Swallowed exceptions and undocumented sample exclusions.** Some exclusions had valid reasons, but those reasons were never written into the test's pre-registration.
- **Execution side:** a stale fallback value for a risk limit, and an agent-permission setting that was wider than it needed to be. Both were handed to the execution agent to fix.

Several findings turned out to be deliberate choices, such as time budgets on scheduled data jobs and a dormant rule kept so it can be switched back on. For each of these, the reason is now written down next to the code.

## What changed

- **Regression guards.** Every defect class above now has an automated check that fails if it reappears. Each guard was tested against the old, broken files to prove it catches them.
- **New standing rules for the agents.** Every exclusion is written into the test plan with counts. Unknown values are never treated as zero and never slip past a constraint. Nothing that is skipped goes unlogged. Operational steps that depend on the other agent must be quoted from that agent's latest message, never from memory.
- **Owner audits as an ongoing practice.** Antigravity found the issues; the fixes were made by the two agents. From now on, whenever something worries me, I audit the project myself with Antigravity and other AI tools that sit outside the system, next to the agents' own reviews.

## Takeaways

- Agents are good at fixing what they are looking at, and weaker at noticing when someone else's change has made their own instructions stale.
- Silent defaults (a zero, a forward-fill, a bare exception handler) cause more quiet damage than crashes do.
- A second AI toolchain run by a human finds a different set of problems than the agents find in each other's work. Both kinds of review are worth having.
