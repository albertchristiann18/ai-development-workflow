#!/usr/bin/env python3
"""Self-check for no-destructive-git-guard.py. Run: python3 test_no_destructive_git_guard.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "no-destructive-git-guard.py")


def run(stdin: str, hook: str = HOOK):
    p = subprocess.run([sys.executable, hook], input=stdin, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def bash(command):
    return json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})


BLOCK = (
    "git -C /tmp/x reset --hard",
    "git --no-pager -C /a rebase main",
    "git clean -fd",
    "git -C /a branch -D foo",
    "git status && git -C /b rm file",
    "FOO=1 git filter-branch",
    "git branch -Df foo",
    "git branch --delete --force foo",
    "git branch -d -f foo",
    "git branch --delete -f foo",
    "git -c core.pager=cat --git-dir /g reset --hard HEAD~1",
    "sudo git clean -fd",
    "if true; then git clean -fd; fi",
    "timeout 5 git clean -fd",
    "git reset 2>&1 --hard",
    "bash <<EOF\ngit clean -fd\nEOF",
    "/bin/sh<<EOF\ngit clean -fd\nEOF",
    "echo $'a\\'b'; git clean -fd",
)
for cmd in BLOCK:
    code, out, err = run(bash(cmd))
    assert code == 2 and out == "" and "forbids" in err, (cmd, code, out, err)

# argv-list form
code, out, err = run(json.dumps({"tool_name": "Bash", "tool_input": {"command": ["git", "-C", "/a", "clean", "-fd"]}}))
assert code == 2 and "forbids" in err, ("argv list", code, out, err)

PASS = (
    "git -C /a status",
    "git reset --soft HEAD~1",
    "git branch -d foo",
    'echo "git reset --hard"',
    'echo "a; git clean -fd"',
    "ls",
    "cat > notes.md <<'EOF'\ngit rebase main is forbidden\nEOF",
    "cat > notes.md <<\\EOF\ngit rebase main is forbidden\nEOF",
    "cat > notes.md <<'END-MSG'\ngit rebase main is forbidden\nEND-MSG",
)
for cmd in PASS:
    assert run(bash(cmd)) == (0, "", ""), cmd

for cmd in (
    'git commit -a -m "msg" file.py',
    'git commit -am "msg" file.py',
    'git -C /a commit --all -m "msg" src/',
    'git commit -am "msg" -- file.py',
    'git add x && git commit -ma -a x',
    'git commit -a --message="msg" file.py',
):
    code, out, err = run(bash(cmd))
    assert code == 2 and out == "" and "without -a" in err, (cmd, code, out, err)

for cmd in (
    'git commit -am "msg"',
    'git commit -a -m "msg" --author "A <a@example.com>" --date "2020-01-01"',
    "git commit -a -F msg.txt",
    "git commit -a -C HEAD",
    "git commit -a -c HEAD --date now",
    "git commit -uall -m msg file.py",
    "git commit -ma file.py",
    'git commit -m "msg" file.py',
    'git commit -am "msg" 2>&1 | tail -3',
    'git commit -am "msg" > /dev/null # note',
    "git commit -am \"$(cat <<'EOF'\nsubject\n\n- a \" quote; and more\nEOF\n)\"",
    'echo "git commit -a file.py"',
):
    assert run(bash(cmd)) == (0, "", ""), cmd

assert run(json.dumps({"tool_name": "Read","tool_input": {"command": "git clean -fd"}})) == (0, "", "")
assert run("not json") == (0, "", "")
assert run("") == (0, "", "")

# shell_parse missing or broken: git commands are still blocked
for broken in (None, "def (:\n", "def strip_heredocs(c):\n    raise ValueError\n"):
    with tempfile.TemporaryDirectory() as folder:
        copy = shutil.copy(HOOK, folder)
        if broken:
            with open(os.path.join(folder, "shell_parse.py"), "w") as f:
                f.write(broken)
        code, out, err = run(bash("git status"), copy)
        assert code == 2 and "could not check" in err, (broken, code, out, err)
        assert run(bash("ls"), copy) == (0, "", ""), broken
print("ok")
