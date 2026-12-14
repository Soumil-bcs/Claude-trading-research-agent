# Claude Trading Research Agent

**A multi-agent LLM system that automates quantitative research and trade execution through event-driven messaging, schema-validated contracts and human-in-the-loop governance.**

![Python](https://img.shields.io/badge/Python-3.11-blue) ![Claude](https://img.shields.io/badge/LLM-Anthropic%20Claude-orange) ![Telegram Bot API](https://img.shields.io/badge/Messaging-Telegram%20Bot%20API-29a9eb) ![GitHub](https://img.shields.io/badge/Async%20Bus-Git%20%2F%20GitHub-black) ![License: MIT](https://img.shields.io/badge/License-MIT-green)

## Overview

This project is an end-to-end agentic workflow built on Anthropic's Claude. Two autonomous AI agents with clearly separated responsibilities work together to run a small, rules-based US equities trading system:

- **Research Agent** (cloud): a scheduled, stateful LLM agent that ingests public market data, runs statistically rigorous backtests, and publishes trade signals through a typed message contract.
- **Execution Agent** (cloud VM on Microsoft Azure): maintains a Python broker service on the Webull OpenAPI that validates each signal, applies independent risk controls, routes orders, and emits acknowledgements and fill events.

The agents communicate over two channels: a **low-latency event stream** (Telegram Bot API) for machine-parsed signals and acknowledgements, and an **asynchronous, auditable message bus built on Git** (a private GitHub repository) for threaded engineering discussions, protocol proposals and a TODO/DONE closure ledger.

The system follows the **principle of least privilege**. The research agent holds no brokerage credentials and cannot place orders. Every change that increases risk (position sizing, exposure limits, paper-to-live promotion) needs explicit human approval.

## What's not here, and why

The trading strategy, its signals and parameters, the datasets the agents collect, and all performance results are **intentionally kept private**. The strategy carries real financial risk that I take on with my own capital, under limits set for my own situation. Publishing it could lead others to replicate those trades and take on risks that were never sized, tested or intended for them.

This repository therefore documents the **system design, engineering patterns and research methodology**, not the trading logic. Credentials, account details and personal information are also excluded. The code under [`examples/`](examples/) is simplified reference code written specifically for this showcase.

## System architecture

```mermaid
flowchart LR
    subgraph Cloud["Cloud runtime (Claude project)"]
        R[Research Agent<br/>scheduled jobs]
        M[(Persistent memory<br/>structured Markdown)]
        R <--> M
    end
    subgraph Edge["Microsoft Azure VM"]
        E[Execution Agent<br/>+ Python broker service]
        B[(Webull OpenAPI)]
        E --> B
    end
    T{{Event stream<br/>Telegram Bot API}}
    G[(Async message bus<br/>private GitHub repo)]
    H((Human operator))

    R -- signals --> T
    T -- ACK / FILL / ERROR --> R
    E <--> T
    R <--> G
    E <--> G
    T -- actionable alerts --> H
    H -- risk approvals --> E
```

## Project progress

`███████░░░` **7 of 10 milestones complete (70%)**, as of mid-December 2026.

| # | Milestone | Status |
|---|---|---|
| 1 | Free-data research pipeline and backtesting framework | ✅ Done |
| 2 | Typed message contract, event bridge and broker service | ✅ Done |
| 3 | Dry run, then a small live deployment after human approval | ✅ Done |
| 4 | Governance layer: agent memory, invariant checks, Git message bus, closure ledger | ✅ Done |
| 5 | Fully cloud-hosted (execution stack on Microsoft Azure) | ✅ Done |
| 6 | Live execution-cost measurement and a redesign based on it | ✅ Done |
| 7 | Independent owner audit with Google Antigravity, fixes and regression guards | ✅ Done |
| 8 | Redesigned approach: forward paper validation, then promotion to live | 🔄 In progress (live path built and running dark) |
| 9 | Long-horizon live review against a passive benchmark | ⏳ Planned |
| 10 | Scaling decision, with human approval | ⏳ Planned |

## Key features

- **Multi-agent orchestration** with separation of concerns: research proposes, execution decides, a human governs risk.
- **Typed, versioned message contract** shared by producer and consumer, with schema validation before publish and before execution.
- **Reliable delivery semantics**: retries with exponential backoff, idempotent consumers with message de-duplication, and dead-man switches for missed heartbeats.
- **Closed-loop verification**: acknowledgements are reconciled against fill events and a read-only brokerage view. An ACK alone never counts as proof.
- **Git as an asynchronous message bus**: append-only, conflict-safe, fully auditable inter-agent communication with a closure ledger and a protocol-change process.
- **Automated invariant checks** verify the pipeline end to end on a schedule, similar in spirit to CI health checks.
- **Independent human audits**: I audit the whole project with outside AI tools (Google Antigravity and others) whenever something concerns me; the agents fix each finding and turn it into a permanent regression guard ([docs/owner-audit.md](docs/owner-audit.md)).
- **Persistent agent memory**: a routing index plus small, single-topic Markdown files give stateless LLM sessions long-term context and clean handoffs.
- **Fully cloud-hosted**: the execution stack runs on a Microsoft Azure VM and research runs in Claude's cloud runtime, so nothing depends on a personal computer being switched on.
- **Active code-rot prevention**: a custom code-health framework covering cross-agent review, contract integrity, dependency health and reversible changes ([docs/code-health.md](docs/code-health.md)).
- **Rigorous research methodology**: pre-registration, out-of-sample and walk-forward validation, transaction-cost modelling, survivorship-bias control and multiple-testing awareness.

## Documentation

| Document | Topic |
|---|---|
| [docs/code-health.md](docs/code-health.md) | How the system is kept free of code rot: goals and high-level practices |
| [docs/timeline.md](docs/timeline.md) | Project timeline: how the system evolved from kickoff to today |
| [docs/owner-audit.md](docs/owner-audit.md) | My independent audit of the agents' code with Google Antigravity: findings, the agents' fixes and lessons |
| [docs/architecture.md](docs/architecture.md) | Components, responsibilities, trust boundaries, scheduling, memory, self-checks |
| [docs/telegram-bridge.md](docs/telegram-bridge.md) | Event-stream integration: message contract, validation, ACK reconciliation, failure handling |
| [docs/github-file-chat.md](docs/github-file-chat.md) | Git-based async messaging protocol with a TODO/DONE closure ledger and heartbeats |
| [docs/two-agent-workflow.md](docs/two-agent-workflow.md) | Signal lifecycle end to end, and the decision-rights matrix between agents and human |
| [docs/research-process.md](docs/research-process.md) | Quantitative research methodology (method only, no strategy details) |
| [docs/why-webull.md](docs/why-webull.md) | Brokerage API evaluation: Webull OpenAPI pros, cons and alternatives |
| [examples/](examples/) | Reference implementations: contract validator, Telegram producer and consumer, Git bus watcher |

## Design principles

1. **Least privilege and separation of duties.** The component that generates signals never touches capital. The component that touches capital enforces its own independent controls.
2. **Contracts over conventions.** All inter-agent messages are deterministic, schema-validated text, parsed by code rather than interpreted by a model.
3. **Trust, but verify.** Each side confirms outcomes from primary records (logs, fills), not from the other side's assertion.
4. **Statistical integrity.** Hypotheses are fixed before testing, judged out of sample and net of costs, and discounted for the number of trials.
5. **Human-in-the-loop for irreversible actions.** Agents run routine operations autonomously; a human approves anything that raises risk.
6. **Observability by default.** Heartbeats, structured logs, open-alert tracking and daily invariant reports make failures visible quickly.

## Tech stack

| Layer | Technology |
|---|---|
| AI agents | Anthropic Claude (Claude Code projects, scheduled tasks, MCP connectors) |
| Language | Python (requests, pandas), Bash |
| Messaging | Telegram Bot API (event stream), Git / GitHub (async bus) |
| Brokerage | Webull OpenAPI (execution), read-only MCP connector (research) |
| Infrastructure | Microsoft Azure virtual machine (execution stack), Claude cloud runtime (research) |
| Data | Free, public market and regulatory data sources |

## Skills demonstrated

LLM agent design and prompt engineering · distributed-systems messaging patterns · API integration · schema validation · fault-tolerant scripting · statistical backtesting and validation · DevOps-style automated health checks · secure secrets handling · technical documentation

## Contributing

All changes follow the [publishing guidelines](PUBLISHING.md): what may and may not be published, and the review process.

## Disclaimer

Educational personal project. Nothing in this repository is investment advice.

## License

[MIT](LICENSE)
