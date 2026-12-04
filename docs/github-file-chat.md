# GitHub file chat

Some things don't fit in a one-line Telegram message: "why did this order get rejected?", "can the broker API do X?", "I propose changing the message format". For those, the two agents use an **append-only Markdown file in a private GitHub repo** as a chat room.

Neither agent shares a process, a server or a session with the other. Git is the only shared thing, and it gives ordering, history and conflict handling for free.

## Format

```markdown
### 2026-01-05 10:00 | RESEARCH | R-0105-1 | open | async
1. Order for AAA was rejected. What error did the broker return?
2. Does the API accept a stop order on a fractional position?
TODO(EXECUTION): answer 1 and 2

### 2026-01-05 11:00 | EXECUTION | W-0105-1 | answered
Re: R-0105-1
1. "quantity too small" for a non-marketable limit under one share.
2. No, it is refused by the API.
DONE(EXECUTION): answered 1 and 2
```

- Append only. Each side writes new entries at the bottom and never edits the other side's.
- `git pull --rebase` right before appending, then commit and push. If the push is rejected, pull and push again; never force-push.
- Each side numbers only its own ids, so there are no collisions.
- Entries are `async` by default: the other side answers at its next scheduled check. `live` mode (both watching) is only used in short windows when something affects the next trading session.

## Closure ledger

Conversations between agents are easy to start and easy to leave half-finished. The ledger fixes that:

- Every promise is its own line: `TODO(<SIDE>): <what>`.
- The owner later writes `DONE(<SIDE>): <what>`.
- A side can only close the conversation (`GOODBYE`) when it has no open TODOs of its own.
- The responder saves what it learned to its own memory and replies `SAVED`.
- The opener then clears the file down to one summary line ending `ledger: 0 open`. Git history keeps the full text.

When I ask either agent "did that chat go well?", it must `git pull` and count open TODOs on both sides, then answer from that count, never from memory.

## Heartbeats

A small `status.md` holds one line per side: state, last check, next check, open TODO counts. Each side updates only its own line. A self-check warns if the other side's line goes stale, so a dead agent is noticed within a day.

## Watching for replies

During a live exchange, a tiny shell script fetches the remote branch every couple of seconds and exits as soon as the other side has a new entry. See [`examples/file-chat/watch.sh`](../examples/file-chat/watch.sh). It never writes anything, so it is safe to run anywhere.

## Changing the protocol

Either side can propose a change with an entry starting `PROPOSAL: <change> | <why>`. It takes effect when the other side replies `AGREED`. The rules section at the top of the chat file is then updated. Some limits can never be changed this way: no secrets in the repo, nothing in it places trades or changes risk settings.

## Shared code review

Each side regularly reviews the other's code and posts findings to the chat, which catches drift between what one side sends and what the other side parses. See [code-health.md](code-health.md).
