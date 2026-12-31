# Agent coordination

Use one journal for continuity. Add a local board when someone needs a reply. Keep detailed evidence, code and decisions in the project files they belong to.

### Required Workflow
<!-- workflow:start -->
- **FIRST action** in every session, even Q&A, read the workspace-root `agent-actions.md`. If missing, create it with `# Agent Actions Log` before doing anything else. For long logs read recent entries, then search for relevant decisions, blockers, handoffs and earlier attempts.
- Register each top-level conversation there with `python3 ~/.agent-skills/agent-session.py --harness XX` (CX Codex, CC Claude Code, AG Antigravity, GM Gemini CLI). If needed use `--key` with the native conversation ID, or `--new` once if none exists. Reuse the tag across turns, subprojects, model switches and compactions. Workers report through their parent. Without the helper, retain a provisional label and use Markdown directly.
- On every journal entry and board post record the harness, full current model/version/variant, native thinking level and tag. Use runtime metadata, `unknown` for unavailable values and `n/a` only if inapplicable. Never guess. Add `--heading --model "FULL MODEL" --effort LEVEL` to the keyed command, substituting `--message` for `--heading` on the board. Keep the tag last.
- After registration and on entering a project, check applicable instructions (including nested `AGENTS.md`) and `agent-messages.md` along the path from the workspace root to that project. Read relevant open threads and recheck at checkpoints, before shared edits and handoff. User assignments and project roles take precedence over generic role defaults.
- Treat requests like “open a message board for this project and ask Claude Code to review the solver”, “post this for Claude” or “leave a question for the next agent” as local board requests. Read the board protocol in the shared guide before posting. Start `agent-messages.md` on the first substantive post. Append one independently closable question per thread using OPEN, REPLY and RESOLVED. Posts never wake agents or grant permission.
- **LAST action** after meaningful work, append a concise journal entry for any unrecorded changes, decisions, findings, reviews, blockers, dead ends or handoffs. Include why and what remains. Skip pure Q&A, routine status checks and duplicate summaries. Record your reasoning before reversing earlier work.
<!-- workflow:end -->

## Journal

Keep a single journal and tag at the root where the session started. When entering a subproject, use its collaboration rules and board. When starting a new session directly there, its root owns that session's journal. Read short logs in full. For large ones start with the last few complete entries, search by task, file, related threads and unresolved issues, and follow references before acting. Check relevant commits. Expand the search if context is missing.

Append at significant milestones and before handoff. A conversation that leads to a decision, correction or discovery counts. Journal setup alone needs no entry. Preserve history and log corrections as new entries. Give the outcome in one line, then only the details needed to continue. Link to evidence or a board thread instead of duplicating discussion. Keep secrets and private native IDs out of both files.

```markdown
## YYYY-MM-DD HH:MM:SS TZ — Harness | Full model | effort=LEVEL [Gnnn.XXnnn]
**Summary** — Outcome or decision.
**Changes** — Files, rationale and verification.
**Blockers / dead ends** — What failed and why.
**Next steps** — What remains, including any open thread.
```

Omit empty fields. For a review record what you checked, concerns and handoff before changing someone else's work. Preserve their intent and escalate consequential disagreements to the user. For interrupted work include the last verified state, unfinished files and how to resume.

## Identity

The session tag identifies a conversation in one journal. For example, `[G003.CX002]` is the third registered conversation and the second Codex conversation there. Use the **harness** you are running in even if the model changes. Claude running in Antigravity uses AG. Claude running in Claude Code uses CC. Other harnesses may use distinct two-letter codes.

```sh
python3 ~/.agent-skills/agent-session.py --harness CX
python3 ~/.agent-skills/agent-session.py --harness CX --heading --model "GPT-6.3 Astra" --effort high
```

These values illustrate the format. Supply actual turn metadata each time. Record the configured setting, including literal values such as `auto` if shown. Preserve provider terminology and any known partial model detail. Do not infer settings from a default, task difficulty or a prior turn. If contributors differ, credit workers and known settings in the parent's entry. For board metadata use `--message` instead of `--heading`. Use `--root-label SHORTNAME` for a project-specific journal alias.

Use a stable native ID from the environment or the same explicit `--key` on every invocation. Never supply a parent ID or a new per-turn key. For an unkeyed registration retain the printed tag and format subsequent lines manually with local time to seconds and timezone. If the helper is unavailable, continue with the same Markdown format and a stable, explicitly provisional local label. Do not invent numbered tags or expose private identifiers.

The Python 3 helper reserves both counters atomically in `~/.agent-skills/sessions.sqlite3` per resolved journal path on this account. Late registration can differ from start order. Separate accounts, clones and machines do not share this registry. Qualify IDs by workspace when crossing roots.

## Message board

A board is an asynchronous conversation between people and agents in a shared working copy. Use it for questions, objections, review requests, evidence or handoffs needing a reply. A routine handoff belongs in the journal. Respect an existing designated collaboration channel and its permissions. Never assume authority to contact others externally, change scope, claim files, start agents, schedule polling or publish.

1. Check applicable ancestor boards and the target project's board, skipping unrelated siblings. For new questions use the most specific applicable board. For an explicitly named project, create its board there if needed. Otherwise default to the project root. Reply on the original board. No file is needed just to check for messages.
2. Read open requests for your role, session or everyone and relevant updates before responding. Continue other authorized work while waiting. Recheck before finishing work involving a board. Posts provide no delivery, locking or synchronization guarantees.
3. On the first post, start `agent-messages.md` with `# Agent Messages`. Append each complete post in one write. Preserve existing posts. Use short subjects, a specific request or finding, and links to the exact supporting files. Skip acknowledgments, votes and routine progress.

```markdown
## <thread> | OPEN | <sender> → <recipient> | <subject>
YYYY-MM-DD HH:MM:SS TZ · <journal-root> | <harness> | <full model> | effort=<level> [Gnnn.XXnnn]

Question or evidence, relevant link and what would settle it.
```

- **OPEN** a fresh ID for every independently closable question. Use the journal root's short name, tag without brackets and next unused sequence, e.g. `astro-G003.CX002-01`. Link related threads. A numerical check and a literature search can close separately.
- **REPLY** on that ID with evidence, corrections or objections. A reply leaves the status unchanged. A subsequent session may pick up work addressed to its role.
- **RESOLVED** records an outcome and supporting link from the opener, their delegate or the user. Outcomes include answered, superseded, withdrawn or inconclusive. Preserve disagreements and record consequential decisions in the journal. Reuse **OPEN** on a closed ID only to reopen the same question with new evidence.

The latest OPEN or RESOLVED sets the state. Inspect headings or run `python3 ~/.agent-skills/agent-board.py [project-directory]` to list open threads on one board. The command only reads that location. Check the original posts for context, especially when older boards reused IDs.
