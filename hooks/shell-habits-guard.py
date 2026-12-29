#!/usr/bin/env python3
"""PreToolUse hook (Bash, Claude Code only): block two recurring shell mistakes.

- `go install <local path>` without `-C <dir>`.
- Writing temp files under /tmp or /private/tmp (the claude-* scratchpads pass).

shortcut: only redirects, tee, touch, mkdir, cp and mv are seen as writes; remote
(ssh) commands, `bash -c` strings and `go install` without a path pass; add them when
one slips through.

To block: reason on stderr, exit 2. Anything else: silent, exit 0.
"""
import json
import os
import re
import shlex
import sys
from typing import List, Optional

import shell_parse

TEMP = re.compile(r"^(/private)?/tmp(/(?!claude-)|$)")
WRITE_OPS = {">", ">>", ">|", ">&", "<>"}
# options whose separate value is not a written path
SKIP_VALUE = {"mkdir": {"-m"}, "touch": {"-r", "-d", "-t"}, "tee": set()}
GO_WITH_ARG = {"-tags", "-ldflags", "-gcflags", "-asmflags", "-mod", "-modfile", "-overlay", "-pgo", "-p", "-o"}


def positionals(args: List[str], with_value: set) -> List[str]:
    found = []
    rest = iter(args)
    for arg in rest:
        if arg in with_value:
            next(rest, None)
        elif not arg.startswith("-"):
            found.append(arg)
    return found


def written(name: Optional[str], args: List[str]) -> List[str]:
    if name in SKIP_VALUE:
        return positionals(args, SKIP_VALUE[name])
    if name not in ("cp", "mv"):
        return []
    for i, arg in enumerate(args):
        if arg.startswith("--target-directory="):
            return [arg.split("=", 1)[1]]
        if arg in ("-t", "--target-directory"):
            return args[i + 1:i + 2]
    paths = positionals(args, set())
    return paths[-1:] if len(paths) > 1 else []


def local_go_install(args: List[str]) -> bool:
    if args[:1] != ["install"] or any(a == "-C" or a.startswith("-C=") for a in args):
        return False
    return any(
        "@" not in p and (p in (".", "..") or p.startswith(("./", "../", "/", "~")))
        for p in positionals(args[1:], GO_WITH_ARG)
    )


def reason(command: str) -> Optional[str]:
    for seg in shell_parse.segments(shell_parse.strip_heredocs(command, keep_shell=False)):
        tokens, redirects = shell_parse.parse(*seg)
        name, args = shell_parse.command_of(tokens)
        if name == "go" and local_go_install(args):
            return "Blocked `go install <local path>`: use `go -C <repo> install ./cmd/<name>`."
        for path in written(name, args) + [t for _, op, t in redirects if op in WRITE_OPS]:
            if path and TEMP.match(os.path.normpath(path)):
                return "Blocked a write to %s: put temp files in the session scratchpad." % path
    return None


def main() -> int:
    try:
        data = json.load(sys.stdin)
        if data["tool_name"] != "Bash":
            return 0
        command = data["tool_input"]["command"]
        if isinstance(command, list):
            command = " ".join(shlex.quote(str(a)) for a in command)
        hit = reason(command)
    except Exception:
        return 0  # fail open on bad input
    if not hit:
        return 0
    sys.stderr.write(hit + "\n")
    return 2


if __name__ == "__main__":
    sys.exit(main())
