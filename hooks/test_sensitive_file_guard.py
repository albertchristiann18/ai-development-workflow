#!/usr/bin/env python3
"""Self-check for sensitive-file-guard.py. Run: python3 test_sensitive_file_guard.py"""
import json
import os
import subprocess
import sys

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sensitive-file-guard.py")


def run(stdin: str):
    p = subprocess.run([sys.executable, HOOK], input=stdin, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def bash(command):
    return json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})


def read(path):
    return json.dumps({"tool_name": "Read", "tool_input": {"file_path": path}})


BLOCK = (
    "cat /etc/wireguard/wg0.conf",
    "sudo cat /etc/wireguard/wg0.conf",
    "sudo -u root less /etc/wireguard/wg0.conf",
    "head -1 /etc/wireguard/wg0.conf",
    "grep -c Key /etc/wireguard/wg0.conf",
    "ssh host 'sudo cat /etc/wireguard/wg0.conf'",
    "ssh -i ~/.ssh/id_x host sudo cat /etc/wireguard/wg0.conf",
    "gcloud compute ssh host --command 'sudo cat /etc/wireguard/wg0.conf'",
    "bash -c 'cat .env'",
    "ssh host bash <<EOF\ncat /etc/wireguard/wg0.conf\nEOF",
    "cat ~/.ssh/id_rsa",
    "cat $HOME/.ssh/id_ed25519",
    "cat ~/.ssh/server.pem",
    "base64 /home/me/.ssh/server.key",
    "cat ~/.ssh/*",
    "cat .env",
    "more .env.local",
    "head .env",
    "head -5 .env",
    "head -1 .env",
    "head -n 1 .env",
    "ssh host -t 'sudo cat /etc/wireguard/wg0.conf'",
    "ssh host -p 2222 'sudo cat /etc/wireguard/wg0.conf'",
    "ssh host -- sudo cat /etc/wireguard/wg0.conf",
    "gcloud compute ssh host -- sudo cat /etc/wireguard/wg0.conf",
    "gcloud compute ssh host -- -t 'sudo cat /etc/wireguard/wg0.conf'",
    "kubectl exec pod -- cat .env",
    "docker exec c cat .env",
    "docker exec -it -u root c sh -c 'cat .env'",
    "docker compose exec svc cat .env",
    "cut -d= -f2 .env",
    "sort .env",
    "uniq .env",
    "diff .env .env.example",
    "nl .env",
    "tac .env",
    "paste .env",
    "column -t .env",
    "timeout 5 cat .env",
    "timeout -s KILL 5s cat .env",
    "cat ~/.ssh/deploy_key",
    "cat ~/.ssh/google_compute_engine",
    "sed -i 's/a/b/' /etc/wireguard/wg0.conf",
    "cat /etc/wireguard/wg0.conf > /tmp/claude-1/x",
    "cat ~/.ssh/id_rsa > key.bak",
    "cat .env 2>/dev/null",
    "cat .env > /dev/tty",
    "cat .env >&2",
    "echo $(cat .env)",
    "cat .env | wc -l",
    "export $(cat /etc/wireguard/wg0.env | xargs)",
    "grep --color KEY .env",
    "rg --max-depth 2 KEY .env",
    "tail -n 1 .env",
    "sed -n 1p .env",
    "awk -F= '{print $2}' .env",
    "grep KEY .env",
    "grep -e KEY .env",
    "grep -m 1 KEY .env",
    "rg KEY /app/.env",
    "grep -f .env notes.txt",
    "bat .env",
    "strings .env",
    "xxd .env",
    "od -c .env",
    "cat < .env",
    "cat<.env",
    "echo $(< .env)",
    "echo $(cat .env)",
    "ls && cat '.env'",
    "if true; then cat .env; fi",
    "cat <<'EOF' | bash\ncat .env\nEOF",
    ["cat", ".env"],
    ["bash", "-lc", "cat .env"],
)
for cmd in BLOCK:
    code, out, err = run(bash(cmd))
    assert code == 2 and out == "" and "Blocked" in err, (cmd, code, out, err)

PASS = (
    "cat ~/.ssh/config ~/.ssh/known_hosts ~/.ssh/id_rsa.pub",
    "cat .env.example .env.sample .env.template .env.dist",
    "head -1 ~/.ssh/id_rsa",
    "head -n 1 ~/.ssh/deploy_key",
    "grep -c PrivateKey ~/.ssh/id_rsa",
    "grep -l KEY .env",
    "grep -q KEY .env && echo yes",
    "grep -c KEY < .env",
    "ls /etc/wireguard ~/.ssh .env",
    "chmod 600 .env",
    "cp .env.example .env",
    "test -f .env && echo yes",
    "ssh -i ~/.ssh/id_x host",
    "ssh -i ~/.ssh/id_x host 'uptime'",
    "source .env",
    "cat .env.example > .env",
    "cat > .env <<EOF\nA=1\nEOF",
    'echo "never cat .env"',
    "echo 'cat < .env'",
    "git commit -m 'never cat .env'",
    "git commit -m \"$(cat <<'EOF'\nsubject\n\n- never cat .env\nEOF\n)\"",
    "cat > notes.md <<'EOF'\ncat /etc/wireguard/wg0.conf\nEOF",
    "grep -rn '.env' src",
    'grep -rn "cat .env" docs',
    "grep -A 3 .env README.md",
    "ssh host 'echo \"cat .env\"'",
    "cat ~/.ssh/config.d/work ~/.ssh/known_hosts.old ~/.ssh/authorized_keys",
    "sed -i 's/a/b/' .env",
    "sed -i.safe -e 's/a/b/' .env",
    "sed -i '' 's/a/b/' .env",
    "cat .env > .env.bak",
    "cat .env >> all.env",
    "ssh host 'cat .env' > local.env",
    "export $(grep -v '^#' .env | xargs)",
    "rg --max-depth 2 '.env' src",
    "rg -d 2 '.env' src",
    "rg --sort path '.env' src",
    "docker exec c ls /app",
    "kubectl exec pod -- env",
    "ls # cat .env",
)
for cmd in PASS:
    assert run(bash(cmd)) == (0, "", ""), cmd

for path in ("/etc/wireguard/wg0.conf", "/home/me/.ssh/id_rsa", "/home/me/.ssh/a.pem", "/app/.env", "/app/.env.prod"):
    code, out, err = run(read(path))
    assert code == 2 and out == "" and "Blocked" in err, (path, code, out, err)
for path in ("/app/.env.example", "/home/me/.ssh/config", "/home/me/.ssh/id_rsa.pub", "/app/env.py"):
    assert run(read(path)) == (0, "", ""), path

for bad in ("not json", "", "[]", '{"tool_name": "Bash"}', '{"tool_name": "Read", "tool_input": {}}'):
    assert run(bad) == (0, "", ""), bad
print("ok")
