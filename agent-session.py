#!/usr/bin/env python3
"""Assign stable, project-local conversation tags and format journal headings."""
import argparse
import datetime
import os
import re
import sqlite3
import time
import uuid
from pathlib import Path

ENV = {"CX": ("CODEX_THREAD_ID",), "CC": ("CLAUDE_CODE_SESSION_ID",),
       "AG": ("ANTIGRAVITY_CONVERSATION_ID", "ANTIGRAVITY_SESSION_ID"),
       "GM": ("GEMINI_SESSION_ID",)}
HARNESSES = {"CX": "Codex", "CC": "Claude Code", "AG": "Antigravity", "GM": "Gemini CLI"}
TAG = re.compile(rb"^## [^\n]* \[G([0-9]+)\.([A-Z]{2})([0-9]+)\]\s*$", re.M)
SCHEMA = """CREATE TABLE IF NOT EXISTS journal_ids (
    project TEXT NOT NULL, harness TEXT NOT NULL, conversation TEXT NOT NULL,
    global_no INTEGER NOT NULL, local_no INTEGER NOT NULL, started_ms INTEGER NOT NULL,
    PRIMARY KEY(project,harness,conversation), UNIQUE(project,global_no),
    UNIQUE(project,harness,local_no))"""


def reserve(log, harness, key):
    base = Path.home() / ".agent-skills"
    base.mkdir(exist_ok=True, mode=0o700)
    os.umask(0o077)
    project = str(log)
    with sqlite3.connect(str(base / "sessions.sqlite3"), timeout=30) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(SCHEMA)
        existing = db.execute("SELECT global_no,local_no FROM journal_ids "
                              "WHERE project=? AND harness=? AND conversation=?",
                              (project, harness, key)).fetchone()
        if existing:
            g, n = existing
        else:
            g, n = db.execute("SELECT COALESCE(MAX(global_no),0), "
                              "COALESCE(MAX(CASE WHEN harness=? THEN local_no END),0) "
                              "FROM journal_ids WHERE project=?", (harness, project)).fetchone()
            for global_id, code, local_id in TAG.findall(log.read_bytes()):
                g = max(g, int(global_id))
                if code.decode() == harness:
                    n = max(n, int(local_id))
            g += 1
            n += 1
            db.execute("INSERT INTO journal_ids VALUES (?,?,?,?,?,?)",
                       (project, harness, key, g, n, int(time.time()*1000)))
    return f"[G{g:03d}.{harness}{n:03d}]"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--harness", help="two-letter code, e.g. CX, CC, AG or GM")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--heading", nargs="?", const="", metavar="LEGACY_LABEL",
                        help="print a journal heading (old freeform labels still accepted)")
    output.add_argument("--message", action="store_true", help="print board metadata")
    parser.add_argument("--root-label", help="short journal root name for board posts")
    parser.add_argument("--model", help="full current model, version and variant")
    parser.add_argument("--effort", help="native thinking level, unknown or n/a")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--new", action="store_true", help="reserve once without native identity")
    mode.add_argument("--key", help="native conversation ID for the selected harness")
    args = parser.parse_args()
    log = Path("agent-actions.md").resolve()
    if not log.is_file():
        parser.error("run at the project root after reading or creating agent-actions.md")
    formatted = args.heading is not None or args.message
    if args.root_label is not None and not args.message:
        parser.error("--root-label requires --message")
    if args.model is not None or args.effort is not None:
        if not formatted or args.heading:
            parser.error("use --heading or --message without a legacy label")
    if formatted and not args.heading and (args.model is None or args.effort is None):
        parser.error("give both --model and --effort (use unknown when unavailable)")
    root = (args.root_label if args.root_label is not None else log.parent.name) if args.message else None
    for value in (args.heading or None, args.model, args.effort, root):
        if value is not None and (not value.strip() or not value.isprintable() or "|" in value):
            parser.error("use nonempty single-line fields without pipes")
    code = args.harness
    if not code:
        matches = [k for k, names in ENV.items() if any(os.getenv(i) for i in names)]
        if len(matches) != 1:
            parser.error("specify --harness CX, CC, AG, GM or another two-letter code")
        code = matches[0]
    if not re.fullmatch("[A-Z]{2}", code):
        parser.error("use a two-letter uppercase harness code")
    key = args.key
    if args.new:
        key = str(uuid.uuid4())
    elif key is None:
        key = next((os.environ[i] for i in ENV.get(code, ()) if os.getenv(i)), "")
    if not key.strip():
        parser.error("use --key with your conversation ID, or --new ONCE and retain the tag")
    tag = reserve(log, code, key.strip())
    if not formatted:
        print(tag)
        return
    now = datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
    if args.heading:  # Backward compatibility with installed pre-upgrade instructions.
        print(f"## {now} — {args.heading} {tag}")
        return
    name = HARNESSES.get(code, code)
    identity = f"{name} | {args.model.strip()} | effort={args.effort.strip()} {tag}"
    if args.message:
        print(f"{now} · {root} | {identity}")
    else:
        print(f"## {now} — {identity}")


if __name__ == "__main__":
    main()
