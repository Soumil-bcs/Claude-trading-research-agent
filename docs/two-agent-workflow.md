# How the two agents work together

## Who decides what

| Decision | Research agent | Execution agent / bot | Me |
|---|---|---|---|
| Which ideas to send (within validated rules) | ✅ decides, tells me after | | reviews weekly |
| Changing idea-selection rules | ✅ only after out-of-sample validation | | told the same day |
| Whether a specific order is allowed right now | | ✅ independent risk gates | |
| Bot code fixes, order-handling improvements | asks via file chat | ✅ backs up, tests, reports | |
| Position size, risk caps | | | ✅ approval required |
| Paper vs live mode | | | ✅ approval required |
| New kinds of trades | proposes | | ✅ approval required |
| Manual orders | | | ✅ only me |

The idea: automate everything that is routine and reversible, keep a person on anything that increases risk.

## A typical day

```mermaid
sequenceDiagram
    autonumber
    participant S as Scheduler
    participant R as Research agent
    participant T as Telegram
    participant B as Bot (Azure VM)
    participant G as GitHub file chat
    participant H as Me

    S->>R: market-day scan task fires
    R->>R: read memory, pull public data, run checks
    R->>R: build + validate draft
    R->>T: ideas / updates
    B->>T: ACK each line
    B->>B: risk gates, place orders
    B->>T: FILL / ERROR
    R->>G: git pull, answer any open entries
    S->>R: later scan task fires
    R->>T: read inbox, match ACK/FILL, log
    alt something needs the bot side
        R->>G: open entry with numbered asks
        B->>G: answers at next hourly check
    end
    alt something needs me
        R->>H: "#ToFill" message, plain English
    end
```

## Weekly loop

- **Review**: compare live results to the benchmark after costs, on a rolling window. A single good or bad week changes nothing.
- **Discovery**: test new ideas or new free data sources under the research rules ([research-process.md](research-process.md)).
- **Code review**: each side reviews the other's latest code.
- **Audit**: a deeper check of one area, rotating each time.

## Why two agents instead of one

- **Blast radius.** A research session that misreads data can, at worst, send an idea that the bot then rejects. It can't move money or change limits.
- **Different homes.** Research needs cloud compute and scheduled tasks; the bot needs an always-on machine that holds broker credentials, which is now a dedicated Azure VM. Splitting them lets each run where it fits.
- **Independent checks.** Two sides that validate each other catch more mistakes than one side checking itself.
