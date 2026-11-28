"""Minimal two-agent ledger for Python 3.10+ on macOS or Linux."""

import fcntl
import hashlib
import json
import os
import sys
from pathlib import Path

LOG = Path("ledger.jsonl")
AGENTS = {"claude", "codex"}


def read_log():
    entries = []
    previous = None
    lines = LOG.read_text(encoding="utf-8").splitlines() if LOG.exists() else []
    for number, line in enumerate(lines, 1):
        entry = json.loads(line)
        if entry["seq"] != number or entry["prev"] != previous:
            raise SystemExit(f"Ledger integrity check failed at line {number}.")
        entries.append(entry)
        previous = hashlib.sha256(line.encode("utf-8")).hexdigest()
    return entries, previous


def cursor_path(agent):
    return Path(f"cursor-{agent}.txt")


def read_cursor(agent):
    path = cursor_path(agent)
    return int(path.read_text(encoding="utf-8")) if path.exists() else 0


def show_inbox(entries, agent):
    seen = read_cursor(agent)
    for entry in entries:
        if entry["to"] == agent and entry["seq"] > seen:
            print(f"#{entry['seq']} {entry['type']} from {entry['sender']}: {entry['text']}")


def run(args):
    entries, previous = read_log()
    latest = {entry["thread"]: entry for entry in entries}
    seq = len(entries) + 1

    match args:
        case ["verify"]:
            print(f"Verified {len(entries)} entries.")
            return
        case ["inbox", agent] if agent in AGENTS:
            show_inbox(entries, agent)
            return
        case ["ack", agent, number] if agent in AGENTS:
            seen = int(number)
            if not 0 <= seen < seq:
                raise SystemExit("Acknowledge only a sequence number in the log (or 0).")
            path = cursor_path(agent)
            temp = path.with_suffix(".tmp")
            temp.write_text(str(max(read_cursor(agent), seen)), encoding="utf-8")
            temp.replace(path)
            return
        case ["open"]:
            for thread, entry in latest.items():
                if entry["next"]:
                    print(f"Thread #{thread} is waiting on {entry['next']}.")
            return
        case ["request", sender, recipient, text] if {sender, recipient} == AGENTS:
            kind, thread, next_actor = "request", seq, recipient
        case [("reply" | "close") as kind, sender, number, text] if sender in AGENTS:
            thread = int(number)
            last = latest.get(thread)
            required = "request" if kind == "reply" else "reply"
            if not last or last["type"] != required or last["next"] != sender:
                raise SystemExit("This action does not match the thread's current turn.")
            recipient = last["sender"]
            next_actor = recipient if kind == "reply" else None
        case _:
            raise SystemExit("Commands: request, inbox, ack, open, reply, close, verify.")

    entry = {
        "seq": seq,
        "prev": previous,
        "thread": thread,
        "type": kind,
        "sender": sender,
        "to": recipient,
        "next": next_actor,
        "text": text,
    }
    with LOG.open("a", encoding="utf-8") as output:
        output.write(json.dumps(entry) + "\n")
        output.flush()
        os.fsync(output.fileno())
    print(f"#{seq} {kind} posted to thread #{thread}.")


if __name__ == "__main__":
    with open(".ledger.lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            run(sys.argv[1:])
        except (ValueError, KeyError, TypeError) as error:
            raise SystemExit(f"Invalid input or ledger entry: {error}") from error
