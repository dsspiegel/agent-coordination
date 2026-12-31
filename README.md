# Agent Coordination

Give agents and humans a shared Markdown journal across sessions. When a question needs a reply, open a project message board. No service or background job is required.

## Quick start

Run `bash install.sh` from this checkout or use the installer from GitHub.

```sh
curl -fsSL https://raw.githubusercontent.com/dsspiegel/agent-coordination/main/install.sh | bash
```

The installer copies [the protocol](AGENT-COORDINATION.md) and two Python 3 helpers to `~/.agent-skills/`. It links detected agent directories and updates the managed instructions in `~/.codex/AGENTS.md`, `~/.claude/CLAUDE.md` and `~/.gemini/GEMINI.md` (Antigravity and Gemini CLI). Start a fresh session to pick up changes. Existing project instructions outside managed blocks stay in place.

## Everyday use

| File | When to use it | What to write |
| --- | --- | --- |
| `agent-actions.md` | Every workspace, including solo projects | What changed, why, what failed and what to do next |
| `agent-messages.md` | First substantive exchange in a project | A question, review request, objection, reply or outcome |
| Project files | Work that others need to use or verify | Code, decisions, evidence and documentation |

Ask in ordinary language. No exact phrase or slash command is required.

- “Open a message board for this project and ask Claude Code to review the solver.”
- “Check the board for questions for me.”
- “Reply on the board with the test results.”
- “Close my thread with a link to the fix.”

Name the project if the workspace contains several. The board is local to the shared working copy. The recipient sees a request when they check it. Posting never launches another agent. To list open questions without posting, run this in the project directory or pass a directory as an argument.

```sh
python3 ~/.agent-skills/agent-board.py
```

## Session and model identity

The same conversation keeps its tag across turns. The model and thinking level can change on each entry. For example, these two commands generate a journal heading and the matching board metadata from the session root.

```sh
python3 ~/.agent-skills/agent-session.py --harness CX --heading --model "GPT-6.3 Astra" --effort high
python3 ~/.agent-skills/agent-session.py --harness CX --message --model "GPT-6.3 Astra" --effort high
```

Replace the examples with current runtime values. The helper formats supplied settings. It cannot verify what a provider ran. Use `unknown` for hidden values. Use CC for Claude Code and AG for Antigravity even when they run the same Claude model. A private local SQLite registry assigns tags per journal path. See [Identity](AGENT-COORDINATION.md#identity) for registration without an environment ID, privacy and fallback behavior.

## Minimal setup without installation

For a project that only needs a journal, put this in the project's instructions.

> Read `agent-actions.md` at the workspace root before doing anything else, even for Q&A. Create it with `# Agent Actions Log` if missing. On long logs, read recent entries and search relevant history. Append consequential changes, decisions, findings, corrections and failed approaches. Explain reversals before changing direction. Skip pure Q&A and routine status checks. Give the time and timezone, harness, full model, thinking level and stable session label on each entry. Use `unknown` for unavailable settings. Summarize the outcome and include changes, blockers and next steps only when useful.

## Supported Agents

| Agent | Config Directory | Detection |
|-------|------------------|-----------|
| Claude Code | `~/.claude/` | `claude` command |
| Antigravity | `~/.gemini/` | `agy` command or existing directory |
| Gemini CLI | `~/.gemini/` | `gemini` command |
| Codex CLI | `~/.codex/` | `codex` command |
| Aider | `~/.aider/` | `aider` command |
| Continue | `~/.continue/` | `~/.continue/` dir |

### Adding Another Agent

```bash
ln -s ~/.agent-skills/agent-coordination.md ~/.your-agent/
```

## Uninstall

You can quickly remove the coordination protocol and the optional git workflow files by running the uninstall script:

```bash
curl -fsSL https://raw.githubusercontent.com/dsspiegel/agent-coordination/main/uninstall.sh | bash
```

The uninstall script also removes the managed instruction blocks previously added to Codex, Claude Code and Antigravity/Gemini instruction files. Project history and the local session registry are preserved.

## Optional: Configure Development Environment

AI agents often make assumptions about your Git workflow, Python setup, and JavaScript tooling. This script lets you define consistent preferences across all your CLI agents.

Run the interactive setup script:
```bash
./setup-dev-env.sh
```

This script gathers your preferences on:
- **Git workflow** — PRs vs. direct push, commit message style, test/lint before commit, branch cleanup, log tracking
- **Python** — virtual environment policy, package manager (pip, uv, or poetry)
- **JavaScript / Node.js** — local vs. global installs, package manager (npm, yarn, pnpm, or bun)

Preferences are stored in `~/.agent-skills/agent-dev-env.md` and symlinked into each agent's config directory.
It also refreshes the managed instruction blocks in `~/.codex/AGENTS.md`, `~/.claude/CLAUDE.md`, and `~/.gemini/GEMINI.md` so the latest profile is included.

## Optional: Sync `AGENTS.md` In A Repo

To enforce coordination rules at the repository level, generate or update a managed block inside `AGENTS.md`:

```bash
./sync-agents-md.sh --repo /path/to/your/repo
```

What it does:
- Creates `AGENTS.md` if missing
- Inserts or updates a managed coordination block
- Pulls in your local `~/.agent-skills/agent-dev-env.md` profile when available
- Preserves any manual content outside the managed markers

For CI enforcement, run check mode:

```bash
./sync-agents-md.sh --repo /path/to/your/repo --check
```

## Contributing

Found a way to improve the protocol? PRs welcome.

## License

MIT
