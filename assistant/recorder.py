"""Flight Recorder: a tamper-evident log of everything the assistant did.

Every entry carries a fingerprint (a SHA-256 hash) of itself and of the entry
before it. Change, delete or reorder an entry in the middle and the chain
breaks, and verify() says where. Keep the head hash somewhere safe and cutting
entries off the end is caught too.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone

START = "0" * 64  # what the first entry points back to


def fingerprint(entry):
    """The SHA-256 of an entry, not counting its own hash field."""
    body = {key: value for key, value in entry.items() if key != "hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode("utf-8")).hexdigest()


def describe(action):
    """One plain line for an action: the tool and its details."""
    return f"{action.tool} {json.dumps(action.args, sort_keys=True)}"


class Recorder:
    """Writes entries into a hash chain, checks the chain, saves and loads it."""

    def __init__(self, entries=None):
        self.entries = entries if entries is not None else []

    @property
    def head(self):
        """The fingerprint of the last entry. Keep it to catch entries cut off the end."""
        return self.entries[-1]["hash"] if self.entries else START

    def record(self, kind, text):
        entry = {
            "seq": len(self.entries),
            "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "kind": kind,
            "text": text,
            "prev": self.head,
        }
        entry["hash"] = fingerprint(entry)
        self.entries.append(entry)

    def verify(self):
        """Return None if the chain is intact, or the number of the first broken entry."""
        previous = START
        for number, entry in enumerate(self.entries):
            if entry.get("seq") != number or entry.get("prev") != previous or entry.get("hash") != fingerprint(entry):
                return number
            previous = entry["hash"]
        return None

    def save(self, path):
        with open(path, "w", encoding="utf-8") as file:
            for entry in self.entries:
                file.write(json.dumps(entry, sort_keys=True) + "\n")

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as file:
            return cls([json.loads(line) for line in file if line.strip()])


def watch(approver, recorder):
    """Wrap the approver so every question to a person, and their answer, is written down."""

    def ask(action):
        answer = approver(action)
        recorder.record("approval", f"a person was asked about {describe(action)}: {'yes' if answer else 'no'}")
        return answer

    return ask
