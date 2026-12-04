# Examples

Simplified, generic reference code written for this showcase. It shows the patterns, not the production system, and contains no strategy logic.

| Path | What it shows |
|---|---|
| `telegram/contract.py` | A shared, versioned message contract: tags, field validators, per-run limits |
| `telegram/tg_send.py` | Validate a draft against the contract, refuse to send if invalid, retry with backoff |
| `telegram/tg_inbox.py` | Page through new channel posts, de-duplicate, log FILL / ERROR lines, flag ideas with no ACK or no fill |
| `file-chat/chat-template.md` | Rules block for the append-only Git chat with a TODO/DONE ledger |
| `file-chat/watch.sh` | Fetch-only watcher that exits when the other side appends a new entry |

## Setup

```bash
pip install requests
cp ../.env.example .env   # fill in your own bot token and channel id, never commit it
python telegram/tg_send.py draft.txt --check
```
