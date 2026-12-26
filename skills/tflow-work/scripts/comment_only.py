#!/usr/bin/env python3
"""Screen tracked changes from BASE (default HEAD) to the working tree.

Exit 0 means the changes look like ordinary comments. Review and test separately.
Exit 1 means manual review is required. Run from the project root.
"""
import io
import os
from pathlib import Path
import re
import subprocess
import sys
import tokenize

SLASH = set("js mjs cjs ts c h cc cpp hpp cs java kt kts swift go rs scala dart zig proto".split())
HASH = set("sh bash zsh fish rb yml yaml toml pl r nix ex exs conf cfg tf gd".split())
PROTECTED = re.compile(
    r"^(?:#!|//!|///|/\*[*!+]|//go:|//\s*\+build)|"
    r"@|\b(?:coding[:=]|type:|noqa|nosec|fmt:|eslint|prettier|pragma|pylint|"
    r"ruff|mypy|istanbul|sourceMappingURL|license|copyright|SPDX|DO NOT EDIT)", re.I
)


def python_code(text):
    lines = text.split("\n")
    for token in tokenize.generate_tokens(io.StringIO(text).readline):
        if token.type == tokenize.ERRORTOKEN:
            raise ValueError("ambiguous Python syntax")
        if token.type == tokenize.COMMENT and not PROTECTED.search(token.string):
            row, col = token.start
            lines[row - 1] = lines[row - 1][:col].rstrip(" \t") or None
    return [line for line in lines if line is not None]


def comment_start(line, marker, ext):
    pos = 0
    while pos < len(line):
        ch = line[pos]
        if ch in {"'", '"', "`"}:
            pos += 1
            while pos < len(line) and line[pos] != ch:
                pos += 2 if line[pos] == "\\" else 1
            if pos >= len(line):
                raise ValueError("multiline or ambiguous quote")
        elif marker and line.startswith(marker, pos):
            if marker == "--" and line[pos + 2:pos + 3].strip():
                raise ValueError("ambiguous SQL --")
            return pos
        elif marker != "#" and line.startswith("/*", pos):
            return pos
        elif ch == "/" and ext in {"js", "mjs", "cjs", "ts"}:
            if "//" in line[pos:] or "/*" in line[pos:]:
                raise ValueError("possible regex containing a comment marker")
        pos += 1
    return pos


def simple_code(text, ext):
    """Strip only standalone or trailing comments in simple lexical contexts."""
    if ext in SLASH:
        marker = "//"
    elif ext in HASH:
        marker = "#"
    elif ext == "sql":
        marker = "--"
    elif ext == "css":
        marker = None
    else:
        raise ValueError("unsupported format")

    if (
        '\\\n' in text or '"""' in text or "'''" in text
        or ext in HASH and re.search(r"<<|[|>][-+0-9]*[ \t]*(?:#.*)?$", text, re.M)
        or ext == "go" and ('"C"' in text or '`C`' in text)
        or ext == "sql" and re.search(r"\$\w*\$", text)
        or ext == "java" and r"\u" in text
        or ext in {"cc", "cpp", "hpp", "h"} and 'R"' in text
    ):
        raise ValueError("possible multiline literal, continuation or cgo preamble")

    output = []
    block = None
    for line in text.split("\n"):
        if block is not None:
            block.append(line)
            if "/*" in line:
                raise ValueError("nested comment")
            if "*/" in line:
                if line.partition("*/")[2].strip():
                    raise ValueError("code after block")
                if PROTECTED.search("\n".join(block).lstrip()):
                    output.extend(block)
                block = None
            continue

        pos = comment_start(line, marker, ext)
        if line.startswith("/*", pos):
            inside, end, tail = line[pos + 2:].partition("*/")
            if "/*" in inside or tail.strip():
                raise ValueError("nested or inline block")
            if not end:
                if line[:pos].strip():
                    raise ValueError("multiline block after code")
                block = [line]
                continue
        if pos == len(line) or PROTECTED.search(line[pos:]):
            output.append(line)
        elif pos and not line[pos - 1].isspace():
            raise ValueError("ambiguous comment boundary")
        elif line[:pos].strip():
            output.append(line[:pos].rstrip(" \t"))
    if block is not None:
        raise ValueError("unclosed block")
    return output


def code(data, ext):
    if b"\0" in data:
        raise ValueError("binary data")
    text = data.decode("utf-8").replace("\r\n", "\n")
    if any(ch in text for ch in ("\r", "\u2028", "\u2029")):
        raise ValueError("ambiguous line separator")
    lines = python_code(text) if ext == "py" else simple_code(text, ext)
    return lines or [""]


def git(*args):
    return subprocess.check_output(["git", *args])


def check(base):
    if git("rev-parse", "--show-prefix").strip():
        raise ValueError("run from the project root")
    records = git("diff", "--raw", "--no-abbrev", "-z", "--no-renames", "--no-ext-diff",
                  "--ignore-submodules=none", "--end-of-options", base, "--").split(b"\0")
    bad = []
    for header, name in zip(records[::2], records[1::2]):
        old, new, blob, _, status = header[1:].split()
        path = Path(os.fsdecode(name))
        if status != b"M" or old != new or old not in (b"100644", b"100755"):
            bad.append(f"{path}: file or mode change")
            continue
        try:
            ext = path.suffix[1:].lower()
            if code(git("cat-file", "blob", blob), ext) != code(path.read_bytes(), ext):
                bad.append(f"{path}: code, layout or protected comment changed")
        except (ValueError, tokenize.TokenError, SyntaxError, OSError) as e:
            bad.append(f"{path}: {e}")
    return bad


if __name__ == "__main__":
    try:
        bad = check(sys.argv[1] if len(sys.argv) > 1 else "HEAD")
    except (ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"cannot check diff: {error}")
    for reason in bad:
        print(reason)
    print("comment-only" if not bad else f"{len(bad)} file(s) need review")
    sys.exit(1 if bad else 0)
