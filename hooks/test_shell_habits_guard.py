#!/usr/bin/env python3
"""Self-check for shell-habits-guard.py. Run: python3 test_shell_habits_guard.py"""
import json
import os
import subprocess
import sys

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shell-habits-guard.py")


def run(stdin: str):
    p = subprocess.run([sys.executable, HOOK], input=stdin, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def bash(command):
    return json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})


for cmd in (
    ["go", "install", "./..."],
    "go install ./...",
    "go install ./cmd/tool",
    "go install .",
    "go install ../other/cmd/tool",
    "go install /home/me/repo/cmd/tool",
    "GOFLAGS=-v go install -tags x ./cmd/tool",
):
    code, out, err = run(bash(cmd))
    assert code == 2 and out == "" and "go -C <repo>" in err, (cmd, code, out, err)

for cmd in (
    "echo x > /tmp/a",
    "echo x >> /private/tmp/a",
    "echo x>/tmp/a",
    'echo x > "/tmp/a b"',
    "ls 2> /tmp/err",
    "ls &> /tmp/all",
    "cat > /tmp/x.py <<'EOF'\nprint(1)\nEOF",
    "ls | tee /tmp/a",
    "ls | tee -a /private/tmp/a",
    "touch /tmp/a",
    "mkdir -p /tmp/dir",
    "cp a /tmp/a",
    "cp a /tmp/a 2>/dev/null",
    "cp -t /tmp a b",
    "mv a /private/tmp/",
    "sudo mv a /tmp",
):
    code, out, err = run(bash(cmd))
    assert code == 2 and out == "" and "scratchpad" in err, (cmd, code, out, err)

for cmd in (
    "go -C /home/me/repo install ./cmd/tool",
    "go install -C /home/me/repo ./cmd/tool",
    "go install example.com/tool@latest",
    "go build ./...",
    "echo 'go install ./...'",
    "echo x > /private/tmp/claude-501/s/scratchpad/a",
    "mkdir -p /tmp/claude-501/dir",
    "cp a /tmp/claude-501/a",
    "cat /tmp/a",
    "cp /tmp/a .",
    "mv /tmp/a ./b",
    "wc -l < /tmp/a",
    "ls /tmp 2>/dev/null",
    'echo "x > /tmp/a"',
    "git commit -m 'write > /tmp/a'",
    "ls > out.txt 2>&1",
    "python3 script.py",
    "ssh host <<'EOF'\necho x > /tmp/a\nEOF",
):
    assert run(bash(cmd)) == (0, "", ""), cmd

assert run(json.dumps({"tool_name": "Read", "tool_input": {"command": "touch /tmp/a"}})) == (0, "", "")
for bad in ("not json", "", "[]", '{"tool_name": "Bash"}'):
    assert run(bad) == (0, "", ""), bad
print("ok")
