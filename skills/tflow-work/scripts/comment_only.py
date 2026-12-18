#!/usr/bin/env python3
"""Check that a diff only adds or removes comments.

Usage: comment_only.py [BASE]   (default BASE: HEAD; compares the working tree to BASE)

Prints every changed line that is not a comment, blank, or a trailing comment
cut off a line whose code stayed the same. Exit 0: comment-only. Exit 1: look
at the printed lines. Docstrings and unknown file types always count as not
comment-only; a person decides those.
"""
import os
import subprocess
import sys

HASH = ("#",)
SLASH = ("//", "/*", "*", "*/")
DASH = ("--",)
SEMI = (";",)
ANGLE = ("<!--", "-->")
MARKERS = {
    **{e: HASH for e in "py sh bash zsh fish rb yml yaml toml pl r nix mk ex exs conf cfg tf gd".split()},
    **{e: SLASH for e in "js mjs cjs ts jsx tsx c h cc cpp hpp cs java kt kts swift go rs scala dart zig proto".split()},
    **{e: ("/*", "*", "*/") for e in "css scss less".split()},
    **{e: DASH for e in "sql lua hs elm".split()},
    **{e: SEMI for e in "lisp clj cljs el asm".split()},
    **{e: ANGLE for e in "html htm xml svg md".split()},
    "ini": HASH + SEMI,
    "php": HASH + SLASH,
    "vue": SLASH + ANGLE,
    "svelte": SLASH + ANGLE,
    "tex": ("%",),
    "erl": ("%",),
}
NAMES = {"Makefile": HASH, "Dockerfile": HASH, "Justfile": HASH, ".gitignore": HASH}


def markers(path):
    base = os.path.basename(path)
    return NAMES.get(base) or MARKERS.get(base.rsplit(".", 1)[-1].lower() if "." in base else "")


def is_comment(line, marks):
    s = line.strip()
    return not s or s.startswith(marks)


def trailing_cut(removed, added, marks):
    """removed == added + a trailing comment (or the reverse)."""
    for long, short in ((removed, added), (added, removed)):
        short = short.rstrip()
        if short and long.startswith(short) and long[len(short):].strip().startswith(marks):
            return True
    return False


def check(base):
    diff = subprocess.run(["git", "diff", "-U0", "--no-color", base], capture_output=True, text=True, check=True).stdout
    bad, path, marks, minus, plus = [], None, None, [], []

    def flush():
        if marks is None:
            bad.extend(f"{path}: unknown file type: {l}" for l in minus + plus)
        else:
            code_minus = [l for l in minus if not is_comment(l, marks)]
            code_plus = [l for l in plus if not is_comment(l, marks)]
            if len(code_minus) == len(code_plus) and all(trailing_cut(m, p, marks) for m, p in zip(code_minus, code_plus)):
                pass
            else:
                bad.extend(f"{path}: -{l}" for l in code_minus)
                bad.extend(f"{path}: +{l}" for l in code_plus)
        minus.clear()
        plus.clear()

    header = False
    for line in diff.splitlines():
        if line.startswith("diff --git") or line.startswith("@@"):
            if minus or plus:
                flush()
            header = line.startswith("diff --git")
            continue
        if header:
            if line.startswith(("+++ ", "--- ")) and line[4:] != "/dev/null":
                path = line[6:]
                marks = markers(path)
            continue
        if line.startswith("-"):
            minus.append(line[1:])
        elif line.startswith("+"):
            plus.append(line[1:])
    if minus or plus:
        flush()
    return bad


if __name__ == "__main__":
    bad = check(sys.argv[1] if len(sys.argv) > 1 else "HEAD")
    for b in bad:
        print(b)
    print("comment-only" if not bad else f"{len(bad)} line(s) are not comments")
    sys.exit(1 if bad else 0)
