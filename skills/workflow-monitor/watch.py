#!/usr/bin/env python3
"""Watch a herdr agent: watch.py status <target> | watch.py wait <target> [--limit N] [--idle-for S] [--interval S]"""
import argparse
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HOOK = Path(__file__).resolve().parents[2] / "hooks/context-size-warn.py"
spec = importlib.util.spec_from_file_location("context_size_warn", HOOK)
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)


def list_agents():
    out = subprocess.run(["herdr", "agent", "list"], capture_output=True, text=True, check=True, timeout=30).stdout
    agents = json.loads(out)["result"]["agents"]
    if not isinstance(agents, list) or not all(isinstance(a, dict) and "pane_id" in a for a in agents):
        raise ValueError("unexpected `herdr agent list` output")
    return agents


def find(agents, target):
    others = [a for a in agents if a.get("agent") and a["pane_id"] != os.environ.get("HERDR_PANE_ID")]
    matches = [a for a in others if target in (a["pane_id"], a.get("terminal_title_stripped"))]
    if len(matches) == 1:
        return matches[0]
    print(f"{len(matches)} agents match {target!r}. Panes:", file=sys.stderr)
    for a in matches or others:
        print(f"  {a['pane_id']}  {a.get('terminal_title_stripped')}", file=sys.stderr)
    sys.exit(2)


def session_id(a):
    return (a.get("agent_session") or {}).get("value")


def transcript(a):
    sid = session_id(a)
    pattern = {"claude": f".claude/projects/*/{sid}.jsonl",
               "codex": f".codex/sessions/**/rollout-*{sid}.jsonl"}.get(a["agent"])
    if not sid or not pattern:
        return None
    try:
        return max(Path.home().glob(pattern), key=lambda p: p.stat().st_mtime, default=None)
    except OSError:
        return None


def tokens(a):
    path = transcript(a)
    try:
        return (hook.context_size(path) if path else None) or 0
    except OSError:
        return 0


def last_reply(a):
    path = transcript(a)
    try:
        lines = path.read_bytes().split(b"\n") if path else []
    except OSError:
        return ""
    for line in reversed(lines):
        try:
            entry = json.loads(line)
            if a["agent"] == "codex":
                p = entry["payload"]
                if entry["type"] == "event_msg" and p["type"] == "task_complete":
                    return p.get("last_agent_message") or ""
            elif entry["type"] == "assistant" and not entry.get("isSidechain"):
                msg = entry["message"]
                text = "\n".join(b["text"] for b in msg["content"] if b["type"] == "text")
                if text and msg.get("model") != "<synthetic>":
                    return text
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    return ""


def report(a, size, **extra):
    print(json.dumps({"pane": a["pane_id"], "agent": a["agent"], "session_id": session_id(a),
                      "status": a.get("agent_status"), "tokens": size, "last_reply": last_reply(a), **extra}))


def wait(args):
    seen = idle_since = None
    failures = 0
    while True:
        try:
            agents = list_agents()
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as e:
            failures += 1
            if failures >= 5:
                sys.exit(f"herdr failed {failures} times in a row: {getattr(e, 'stderr', None) or repr(e)}")
            time.sleep(args.interval)
            continue
        failures = 0
        if seen is None:
            seen = find(agents, args.target)
        a = next((x for x in agents if x["pane_id"] == seen["pane_id"] and x.get("agent")), None)
        if a is None:  # the other fields are the last ones seen
            return report(seen, tokens(seen), event="gone")
        seen = a
        size = tokens(a)
        status = a.get("agent_status")
        if status not in ("idle", "done"):
            idle_since = None
        elif idle_since is None:
            idle_since = time.monotonic()
        if status == "blocked":
            event = "blocked"
        elif args.limit > 0 and size >= args.limit:
            event = "over_limit"
        elif idle_since is not None and time.monotonic() - idle_since >= args.idle_for:
            event = "idle"
        else:
            time.sleep(args.interval)
            continue
        return report(a, size, event=event)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["status", "wait"])
    parser.add_argument("target", help="pane id or exact terminal title")
    parser.add_argument("--limit", type=int, default=150000, help="tokens; 0 disables")
    parser.add_argument("--idle-for", type=float, default=120)
    parser.add_argument("--interval", type=float, default=15)
    args = parser.parse_args()
    if args.command == "wait":
        return wait(args)
    try:
        agents = list_agents()
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as e:
        sys.exit(f"herdr failed: {getattr(e, 'stderr', None) or repr(e)}")
    a = find(agents, args.target)
    report(a, tokens(a))


if __name__ == "__main__":
    main()
