"""Validate a draft and post it to the shared Telegram channel.

usage:
    python tg_send.py draft.txt          # validate + send
    python tg_send.py draft.txt --check  # validate only

Credentials come from environment variables (see .env.example), never from code.
"""
import os
import sys
import time

import requests

from contract import validate_message

API = "https://api.telegram.org/bot{token}/{method}"


def send(text: str, retries: int = 6) -> dict:
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHANNEL_ID"]
    delay = 5
    for attempt in range(1, retries + 1):
        try:
            r = requests.post(API.format(token=token, method="sendMessage"),
                              data={"chat_id": chat_id, "text": text}, timeout=20)
            body = r.json()
            if body.get("ok"):
                return body["result"]
            if r.status_code == 429:  # rate limited: Telegram says how long to wait
                delay = body.get("parameters", {}).get("retry_after", delay)
            print(f"send failed (attempt {attempt}): {body.get('description')}", file=sys.stderr)
        except requests.RequestException as e:
            # A timeout may still have delivered the message, so readers must de-duplicate.
            print(f"network error (attempt {attempt}): {e}", file=sys.stderr)
        time.sleep(delay)
        delay = min(delay * 2, 120)
    raise SystemExit("giving up: report through the fallback channel instead")


def main() -> None:
    path, check_only = sys.argv[1], "--check" in sys.argv
    text = open(path, encoding="utf-8").read()
    problems = validate_message(text)
    if problems:
        print("NOT SENT, draft is invalid:\n  " + "\n  ".join(problems))
        raise SystemExit(1)
    if check_only:
        print("draft OK")
        return
    result = send(text)
    print(f"sent message_id={result['message_id']}")


if __name__ == "__main__":
    main()
