"""Smoke-test local installation and concurrent allocation in an isolated home."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import subprocess
import sys
import tempfile

with tempfile.TemporaryDirectory() as tmp:
    home = Path(tmp)
    env = dict(os.environ, HOME=tmp, CODEX_THREAD_ID="test-thread")
    env.pop("AGENT_SKILLS_DIR", None)
    for folder in [".codex", ".claude", ".gemini"]:
        (home / folder).mkdir()
    (home / ".gemini/GEMINI.md").write_text("Keep these notes.\n")
    subprocess.run(["bash", "install.sh"], env=env, check=True, stdin=subprocess.DEVNULL)
    helper = home / ".agent-skills" / "agent-session.py"
    def sync(*args):
        subprocess.run(["bash", "sync-agents-md.sh", "--repo", tmp, *args],
                       env=env, check=True)
    sync()
    sync("--check")
    for file in [".codex/AGENTS.md", ".claude/CLAUDE.md", ".gemini/GEMINI.md", "AGENTS.md"]:
        instructions = (home / file).read_text()
        for phrase in ("agent-session.py", "--model", "--effort", "--message",
                       "Skip pure Q&A", "agent-messages.md", "open a message board",
                       "FIRST action", "LAST action", "relevant decisions"):
            assert phrase in instructions, (file, phrase)
    assert (home / ".gemini/GEMINI.md").read_text().startswith("Keep these notes.")

    def allocate(*args, cwd=home):
        return subprocess.check_output([sys.executable, str(helper), *args], cwd=cwd,
                                       env=env, text=True).strip()
    journal = home / "agent-actions.md"
    journal.touch()
    assert allocate("--harness", "AG", "--key", "a") == "[G001.AG001]"
    assert allocate("--harness", "CC", "--key", "a") == "[G002.CC001]"
    assert allocate("--harness", "CX") == "[G003.CX001]"
    assert allocate("--harness", "CX", "--heading", "Codex (OpenAI)").endswith(" [G003.CX001]")
    assert allocate("--harness", "AG", "--key", "a") == "[G001.AG001]"
    journal.write_text("## Existing entry [G014.CX006]" + chr(10))
    with ThreadPoolExecutor(12) as pool:
        ids = list(pool.map(lambda i: allocate("--harness", "CX", "--key", str(i % 12)), range(36)))
    assert ids[:12] == ids[12:24] == ids[24:]
    assert set(ids) == {"[G%03d.CX%03d]" % (n, n-8) for n in range(15, 27)}
    assert allocate("--harness", "AG", "--new") == "[G027.AG002]"
    (home / "other").mkdir()
    (home / "other/agent-actions.md").touch()
    assert allocate("--harness", "CX", cwd=home / "other") == "[G001.CX001]"
    for code, name in [("CC", "Claude Code"), ("AG", "Antigravity"), ("CX", "Codex")]:
        args = ["--harness", code, "--key", "stable", "--model", "Claude Opus 5.6"
                if code != "CX" else "GPT-6.3 Astra", "--effort", "high"]
        tag = allocate(*args[:4])
        identity = f"{name} | {args[5]} | effort=high {tag}"
        assert allocate("--heading", *args).endswith(" — " + identity)
        assert allocate("--message", "--root-label", "demo", *args).endswith(" · demo | " + identity)
        assert allocate("--heading", *args[:4], "--model", "unknown",
                        "--effort", "unknown").endswith("effort=unknown " + tag)
    for invalid in (["--model", "partial"], ["--effort", "bad|line", "--model", "X"],
                    ["--model", "X\nY", "--effort", "n/a"]):
        result = subprocess.run([sys.executable, str(helper), "--harness", "CX",
                                 "--heading", *invalid], env=env, cwd=home, capture_output=True)
        assert result.returncode == 2
    reader = helper.with_name("agent-board.py")
    board = home / "agent-messages.md"

    def listing():
        return subprocess.check_output([sys.executable, str(reader), tmp], env=env, text=True)

    assert "No board" in listing() and not board.exists()
    example = """# Agent Messages
## a | OPEN | A → B | First
## b | OPEN | B → A | Second
## a | REPLY | B → A | Answer
## b | RESOLVED | B → A | Done
## b | REPLY | A → B | Late
```markdown
## z | OPEN | A → B | Example
```
"""
    board.write_text(example)
    out = listing()
    assert "First" in out and "Second" not in out and "Example" not in out
    board.write_text(example + "## b | OPEN | B → A | Reopened\n## a | OPEN | A → B | Other\n")
    out = listing()
    assert "multiple OPEN" in out and "Reopened" in out and "Other" in out and "First" in out
    print("Session, instructions and board tests passed")
