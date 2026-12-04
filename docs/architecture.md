# Architecture

## Components

| Component | Runs where | Does | Never does |
|---|---|---|---|
| Research agent (Claude) | Cloud, on scheduled tasks | Collects public data, tests ideas, writes trade ideas and updates, reviews results weekly | Hold broker keys, place or change orders |
| Execution agent (Claude) | Cloud VM (Microsoft Azure) | Maintains the broker bot, answers questions about fills and order behaviour, fixes bot issues | Invent trade ideas |
| Broker bot (Python) | Cloud VM (Microsoft Azure) | Reads tagged messages, applies risk gates, places and cancels orders, posts ACK / FILL / ERROR | Accept anything that fails validation |
| Telegram channel | Telegram | Fast, structured, one-line messages between both sides | Carry secrets |
| File chat repo | Private GitHub repo | Threaded async questions, proposals and a to-do ledger between the agents | Place trades |
| Read-only broker connector | Research sessions | Lets research see live quotes, positions and balances to check its own work | Place orders (no order endpoints) |
| Project memory | Markdown files | Standing rules, current state, open items, rejected ideas | Store credentials or account identifiers |

## Execution agent design

The execution side treats every incoming signal as untrusted input: the broker service validates it, re-checks all of its own risk gates at the moment of placement, and confirms the outcome from the broker's records before reporting a fill. The Claude agent that maintains it changes code only through backed-up, offline-tested, planned restarts, and anything that raises risk (sizes, caps, going live) waits for a typed human approval.

## Trust boundaries

```mermaid
flowchart TB
    subgraph NoKeys["No broker credentials"]
        R[Research agent]
        RO[Read-only connector]
    end
    subgraph Keys["Holds broker credentials"]
        BOT[Broker bot]
    end
    subgraph Human["Human approval"]
        H((Me))
    end
    R -->|"ideas (validated format)"| BOT
    BOT -->|"independent risk gates"| BROKER[(Broker)]
    H -->|"size, caps, paper/live switch"| BOT
    R -.->|view only| RO
```

- Credentials live only in the bot's environment file on the execution VM, never in either repository. Neither agent prints, stores or commits them.
- Research can change *which* ideas it sends (once they pass its validation rules) but cannot change *how much* is at risk. Limits are enforced on the execution side, so a bad research message can't exceed them.
- Every message is plain text that a script validates before acting. Anything malformed is rejected and reported, not guessed at.

## Scheduling

The research agent's jobs are cloud scheduled tasks. Procedures are kept as versioned runbooks, so the agent can improve its own procedures with changes reviewable in history. Typical jobs:

- Market-day scans that publish ideas and updates.
- A daily watchdog that runs self-check scripts and flags anything stale or inconsistent.
- A weekly review of results against a benchmark.
- A weekly discovery session for new ideas and new free data sources.
- Periodic deep audits that rotate across areas (statistics, execution costs, pipeline health, hygiene).

## Memory

Sessions are short-lived, so continuity comes from files:

- A small index file loads at startup with hard rules and a routing table ("for topic X, read file Y").
- Small single-topic files (rules, current state, broker facts, open verifications), kept deliberately compact and current.
- When a working session gets long, it writes its open items to the state file and a fresh session continues from there.

## Self-checks

Automated invariant checks run on a schedule and verify the pipeline end to end, from published ideas through to reconciled fills, plus data freshness and rule/code consistency. See [code-health.md](code-health.md).
