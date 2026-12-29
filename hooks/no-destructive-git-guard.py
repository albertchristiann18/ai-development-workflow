#!/usr/bin/env python3
"""PreToolUse hook (Claude Code and Codex): block destructive git commands.

Permission deny rules and Codex exec-policy `.rules` match the command text, so
`git -C /any/repo reset --hard` slips through them. This hook skips git's global
options (`-C <path>`, `-c <kv>`, `--git-dir`, `--work-tree`, `--no-pager`, …)
and judges the real subcommand.

Blocked: `clean`, `rebase`, `rm`, `filter-branch`; `reset` with `--hard`;
`branch` with `-D` (also inside a combined flag like `-Df`), or a delete flag
(`-d`/`--delete`) together with a force flag (`-f`/`--force`); `commit` with
`-a`/`--all` together with a pathspec.

Parsing is shell_parse.py: quoted text and heredoc bodies (unless fed to a shell)
are not commands; wrappers such as sudo are skipped.

To block: reason on stderr, exit 2 (Codex treats that as a block). Bad or
missing JSON, other tools, or no match: print nothing, exit 0. If the command
cannot be parsed (shell_parse.py missing or broken), any command mentioning
git is blocked: this guard protects data, so it never fails open.
"""
import json
import shlex
import sys
from typing import List, Optional

try:
    import shell_parse
except Exception:
    shell_parse = None  # check() then raises and main() blocks

# Global options that consume the next token as their argument.
OPT_WITH_ARG = {"-C", "-c", "--git-dir", "--work-tree"}
ALWAYS_BLOCKED = {"clean", "rebase", "rm", "filter-branch"}
# `git commit` options whose value may be the next token. -S and -u only take an attached value.
COMMIT_SHORT_WITH_ARG = "mFCct"
COMMIT_LONG_WITH_ARG = {
    "--message", "--file", "--reuse-message", "--reedit-message", "--fixup", "--squash",
    "--author", "--date", "--template", "--cleanup", "--trailer",
}


def blocked(tokens: List[str]) -> Optional[str]:
    """Return the blocked command text for one segment, or None."""
    name, args = shell_parse.command_of(tokens)
    if name != "git":
        return None
    i = 0
    while i < len(args) and args[i].startswith("-"):
        i += 2 if args[i] in OPT_WITH_ARG else 1
    if i >= len(args):
        return None
    sub, args = args[i], args[i + 1:]
    if sub in ALWAYS_BLOCKED:
        return "git " + sub
    if sub == "reset" and "--hard" in args:
        return "git reset --hard"
    if sub == "branch":
        short = [a[1:] for a in args if a.startswith("-") and not a.startswith("--")]
        has = lambda letter, long: long in args or any(letter in s for s in short)
        # -D, or a delete flag (-d/--delete) together with a force flag (-f/--force)
        if any("D" in s for s in short) or (has("d", "--delete") and has("f", "--force")):
            return "git branch -D"
    return None


def commit_all_with_path(tokens: List[str]) -> bool:
    """True for `git commit` with -a/--all and a pathspec (tokens without redirections)."""
    name, args = shell_parse.command_of(tokens)
    if name != "git":
        return False
    i = 0
    while i < len(args) and args[i].startswith("-"):
        i += 2 if args[i] in OPT_WITH_ARG else 1
    if args[i:i + 1] != ["commit"]:
        return False
    all_flag = path = False
    rest = iter(args[i + 1:])
    for arg in rest:
        if arg == "--":
            path = path or next(rest, None) is not None
            break
        if arg.startswith("--"):
            all_flag = all_flag or arg == "--all"
            if arg in COMMIT_LONG_WITH_ARG:
                next(rest, None)
        elif arg.startswith("-") and len(arg) > 1:
            for j, letter in enumerate(arg[1:], 1):
                if letter in "Su":
                    break
                if letter in COMMIT_SHORT_WITH_ARG:
                    if j == len(arg) - 1:
                        next(rest, None)
                    break
                all_flag = all_flag or letter == "a"
        else:
            path = True
    return all_flag and path


def check(command: str) -> Optional[str]:
    """Return the reason to block, or None."""
    for seg in shell_parse.segments(shell_parse.strip_heredocs(command)):
        tokens = shell_parse.parse(*seg)[0]
        hit = blocked(tokens)
        if hit:
            return (
                "Blocked `%s`: the user's rule forbids destructive git commands "
                "(clean, rebase, rm, filter-branch, reset --hard, branch -D) "
                "unless they explicitly change the rule." % hit
            )
        if commit_all_with_path(tokens):
            return (
                "Blocked `git commit -a` with a path: stage only the intended paths, "
                "then commit without -a."
            )
    return None


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    if not isinstance(data, dict) or data.get("tool_name") != "Bash":
        return 0
    tool_input = data.get("tool_input")
    if not isinstance(tool_input, dict):
        return 0
    command = tool_input.get("command")
    if isinstance(command, list):
        command = " ".join(shlex.quote(str(a)) for a in command)
    if not isinstance(command, str):
        return 0
    try:
        reason = check(command)
    except Exception as error:
        reason = None
        if "git" in command:
            reason = (
                "Blocked: the git guard could not check this command (%s: %s). "
                "Fix hooks/shell_parse.py." % (type(error).__name__, error)
            )
    if not reason:
        return 0
    sys.stderr.write(reason + "\n")
    return 2


if __name__ == "__main__":
    sys.exit(main())
