"""Small quote-aware shell splitting shared by the guard hooks (not a hook itself).

shortcut: not a shell parser. Code inside a double-quoted "$(...)" is not inspected;
use a real parser if the guards ever need to be more than accident protection.
"""
import os
import re
import shlex
from typing import List, Optional, Tuple

SEP = re.compile(r"[\n\r;()`]|\|\||(?<!>)\||&&|(?<![<>])&(?!>)")
ENV_ASSIGN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
REDIRECT = re.compile(r"(&|(?<!\S)\d+)?(<<<|<<-?|<>|<&|>>|>\||>&|<|>)[ \t]*([^\s<>]*)")
HEREDOC = re.compile(r"(?<!<)<<(?!<)-?[ \t]*(?:(['\"])([^'\"\n]+)\1|\\?([A-Za-z_][\w-]*))")
SHELL_LINE = re.compile(r"(?<![\w.-])(?:ssh|bash|sh|zsh)(?![\w./-])")
KEYWORDS = {"then", "do", "else", "elif", "if", "while", "until", "!", "{"}
# wrapper command -> its options that take a separate value
WRAPPERS = {
    "sudo": {"-u", "-g", "-p", "-C", "-h", "-r", "-t", "-U", "-D", "-R", "-T"},
    "env": {"-u", "-C"},
    "nice": {"-n"},
    "timeout": {"-s", "-k", "--signal", "--kill-after"},
    "command": set(), "builtin": set(), "exec": set(), "nohup": set(), "time": set(),
}


def strip_heredocs(command: str, keep_shell: bool = True) -> str:
    """Drop heredoc bodies; with keep_shell, keep those fed to a shell or ssh."""
    lines = command.split("\n")
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        i += 1
        if keep_shell and SHELL_LINE.search(line):
            continue
        for m in HEREDOC.finditer(line):
            end = next((j for j in range(i, len(lines)) if lines[j].strip() == (m.group(2) or m.group(3))), None)
            if end is not None:
                i = end + 1
    return "\n".join(out)


def lex(command: str) -> Tuple[str, str]:
    """Return (text without comments, same-length mask with quoted/escaped chars as 'X')."""
    command = command.replace("\\\n", "  ")
    text, mask, quote, i = [], [], None, 0
    while i < len(command):
        c = command[i]
        if c == "\\" and quote != "'" and i + 1 < len(command):
            text.append(command[i:i + 2])
            mask.append("XX")
            i += 2
            continue
        if quote is None and c == "#" and (i == 0 or command[i - 1] in " \t\n;|&("):
            end = command.find("\n", i)
            end = len(command) if end < 0 else end
            text.append(" " * (end - i))
            mask.append(" " * (end - i))
            i = end
            continue
        text.append(c)
        if quote is None:
            quote = c if c in "'\"" else None
            mask.append("X" if quote else c)
        else:
            mask.append("X")
            if c == quote:
                quote = None
        i += 1
    text = "".join(text)
    # unterminated quote: split on the raw text, over-splitting is the safe side for a guard
    return text, text if quote else "".join(mask)


def segments(command: str) -> List[Tuple[str, str]]:
    text, mask = lex(command)
    parts, start = [], 0
    for m in SEP.finditer(mask):
        parts.append((text[start:m.start()], mask[start:m.start()]))
        start = m.end()
    parts.append((text[start:], mask[start:]))
    return parts


def tokenize(text: str) -> List[str]:
    try:
        return shlex.split(text, posix=True)
    except ValueError:
        return text.split()


def parse(text: str, mask: str) -> Tuple[List[str], List[Tuple[str, str, str]]]:
    """Split one segment into (tokens without redirections, [(fd, operator, target)])."""
    redirects, rest, last = [], [], 0
    for m in REDIRECT.finditer(mask):
        target = "".join(tokenize(text[m.start(3):m.end(3)]))
        redirects.append((m.group(1) or "", m.group(2), target))
        rest.append(text[last:m.start()])
        last = m.end()
    rest.append(text[last:])
    return tokenize(" ".join(rest)), redirects


def command_of(tokens: List[str]) -> Tuple[Optional[str], List[str]]:
    """Return (command name, args), skipping assignments, keywords and wrappers like sudo."""
    i = 0
    while i < len(tokens):
        name = os.path.basename(tokens[i])
        if ENV_ASSIGN.match(tokens[i]) or tokens[i] in KEYWORDS:
            i += 1
        elif name in WRAPPERS:
            i += 1
            while i < len(tokens) and tokens[i].startswith("-"):
                i += 2 if tokens[i] in WRAPPERS[name] else 1
            if name == "timeout":
                i += 1  # the duration
        else:
            return name, tokens[i + 1:]
    return None, []
