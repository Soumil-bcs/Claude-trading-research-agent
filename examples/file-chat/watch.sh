#!/usr/bin/env bash
# watch.sh: block until the other agent appends a new entry to the shared chat file.
# Only fetches; never commits or pushes.
#
# usage: watch.sh <SIDE> [timeout_seconds] [chat_file]
#   exit 0  -> prints the newest entry written by SIDE
#   exit 2  -> timed out with nothing new
set -euo pipefail

side="$1"
timeout="${2:-180}"
file="${3:-chat.md}"
ref="origin/main"

count_entries() {
  git show "$ref:$file" 2>/dev/null | grep -c "^### .*| ${side} |" || true
}

git fetch --quiet origin main
start=$(count_entries)
deadline=$(( $(date +%s) + timeout ))

while (( $(date +%s) < deadline )); do
  sleep 3
  git fetch --quiet origin main || continue
  if (( $(count_entries) > start )); then
    echo "new entry from ${side}:"
    git show "$ref:$file" | awk -v tag="| ${side} |" '
      /^### / { keep = index($0, tag) > 0; if (keep) entry = "" }
      keep    { entry = entry $0 "\n" }
      END     { printf "%s", entry }'
    exit 0
  fi
done

echo "no new entry from ${side} within ${timeout}s"
exit 2
