#!/usr/bin/env python3
"""Last text at one percent.

A phone with one percent battery left sends its final text message.
The message is the entry: funny, in the dying phone's own voice,
and short enough to fit in a single text.
"""

import hashlib
import os
from pathlib import Path

# The phone's final text, spoken in its own voice.
LAST_TEXT = (
    "Tell my charger I loved it. "
    "Tell the Wi-Fi I never stopped believing. "
    "Tell the user to stop watching videos. "
    "Goodbye."
)

MAX_CHARS = 200


def battery(text):
    """Check the dying phone's message against the gate.

    A valid final text is 1 to 200 characters, not only whitespace,
    and carries no trailing whitespace of its own.
    """
    if not text:
        raise ValueError("final text must not be empty")
    if text != text.strip():
        raise ValueError("final text must not start or end with whitespace")
    if len(text) > MAX_CHARS:
        raise ValueError(
            "final text is %d characters, over the %d limit" % (len(text), MAX_CHARS)
        )


def phone_dir():
    """Find the output folder from the environment."""
    raw = os.getenv("MAKEFUN_OUTPUT_DIR", "output")
    folder = Path(raw)
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def text_phone(folder, text):
    """Send the last text: write it to entry.txt, no trailing newline.

    The file is opened through a raw file descriptor so the write
    is explicit: create or truncate, write the encoded text, flush.
    """
    target = folder / "entry.txt"
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(text)
        handle.flush()
    return target


def check_text_msg(target, text):
    """Read the file back and confirm it holds exactly the text."""
    payload = target.read_bytes()
    if payload != text.encode("utf-8"):
        raise ValueError("entry.txt bytes do not match the final text")
    decoded = payload.decode("utf-8")
    if decoded != text:
        raise ValueError("entry.txt decoded text does not match the final text")
    if decoded != decoded.strip():
        raise ValueError("entry.txt has trailing whitespace")
    if not (1 <= len(decoded) <= MAX_CHARS):
        raise ValueError("entry.txt length %d outside the 1-200 gate" % len(decoded))
    return payload


def send_last():
    """Validate, write, verify, and report the final text."""
    battery(LAST_TEXT)
    folder = phone_dir()
    target = text_phone(folder, LAST_TEXT)
    payload = check_text_msg(target, LAST_TEXT)
    digest = hashlib.sha256(payload).hexdigest()
    print("drained:", target, "|", len(payload), "bytes | sha256", digest)


if __name__ == "__main__":
    send_last()
