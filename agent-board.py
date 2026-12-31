#!/usr/bin/env python3
"""List open questions on one local Markdown board, without creating any files."""
import argparse
from pathlib import Path
import re

HEADER = re.compile(r"^## (\S+) \| (OPEN|REPLY|RESOLVED) \| ([^|]+) \| (.+)$")


def summarize(lines):
    # Historical boards may reuse an active ID. Keep each question visible.
    active = {}
    fence = None
    for number, line in enumerate(lines, 1):
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{%d,}" % len(fence) + r"\s*", line):
                fence = None
            continue
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if marker:
            fence = marker[1]
            continue
        match = HEADER.match(line.rstrip())
        if not match:
            continue
        thread, state, audience, subject = match.groups()
        if state == "OPEN":
            active.setdefault(thread, []).append((number, audience, subject))
        elif state == "RESOLVED":
            active.pop(thread, None)
    return active


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", nargs="?", type=Path, default=Path.cwd())
    project = parser.parse_args().project
    if not project.is_dir():
        parser.error("expected a project directory")
    board = project / "agent-messages.md"
    if not board.exists():
        print(f"No board at {board}")
        return
    with board.open(encoding="utf-8") as stream:
        active = summarize(stream)
    if not active:
        print("No open threads.")
    for thread, questions in active.items():
        if len(questions) > 1:
            print(f"Warning: multiple OPEN posts share {thread}. Check the original thread.")
        for number, audience, subject in questions:
            print(f"{board}:{number}  {thread} | {audience} | {subject}")


if __name__ == "__main__":
    main()
