#!/usr/bin/env python3
"""Self-check for broken-link-warn.py. Run: python3 test_broken_link_warn.py"""
import json
import os
import subprocess
import sys
import tempfile

HOOKS = os.path.dirname(os.path.realpath(__file__))
HOOK = os.path.join(HOOKS, "broken-link-warn.py")


def run(stdin: str, home: str):
    p = subprocess.run([sys.executable, HOOK], input=stdin, capture_output=True, text=True,
                       env=dict(os.environ, HOME=home))
    return p.returncode, p.stdout, p.stderr


def bash(command):
    return json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})


with tempfile.TemporaryDirectory() as home:
    for folder in (".claude/rules", ".claude/agents", ".codex/skills"):
        os.makedirs(os.path.join(home, folder))

    def link(target, name):
        os.symlink(target, os.path.join(home, name))

    link(HOOK, ".claude/rules/valid")
    link(os.path.join(home, "gone"), ".claude/rules/broken-elsewhere")
    # nothing broken inside the repo yet: silent
    assert run(bash("mv a b"), home) == (0, "", "")

    link(os.path.join(HOOKS, "no-such-rule.md"), ".claude/rules/broken-rule")
    link(os.path.join(HOOKS, "no-such-skill"), ".codex/skills/broken-skill")
    for cmd in ("mv a b", "rm a", "git mv a b", "git -C /x mv a b", "git rm a",
                "git checkout main", "git -C /x switch main",
                "git pull", "git merge x", "git -C /x stash pop", "git restore a"):
        code, out, err = run(bash(cmd), home)
        assert code == 0 and err == "", (cmd, code, err)
        result = json.loads(out)["hookSpecificOutput"]
        assert result["hookEventName"] == "PostToolUse", result
        text = result["additionalContext"]
        assert "broken-rule" in text and "broken-skill" in text and "setup/install.sh" in text, text
        assert "valid" not in text and "broken-elsewhere" not in text, text

    assert run(bash("ls"), home) == (0, "", "")
    for bad in ("not json", "", "[]", '{"tool_name": "Bash"}'):
        assert run(bad, home) == (0, "", ""), bad
print("ok")
