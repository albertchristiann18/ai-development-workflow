#!/usr/bin/env python3
"""Self-check for slack-lookup-only-guard.py. Run: python3 test_slack_lookup_only_guard.py"""
import json
import os
import subprocess
import sys

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "slack-lookup-only-guard.py")
REASON = "Slack is only for the `lookup` agent. Send this Slack question to `lookup`."


def run(stdin: str) -> str:
    return subprocess.run([sys.executable, HOOK], input=stdin, capture_output=True, text=True, check=True).stdout


def call(**extra):
    return json.dumps({"tool_name": "mcp__claude_ai_Slack__slack_search_public", "tool_input": {}, **extra})


# lookup: allowed with no output
assert run(call(agent_type="lookup")) == ""

# everything else is denied
for bad in (call(), call(agent_type=""), call(agent_type=None), call(agent_type="explorer"),
            call(agent_type="general-purpose"), call(agent_type="Lookup"), "not json", "", '["lookup"]'):
    out = json.loads(run(bad))["hookSpecificOutput"]
    assert out["permissionDecision"] == "deny", bad
    assert out["permissionDecisionReason"] == REASON, bad
print("ok")
