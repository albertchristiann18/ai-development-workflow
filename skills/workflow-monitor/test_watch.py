#!/usr/bin/env python3
"""Self-check for watch.py. Run: python3 test_watch.py"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent
TMP = Path(tempfile.mkdtemp())
HOME, FAKE, BIN = TMP / "home", TMP / "fake", TMP / "bin"
for d in (HOME / ".claude/projects/p", HOME / ".codex/sessions/2000/01/01", HOME / ".codex/skills", FAKE, BIN):
    d.mkdir(parents=True)

# fake herdr: call N prints file N, else file "last", else fails
(BIN / "herdr").write_text("""#!/bin/sh
n=$(($(cat "$FAKE/count" 2>/dev/null || echo 0)+1))
echo $n > "$FAKE/count"
f="$FAKE/$n"
[ -f "$f" ] || f="$FAKE/last"
[ -f "$f" ] || { echo boom >&2; exit 1; }
cat "$f"
""")
(BIN / "herdr").chmod(0o755)

FAST = ("--interval", "0.02", "--idle-for", "0.1")


def agent(sid="c1", status="working", pane="w1:p1", kind="claude", title="worker"):
    a = {"agent": kind, "agent_status": status, "pane_id": pane, "terminal_title_stripped": title}
    if sid:
        a["agent_session"] = {"value": sid}
    return a


def listing(*agents):
    return json.dumps({"result": {"agents": list(agents)}})


def run(command, *responses, last=None, target="worker", args=FAST, script=SKILL / "watch.py"):
    for f in FAKE.iterdir():
        f.unlink()
    for n, text in enumerate(responses, 1):
        (FAKE / str(n)).write_text(text)
    if last is not None:
        (FAKE / "last").write_text(last)
    env = {**os.environ, "HOME": str(HOME), "FAKE": str(FAKE), "HERDR_PANE_ID": "w9:p9",
           "PATH": f"{BIN}{os.pathsep}{os.environ['PATH']}"}
    return subprocess.run([sys.executable, str(script), command, target, *args],
                          capture_output=True, text=True, env=env, timeout=20)


def ok(result):
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def calls():
    return int((FAKE / "count").read_text())


def write(path, *entries):
    (HOME / path).write_text("".join((e if isinstance(e, str) else json.dumps(e)) + "\n" for e in entries))


def claude(text, size=1000, model="m", **extra):
    content = [{"type": "text", "text": t} for t in text] or [{"type": "tool_use"}]
    return {"type": "assistant", **extra,
            "message": {"model": model, "content": content, "usage": {"input_tokens": size}}}


def codex(type_, **payload):
    return {"type": "event_msg", "payload": {"type": type_, **payload}}


write(".claude/projects/p/c1.jsonl", claude(["old"]), claude(["one", "two"], 5000),
      claude(["side"], 9, isSidechain=True), claude(["fake"], 9, model="<synthetic>"), claude([], 6000), "{not json")
write(".claude/projects/p/c2.jsonl", claude(["big"], 200000))
write(".codex/sessions/2000/01/01/rollout-2000-x1.jsonl",
      codex("task_complete", last_agent_message="old"),
      codex("token_count", info={"last_token_usage": {"total_tokens": 7000}}),
      codex("task_complete", last_agent_message="finished"), "{not json")

# claude and codex tokens and last_reply
assert ok(run("status", last=listing(agent()))) == {
    "pane": "w1:p1", "agent": "claude", "session_id": "c1", "status": "working",
    "tokens": 6000, "last_reply": "one\ntwo"}
out = ok(run("status", last=listing(agent("x1", kind="codex")), target="w1:p1"))
assert (out["tokens"], out["last_reply"]) == (7000, "finished")

# missing transcript or session id: 0, never another session's file
for a in (agent("nope"), agent(None, kind="codex")):
    out = ok(run("status", last=listing(a)))
    assert (out["tokens"], out["last_reply"]) == (0, "")

assert ok(run("wait", last=listing(agent("c2"))))["event"] == "over_limit"
assert ok(run("wait", last=listing(agent("c2", "idle")), args=(*FAST, "--limit", "0")))["event"] == "idle"
assert ok(run("wait", last=listing(agent("c2", "blocked"))))["event"] == "blocked"

# idle only after the hold time; working resets it (without the reset, call 4 would fire)
idle, working = listing(agent(status="idle")), listing(agent())
out = ok(run("wait", idle, idle, working, last=listing(agent(status="done")),
             args=("--interval", "0.2", "--idle-for", "0.5")))
assert out["event"] == "idle" and calls() >= 6

# session id changes between polls
out = ok(run("wait", working, last=listing(agent("c2"))))
assert (out["event"], out["session_id"], out["tokens"]) == ("over_limit", "c2", 200000)

out = ok(run("wait", working, last=listing()))
assert (out["event"], out["pane"], out["session_id"]) == ("gone", "w1:p1", "c1")

# herdr failure (exit code or error payload) is never "gone"
for bad in (None, json.dumps({"error": "x"})):
    for command, expected in (("status", 1), ("wait", 5)):
        r = run(command, last=bad)
        assert r.returncode == 1 and r.stdout == "" and "herdr failed" in r.stderr and calls() == expected, r
        assert bad is not None or "boom" in r.stderr
# a success resets the failure count
assert ok(run("wait", "", "", "", "", working, "", last=listing()))["event"] == "gone"

# own pane ignored
both = listing(agent(), agent("c2", pane="w9:p9"))
assert ok(run("status", last=both))["pane"] == "w1:p1"
assert run("status", last=both, target="w9:p9").returncode == 2

# ambiguous or unknown target
for target in ("worker", "nobody"):
    r = run("wait", last=listing(agent(), agent(pane="w1:p2")), target=target)
    assert r.returncode == 2 and "w1:p1" in r.stderr and "w1:p2" in r.stderr and "worker" in r.stderr

# symlinked skill folder
link = HOME / ".codex/skills/workflow-monitor"
link.symlink_to(SKILL)
assert ok(run("status", last=working, script=link / "watch.py"))["tokens"] == 6000
print("ok")
