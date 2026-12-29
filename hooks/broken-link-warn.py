#!/usr/bin/env python3
"""PostToolUse hook (Bash, Claude Code only): after a command that can move files, warn about installed
symlinks that point into this repo at a file that no longer exists. Never blocks."""
import json
import os
import re
import sys
from pathlib import Path

REPO = str(Path(__file__).resolve().parents[1]) + os.sep
# loose on purpose: a false match only costs one quick scan
MAY_MOVE = re.compile(r"\b(mv|rm|checkout|switch|pull|merge|stash|restore)\b")


def broken_links():
    home = Path.home()
    found = []
    for tool in (".claude", ".codex"):
        for sub in ("agents", "rules", "skills"):
            for link in sorted((home / tool / sub).glob("*")):
                target = os.path.realpath(str(link))
                if link.is_symlink() and target.startswith(REPO) and not os.path.exists(target):
                    found.append("%s -> %s" % (link, target))
    return found


def main() -> None:
    try:
        data = json.load(sys.stdin)
        if data["tool_name"] != "Bash" or not MAY_MOVE.search(str(data["tool_input"]["command"])):
            return
        found = broken_links()
        if found:
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "PostToolUse",
                "additionalContext": "Broken symlinks into the setup repo:\n%s\nRe-run setup/install.sh." % "\n".join(found),
            }}))
    except Exception:
        pass  # a warning must never break the tool call


if __name__ == "__main__":
    main()
