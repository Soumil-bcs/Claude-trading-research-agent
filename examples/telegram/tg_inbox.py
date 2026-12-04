"""Read new channel messages, log the replies, and match them to what was sent.

The research side never asks a human whether something went through. It reads
ACK / FILL / ERROR lines itself, logs them, and reports gaps.

usage: python tg_inbox.py
"""
import csv
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import requests

from contract import parse_line

API = "https://api.telegram.org/bot{token}/{method}"
STATE = Path("state.json")          # last processed update id + ideas we sent
FILLS = Path("fills.csv")
ALERTS = Path("alerts.csv")


def load_state() -> dict:
    return json.loads(STATE.read_text()) if STATE.exists() else {"offset": 0, "sent": {}, "seen": []}


def fetch_updates(offset: int) -> list[dict]:
    """Page through getUpdates until no new updates remain."""
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    updates = []
    while True:
        r = requests.get(API.format(token=token, method="getUpdates"),
                         params={"offset": offset, "timeout": 0, "allowed_updates": '["channel_post"]'},
                         timeout=30).json()
        batch = r.get("result", [])
        if not batch:
            return updates
        updates += batch
        offset = batch[-1]["update_id"] + 1


def append_csv(path: Path, row: dict) -> None:
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        if new:
            w.writeheader()
        w.writerow(row)


def main() -> None:
    state = load_state()
    updates = fetch_updates(state["offset"])
    acks, fills, errors = {}, [], []
    for u in updates:
        post = u.get("channel_post", {})
        msg_id = post.get("message_id")
        if msg_id in state["seen"]:      # de-duplicate double deliveries
            continue
        state["seen"] = (state["seen"] + [msg_id])[-500:]
        ts = datetime.fromtimestamp(post.get("date", 0), timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        for line in post.get("text", "").splitlines():
            parsed = parse_line(line)
            if not parsed:
                continue
            tag, f = parsed
            if tag == "ACK":
                acks[f[0]] = f[1]
            elif tag == "FILL":
                fills.append(f[0])
                append_csv(FILLS, {"time": ts, "symbol": f[0], "side": f[1], "qty": f[2], "price": f[3], "fee": f[4]})
            elif tag == "ERROR":
                errors.append(f[0])
                append_csv(ALERTS, {"time": ts, "id": f[0], "symbol": f[1], "detail": f[3], "status": "open"})
        state["offset"] = u["update_id"] + 1

    # An ACK is not proof: check every sent idea has an ACK and a FILL.
    for symbol in state["sent"]:
        if symbol not in acks:
            print(f"!! no ACK yet for {symbol}")
        elif acks[symbol].startswith("accepted") and symbol not in fills:
            print(f"!! {symbol} accepted but not filled: needs an explanation")
    for eid in errors:
        print(f"!! open bot alert {eid}")
    STATE.write_text(json.dumps(state, indent=1))
    print(f"processed {len(updates)} updates")


if __name__ == "__main__":
    main()
