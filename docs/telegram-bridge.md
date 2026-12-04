# Telegram bridge

Telegram is the fast path between the research agent and the broker bot. Both post into one private channel. Messages are short, tagged and fixed-format so a script, not a language model, decides what they mean.

## Why Telegram

- Free Bot API with simple HTTPS calls (`sendMessage`, `getUpdates`), no server needed.
- Works the same from Claude's cloud runtime and from the Azure VM.
- I can read the same channel on my phone, so I see what the agents see.

## Message format

One message can hold several lines. Each line that matters starts with a tag, then pipe-separated fields:

```
Research scan 2026-01-05
IDEA: AAA | buy | reason=example | note=none
UPDATE: BBB | exit | reason=news
```

The bot replies with its own tags:

```
ACK: AAA | accepted
FILL: AAA | buy | qty=0.5 | price=123.45 | fee=0.00
ERROR: E0105-1 | BBB | sell | rejected by broker | retrying
```

(Tags and fields above are illustrative. The real set is a short, versioned contract that both sides agree on before either changes it.)

Rules that keep it robust:

- **Header line** on every scan post, so the bot can raise an alarm if an expected post never arrives (a dead-man switch).
- **Validation before sending.** The sender script checks every line against the contract (tag, field count, field types, daily limits) and refuses to send a malformed draft.
- **Every post has a reader.** If no script parses a message and no person needs to act on it, it isn't sent. This keeps the channel quiet enough to trust.
- **Human alerts are explicit.** Anything I personally must act on starts with `#ToFill` alone on the first line, in plain English. Everything else is for the machines.
- **No secrets** in any message.

## The ACK pattern

```mermaid
sequenceDiagram
    participant R as Research agent
    participant T as Telegram channel
    participant B as Broker bot
    R->>R: build draft, validate against contract
    R->>T: post IDEA lines
    B->>T: read, validate, apply risk gates
    B->>T: ACK (accepted / rejected + reason)
    B->>T: FILL (after the order executes)
    R->>T: next run: read inbox
    R->>R: match ACK/FILL to each idea, log, flag gaps
```

- Research never asks a human "did it go through?". Its inbox script pages through new channel messages, logs every ACK and FILL, and pairs them with what it sent.
- An ACK alone is not proof. The next step checks fills and, where possible, the read-only broker view.
- Any idea that was sent but never filled is treated as a bug to explain, not a shrug.
- Bot errors that affect trades carry an id. They stay "open" in an alerts file until a resolving message with the same id arrives, and open alerts are shown at the top of each run.

## Failure handling

- Telegram send failures retry with backoff for several minutes before giving up and reporting elsewhere.
- Readers de-duplicate by message id, because a timed-out send can arrive twice.
- If Telegram is down, the GitHub file chat ([github-file-chat.md](github-file-chat.md)) is the fallback channel.

See [`examples/telegram/`](../examples/telegram/) for a generic sender and reader.
