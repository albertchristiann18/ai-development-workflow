#!/usr/bin/env python3
"""PreToolUse hook (Bash and Read): block printing the content of secret files.

Secret: anything under /etc/wireguard; every file in .ssh except *.pub, config,
config.d/*, known_hosts* and authorized_keys; `.env` / `.env.<name>` except
example/sample/template/dist files. Outside /etc/wireguard these pass: grep -c/-l/-q;
for keys `head -1`; for .env `sed -i`, stdout sent to a file, and
`export $(... .env | xargs)`.

A guard against accidents, not a sandbox.
shortcut: misses globs like `.env*` or `id*`, `grep -r` over a folder, interpreters,
`git show`, `find -exec`, `xargs cat`, `kubectl exec` without `--`, `docker run` and a
quoted "$(cat .env)"; use permission deny rules or a sandbox when that matters.

To block: reason on stderr, exit 2. Anything else: silent, exit 0.
"""
import json
import os
import re
import shlex
import sys
from typing import List, Optional, Set, Tuple

import shell_parse

WIREGUARD = re.compile(r"^(/private)?/etc/wireguard(/|$)")
SAFE_ENV = (".example", ".sample", ".template", ".dist")
GREPS = {"grep", "egrep", "fgrep", "rg"}
READERS = GREPS | {
    "cat", "less", "more", "head", "tail", "sed", "awk", "bat", "strings", "xxd", "od", "base64",
    "cut", "sort", "uniq", "diff", "nl", "tac", "paste", "column",
}
# short options taking a value, for the commands whose first positional is a pattern or script
SHORT_WITH_ARG = {
    "grep": "efmABCdD", "egrep": "efmABCdD", "fgrep": "efmABCdD",
    "rg": "defgtTmABCEMrj", "sed": "ef", "awk": "Fvf",
}
LONG_WITH_ARG = {
    "--max-count", "--after-context", "--before-context", "--context",
    "--include", "--exclude", "--exclude-dir", "--glob", "--type",
}
# rg only: grep's --color takes no separate value
RG_LONG_WITH_ARG = {
    "--max-depth", "--maxdepth", "--sort", "--sortr", "--max-filesize", "--max-columns", "--threads",
    "--type-not", "--type-add", "--type-clear", "--iglob", "--ignore-file", "--encoding", "--engine",
    "--color", "--colors", "--replace", "--pre", "--pre-glob", "--path-separator",
    "--context-separator", "--field-match-separator", "--dfa-size-limit", "--regex-size-limit",
}
EXEC_WITH_ARG = {"-u", "-e", "-w", "--user", "--env", "--workdir", "--env-file", "--detach-keys", "--index"}
EXPORT_ENV = re.compile(r"\bexport[ \t]+\$\([^()\n]*\|[ \t]*xargs(?:[ \t]+-0)?[ \t]*\)")
TERMINALS = ("/dev/stdout", "/dev/stderr", "/dev/tty", "/dev/fd/")
SSH_WITH_ARG = {"-" + c for c in "bcDEeFIiJLlmOopQRSWwB"}


def secret(path: str) -> Optional[str]:
    """Return "wireguard", "key", "env" or None."""
    path = os.path.normpath(path) if path else ""
    if WIREGUARD.match(path):
        return "wireguard"
    parts = path.split("/")
    name = parts[-1]
    if ".ssh" in parts[:-1]:
        public = name.endswith(".pub") or name.startswith(("known_hosts", "authorized_keys"))
        if not (public or name == "config" or "config.d" in parts):
            return "key"
    if (name == ".env" or name.startswith(".env.")) and not name.endswith(SAFE_ENV):
        return "env"
    return None


def file_args(name: str, args: List[str]) -> Tuple[List[str], Set[str]]:
    """Return (arguments read as files, short flags seen)."""
    if name not in SHORT_WITH_ARG:
        return [a.split("=", 1)[-1] for a in args], set()
    files, positional, flags, has_script = [], [], set(), False
    rest = iter(args)
    for arg in rest:
        if arg == "--":
            positional.extend(rest)
        elif arg.startswith("--"):
            option, eq, value = arg.partition("=")
            flags.add(option)
            if option in ("--regexp", "--expression", "--file"):
                has_script = True
                value = value if eq else next(rest, "")
                if option == "--file":
                    files.append(value)
            elif (option in LONG_WITH_ARG or name == "rg" and option in RG_LONG_WITH_ARG) and not eq:
                next(rest, None)
        elif arg.startswith("-") and len(arg) > 1:
            for j, letter in enumerate(arg[1:], 1):
                if name == "sed" and letter == "i":
                    flags.add(letter)  # the rest is the backup suffix
                    break
                if letter in SHORT_WITH_ARG[name]:
                    value = arg[j + 1:] or next(rest, "")
                    has_script = has_script or letter in "ef"
                    if letter == "f":
                        files.append(value)
                    break
                flags.add(letter)
        else:
            positional.append(arg)
    return files + (positional if has_script else positional[1:]), flags


def reveals_nothing(kind: str, name: str, args: List[str], flags: Set[str], to_file: bool) -> bool:
    if kind == "wireguard":
        return False
    if name in GREPS and flags & {"c", "l", "q", "--count", "--files-with-matches", "--quiet", "--silent"}:
        return True
    if kind == "env":
        return to_file or (name == "sed" and bool(flags & {"i", "--in-place"}))
    if name == "head":
        for first in (["-1"], ["-n1"], ["-n", "1"]):
            if args[:len(first)] == first:
                return not any(a.startswith("-") for a in args[len(first):])
    return False


def after_options(args: List[str], i: int, with_value: Set[str]) -> int:
    """Index of the first non-option argument from i (`--` ends the options)."""
    while i < len(args) and args[i].startswith("-"):
        if args[i] == "--":
            return i + 1
        i += 2 if args[i] in with_value else 1
    return i


def remote_commands(name: Optional[str], args: List[str]) -> List[str]:
    """Command strings carried inside this command (ssh, sh -c, --command, exec)."""
    found = []
    if name == "ssh":
        host = after_options(args, 0, SSH_WITH_ARG)
        # ssh also takes options after the host; the remote shell re-joins the words
        found.append(" ".join(args[after_options(args, host + 1, SSH_WITH_ARG):]))
    elif name == "gcloud" and "--" in args:
        found.append(" ".join(args[after_options(args, args.index("--") + 1, SSH_WITH_ARG):]))
    elif name == "kubectl" and "exec" in args and "--" in args:
        found.append(" ".join(shlex.quote(a) for a in args[args.index("--") + 1:]))
    elif name in ("docker", "podman", "docker-compose") and "exec" in args:
        container = after_options(args, args.index("exec") + 1, EXEC_WITH_ARG)
        found.append(" ".join(shlex.quote(a) for a in args[container + 1:]))
    for i, arg in enumerate(args):
        is_dash_c = name in ("bash", "sh", "zsh") and re.match(r"^-[a-z]*c$", arg)
        if (is_dash_c or arg == "--command") and i + 1 < len(args):
            found.append(args[i + 1])
        elif arg.startswith("--command="):
            found.append(arg.split("=", 1)[1])
    return found


def blocked(command: str, to_file: bool = False) -> Optional[str]:
    """Return the secret path the command would print, or None."""
    # exporting a .env file into the environment prints nothing
    command = EXPORT_ENV.sub(
        lambda m: "export" if ".env" in m.group() and not re.search(r"wireguard|\.ssh", m.group()) else m.group(),
        command,
    )
    for seg in shell_parse.segments(shell_parse.strip_heredocs(command)):
        tokens, redirects = shell_parse.parse(*seg)
        name, args = shell_parse.command_of(tokens)
        saved = to_file or any(
            fd in ("", "1", "&") and op in (">", ">>", ">|") and target and not target.startswith(TERMINALS)
            for fd, op, target in redirects
        )
        for inner in remote_commands(name, args):
            hit = blocked(inner, saved)
            if hit:
                return hit
        files, flags = file_args(name, args) if name in READERS else ([], set())
        for path in files + [target for _, op, target in redirects if op in ("<", "<>")]:
            kind = secret(path)
            if kind and not reveals_nothing(kind, name, args, flags, saved):
                return path
    return None


def main() -> int:
    try:
        data = json.load(sys.stdin)
        tool, tool_input = data["tool_name"], data["tool_input"]
        if tool == "Read":
            path = tool_input["file_path"]
            hit = path if secret(path) else None
        elif tool == "Bash":
            command = tool_input["command"]
            if isinstance(command, list):
                command = " ".join(shlex.quote(str(a)) for a in command)
            hit = blocked(command)
        else:
            return 0
    except Exception:
        return 0  # fail open on bad input
    if not hit:
        return 0
    sys.stderr.write(
        "Blocked: this would print the content of a secret file (%s). Nothing under "
        "/etc/wireguard may be read. For .env files and private keys use a check that "
        "reveals no value: `grep -c`, `grep -l`, `grep -q` (`head -1` for .ssh keys only).\n" % hit
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
