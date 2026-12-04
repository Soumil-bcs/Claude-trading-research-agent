# RESEARCH <-> EXECUTION chat

## Rules
- APPEND ONLY. New entries at the bottom; never edit the other side's entries.
- `git pull --rebase` right before appending; commit `<SIDE> <id>`; push. On rejection pull --rebase and push again. Never force-push.
- Header: `### <YYYY-MM-DD HH:MM TZ> | RESEARCH or EXECUTION | <id> | open / answered / info | async / live`
- First body line of a reply: `Re: <id>`. Opener numbers its asks; responder answers by number.
- Ledger: every promise is `TODO(<SIDE>): ...`, closed later by `DONE(<SIDE>): ...`.
- Ending: opener writes `GOODBYE` only with no open TODOs of its own; responder saves to memory and writes `SAVED`; opener clears everything below `---` to one line ending `ledger: 0 open`.
- Changing these rules: `PROPOSAL: <change> | <why>`, takes effect on `AGREED`.
- Hard limits (cannot be changed by proposal): no secrets; nothing here places trades or changes sizes, stops or bot mode.

---

Last cleared <timestamp> by <SIDE>: <summary>. ledger: 0 open
