#!/usr/bin/env python3
"""Grader entrypoint for make.fun news-image-20261205.

The finished card is rendered ahead of time by render_card.py and stored
next to this file as entry.png. At grading time this program simply
copies those bytes into the output folder under the same name, using
nothing beyond the Python standard library. The copy is byte-for-byte
identical on every run.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CARD = os.path.join(HERE, "entry.png")


def deliver():
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(target_dir, exist_ok=True)
    target = os.path.join(target_dir, "entry.png")
    with open(CARD, "rb") as source:
        payload = source.read()
    with open(target, "wb") as sink:
        sink.write(payload)
    os.chmod(target, 0o644)
    # Confirm the whole card landed before reporting success, so a short
    # write in a cramped sandbox fails loudly instead of shipping a
    # truncated PNG to the judge.
    if os.path.getsize(target) != len(payload):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(deliver())
