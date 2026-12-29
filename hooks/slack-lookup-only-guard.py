#!/usr/bin/env python3
"""PreToolUse hook (matcher `mcp__claude_ai_Slack__.*`): only the `lookup`
subagent may call the claude.ai Slack connector's tools.

Allowed calls print nothing, so the normal permission flow continues. Anything
else is denied, including malformed stdin (fail closed: the matcher already
limits this hook to Slack).
"""
import json
import sys

REASON = "Slack is only for the `lookup` agent. Send this Slack question to `lookup`."


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        data = None
    if isinstance(data, dict) and data.get("agent_type") == "lookup":
        return 0
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": REASON,
        }
    }))
    return 0


if __name__ == "__main__":
    sys.exit(main())
