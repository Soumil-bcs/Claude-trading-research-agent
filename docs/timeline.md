# Project timeline

How the system evolved from an idea into a two-agent, production-style pipeline. Entries describe engineering and process milestones only; strategy details, data and results are intentionally omitted (see the README for why).

```mermaid
timeline
    title Claude Trading Research Agent
    Oct 2026 : Project kickoff
             : Literature and community research
             : First free-data pipelines and backtests
    Early Nov 2026 : Telegram event bridge and message contract
                   : Execution agent and broker service on Webull OpenAPI
                   : Live API capability testing and independent risk gates
                   : Dry run, then small live deployment after human approval
    Mid Nov 2026 : Memory architecture redesign
                 : Daily invariant checks
                 : Git-based async message bus between agents
                 : Watchdog, structured error reporting and config drift checks
    Late Nov 2026 : Closure ledger and async-first protocol
                  : Shared code branch with cross-agent review
                  : Rolling deep-audit program
    Early Dec 2026 : Execution-cost analysis drives a redesign in forward paper testing
                   : Public showcase repository
                   : Execution stack migrated to Microsoft Azure
    Mid Dec 2026 : Owner's independent code audit with Google Antigravity
                 : Fixes locked in by automated regression guards
                 : Redesigned component built and running dark behind its own approval switch
                 : Redesigned component promoted to live on the owner's decision
                 : Message-bus response-time guard and backward-compatible contract versioning
```

## Phase 1: Discovery (October 2026)

- **Project kickoff.** Set up a Claude project as a persistent research workspace with shared files and scheduled jobs.
- **Literature and community review.** The research agent surveyed academic papers, practitioner write-ups and online community claims to build a list of testable hypotheses.
- **Data engineering on free sources.** Built Python ingestion for public market, options and regulatory data with caching, request spacing, retries and stale-data fallbacks.
- **Backtesting framework.** First backtests with explicit transaction-cost modelling and out-of-sample splits.

## Phase 2: From research to execution (early November 2026)

- **Telegram event bridge.** Designed a tagged, pipe-delimited message contract; built a validating producer (refuses malformed drafts) and an idempotent consumer (de-duplicates, logs ACK / FILL / ERROR).
- **Execution agent.** A second Claude project took ownership of a Python broker service on a local workstation using the Webull OpenAPI, with its own independent risk gates.
- **Capability testing without a sandbox.** Order types and API behaviour were mapped with minimal-size live orders, and unsupported features were documented and worked around in the bot.
- **Kill switch first.** The broker service started in dry-run mode behind a lock file that is re-read before every order, so a human can stop all new real orders instantly without restarting anything.
- **Independent risk gates.** The execution side enforces its own per-order, per-day and total-exposure caps, a cumulative loss backstop that pauses new entries until a human resumes it, and a cash guard. Every gate is re-checked at the moment of order placement, not only when a signal arrives.
- **Preview is not proof.** Capability tests showed that the broker's order-preview endpoint accepts orders that are later refused at placement, so every capability claim in the bot is backed by a real (minimal-size) order, never by a preview alone.
- **Dry run, then live.** The pipeline ran end to end in dry-run mode, then as a minimal live trial, then fully live, each step gated by a typed human approval.

## Phase 3: Reliability and observability (mid November 2026)

- **Code and process audits.** First full audit of scripts, rules and memory, with every finding tracked to closure.
- **Memory architecture.** Replaced long hand-off notes with a structured, compact memory design, so fresh sessions load only what they need.
- **Signal-to-noise policy.** Every channel message must have a machine reader or a human action; everything else was removed.
- **Daily invariant checks.** Automated end-to-end self-checks of the pipeline, designed so they can't quietly be weakened over time.
- **Survivorship-bias control.** Stock-level research moved to a point-in-time universe, including companies that later left the index.
- **Execution watchdog.** A scheduled watchdog checks the bot's heartbeat, restarts a hung or dead process, and alerts on unexpected downtime. A single-instance lock prevents duplicate bots, and planned restarts follow a flag-file protocol so they don't raise false alarms.
- **Structured error reporting.** Errors go out as one-line `#ERROR` messages with a unique id and an explicit resolved / not-resolved status, closed later by the same id. A dead-man switch alerts when expected research signals don't arrive.
- **Defensive order handling.** The bot fetches a fresh quote before every order, retries once on specific known refusal codes, and falls back to a simpler order path the same day if an optimised one is refused.
- **Config drift checks.** At every start and reload the bot lints its configuration and compares limits against the human-agreed values, alerting the human if they differ.
- **Git-based async message bus.** Launched an append-only Markdown chat in a private repository so the two agents can hold threaded, auditable conversations without a human relaying messages.

## Phase 4: Governance and engineering maturity (late November 2026)

- **Closure ledger.** Every inter-agent promise is a `TODO(SIDE)` line that must be matched by a `DONE(SIDE)` before a conversation can close.
- **Async-first protocol.** Conversations default to asynchronous; live exchanges are reserved for short windows when something affects the next session.
- **Data-gap hunting.** A weekly routine searches for legitimate free alternatives whenever a data source is blocked, which added several new historical datasets.
- **Multiple-testing discipline.** A running count of every idea tested, a fixed PASS / UNCERTAIN / FAILED labelling rule and a rejected-ideas ledger with re-test triggers.
- **Validated rule retirement.** A risk overlay was retired after it failed out-of-sample validation, showing the process removes rules as readily as it adds them.
- **Cross-agent code review.** The two agents began reviewing each other's code to catch contract drift (part of the code-health framework).
- **Procedures as code.** Scheduled-job procedures became versioned runbooks the agent maintains itself.
- **Change management for live code.** Every bot change is backed up with a rollback path, tested offline before it is applied, and applied only through a planned restart. A weekly read-only audit ranks the bot's weakest points; fixes wait for human approval.
- **Automated test suites.** New execution features ship with offline test suites, and new order kinds are first exercised through preview-only calls that never reach an order endpoint.
- **Credential lifecycle.** Verified that the broker SDK renews its own session token while the service runs, so the bot needs a one-time two-factor approval per machine rather than recurring manual logins.
- **Rolling deep audits.** Periodic audits rotate across statistics, execution cost, pipeline health and hygiene, and each audit schedules the next.

## Phase 5: Measuring reality (December 2026)

- **Execution-cost analysis.** Live fills were reconciled against official prices and quotes. The measured costs drove a design change that is now in forward paper testing before any live switch.
- **Paper book alongside live.** A redesigned approach runs as a simulated book inside the execution service, next to the live one. Its fills are tagged and kept out of live performance pairing, so paper and live results never mix.
- **Migration to Microsoft Azure.** The execution stack (broker service, its schedulers, the inter-agent chat jobs and the execution agent's sessions) moved from a home computer to a dedicated Azure virtual machine. The cut-over was staged: the new VM ran side by side, live behaviour was verified, and the previous host was kept as a rollback until the switch was confirmed. The whole system is now cloud-hosted.
- **Order-path hardening.** A joint code audit by both agents led to confirm-before-resend for orders whose outcome is unknown, rate-limit-aware retries on broker calls, a single-instance guard with alerting, exits that keep working under a dry-run lock, a freeze on new entries after any state-load failure until the broker's records are reconciled, and an offline regression suite that runs before every deploy.
- **Self-maintaining operations.** The shared message log between the agents now compacts itself on every check, carrying unfinished commitments forward, and the last data job that needed the home computer moved to a public archive in the cloud, so the home machine is no longer needed for any scheduled work.
- **Heartbeats everywhere.** Each agent refreshes a status line on every run, and staleness alerts fire automatically.
- **Public showcase.** This repository: a sanitized write-up of the architecture and methodology.
- **Old host retired.** Once the Azure deployment was confirmed stable, the previous host was decommissioned.

## Phase 6: Independent audit and promotion readiness (mid-December 2026)

- **Owner's independent audit.** I audited the entire project myself, using Google Antigravity on a scrubbed snapshot of both agents' code and artefacts, and found major issues in the agents' code. The most serious was a stale runbook step that would have enabled the wrong component. The agents triaged each finding and fixed the real defects themselves, re-verified the results, and added an automated regression guard for every defect class. I now re-audit with Antigravity and other outside AI tools whenever something concerns me. Details are in [owner-audit.md](owner-audit.md).
- **Scrubbed full-project export.** The agents can now produce a complete, secret-scanned copy of the project, without version-control history, for outside review.
- **Pre-registered promotion rule.** The redesigned approach has a written promotion rule, fixed in advance, for moving from paper to live. I pre-approved the outcome, but the final switch still happens on the execution side, only on my direct instruction.
- **Live path built dark.** The execution agent built and tested the redesigned approach's live order path. It runs dark behind its own approval switch, with separate position tracking so it can't interfere with the live book.
- **Automatic post-trade review.** Every closed trade is automatically checked against market and news context, and the explanation is recorded in the journal.
- **Human-assisted literature retrieval.** When a public research archive sits behind a bot check, the agents never try to get around it. I complete the check myself in a supervised browser session, the agent collects the abstracts, and all temporary files are deleted afterwards.

## Phase 7: Promotion and live hardening (mid-December 2026)

- **Promotion to live.** After forward paper validation against its pre-registered rule, the redesigned approach was switched live on my direct decision. The previous live component was moved back to dry run in the same step, so only one approach trades real money at a time.
- **Backward-compatible contract versioning.** The typed message contract between the agents gained new optional fields. Each change bumps the contract version on the shared code branch, both sides add parser tests first, and old-format messages stay valid.
- **Message-bus response-time guard.** A daily invariant now flags any open request from the other agent that has waited too long for an answer, and an extra scheduled check closes the longest gap between reviews. Urgent requests use a separate notification path.
- **Journal integrity guard.** The post-trade journal now pairs each exit only with an entry of the same mode (live with live, simulated with simulated), with an invariant that fails if that rule is ever removed. A cross-mode pairing defect was found and fixed by the agents' own daily watchdog.
- **Data-source fallbacks.** When a public data endpoint started refusing cloud requests, the affected checks switched to equivalent official or free sources automatically and log that they did so, instead of silently skipping.

---

*This timeline is updated when the project reaches a significant engineering or process milestone.*
