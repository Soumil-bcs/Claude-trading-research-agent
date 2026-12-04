"""Message contract shared by sender and reader.

Every line that matters is `TAG: field | field | ...`. Both sides import the
same definition, so a format change happens in one place and is versioned.
The tags and fields here are illustrative, not the real contract.
"""
import re

CONTRACT_VERSION = "1.0-example"

# tag -> list of (field_name, validator)
SYMBOL = re.compile(r"^[A-Z][A-Z.]{0,5}$")

TAGS = {
    "IDEA": [("symbol", SYMBOL.match), ("side", lambda s: s in {"buy", "sell"}),
             ("reason", lambda s: s.startswith("reason=")), ("note", lambda s: s.startswith("note="))],
    "UPDATE": [("symbol", SYMBOL.match), ("action", lambda s: s in {"exit", "cancel", "info"}),
               ("reason", lambda s: s.startswith("reason="))],
    "ACK": [("symbol", SYMBOL.match), ("status", lambda s: s.split()[0] in {"accepted", "rejected"})],
    "FILL": [("symbol", SYMBOL.match), ("side", lambda s: s in {"buy", "sell"}),
             ("qty", lambda s: s.startswith("qty=")), ("price", lambda s: s.startswith("price=")),
             ("fee", lambda s: s.startswith("fee="))],
    "ERROR": [("id", lambda s: re.match(r"^E\d{4}-\d+$", s)), ("symbol", SYMBOL.match),
              ("side", lambda s: True), ("detail", lambda s: bool(s)), ("action", lambda s: bool(s))],
}

# Per-run limits the sender enforces before anything is posted.
MAX_LINES_PER_TAG = {"IDEA": 3}


def parse_line(line: str):
    """Return (tag, fields) or None if the line is not a tagged line."""
    m = re.match(r"^([A-Z_]+):\s*(.*)$", line.strip())
    if not m or m.group(1) not in TAGS:
        return None
    return m.group(1), [f.strip() for f in m.group(2).split("|")]


def validate_line(line: str) -> list[str]:
    """Return a list of problems (empty list means the line is valid)."""
    parsed = parse_line(line)
    if parsed is None:
        return []  # untagged lines (headers, notes) are allowed
    tag, fields = parsed
    spec = TAGS[tag]
    if len(fields) != len(spec):
        return [f"{tag}: expected {len(spec)} fields, got {len(fields)}"]
    return [f"{tag}: bad {name} {value!r}" for (name, ok), value in zip(spec, fields) if not ok(value)]


def validate_message(text: str) -> list[str]:
    problems, counts = [], {}
    lines = text.strip().splitlines()
    if not lines or parse_line(lines[0]) is not None:
        problems.append("first line must be a header (used by the receiver's dead-man check)")
    for line in lines:
        problems += validate_line(line)
        parsed = parse_line(line)
        if parsed:
            counts[parsed[0]] = counts.get(parsed[0], 0) + 1
    for tag, cap in MAX_LINES_PER_TAG.items():
        if counts.get(tag, 0) > cap:
            problems.append(f"too many {tag} lines: {counts[tag]} > {cap}")
    return problems
