"""Record real skill use from local agent session logs into ~/.tflow/usage.json.

A use is explicit: a Skill tool call, a /slash command, or a tool call that
opens skills/<name>/SKILL.md. Skill listings inside system prompts are ignored.

History is kept per session and merged on every run, so counts survive after
the agent deletes its own logs (Claude Code: 30 days by default). Only skill
names, session ids, counts, dates, project dirs and agent names are stored,
never prompt text. Nothing leaves the machine.

Usage: python3 -I scan.py [--out PATH]   prints a one-line summary.
"""
import argparse, collections, glob, json, os, re

HOME = os.path.expanduser("~")
SKILL_PATH = re.compile(r"skills/([A-Za-z0-9_.:-]+)/SKILL\.md")
CMD = re.compile(r"<command-name>/?([A-Za-z0-9_.:-]+)</command-name>")

# session id -> skill -> [n, project, last_date, agent]
found = collections.defaultdict(dict)


def hit(name, agent, session, project, ts):
    name = name.split(":")[-1]  # plugin:skill -> skill
    rec = found[session].setdefault(name, [0, project or "", "", agent])
    rec[0] += 1
    if project and not rec[1]:
        rec[1] = project
    if ts and ts[:10] > rec[2]:
        rec[2] = ts[:10]


def scan_claude():
    for f in glob.glob(f"{HOME}/.claude/projects/**/*.jsonl", recursive=True):
        sess = "claude:" + os.path.basename(f)
        with open(f, errors="ignore") as fh:
            for line in fh:
                if '"Skill"' not in line and "command-name" not in line and "SKILL.md" not in line:
                    continue
                try:
                    o = json.loads(line)
                except ValueError:
                    continue
                ts, cwd = o.get("timestamp", ""), o.get("cwd", "")
                content = (o.get("message") or {}).get("content")
                is_user = o.get("type") == "user"
                if is_user and isinstance(content, str):
                    for m in CMD.finditer(content):
                        hit(m.group(1), "claude", sess, cwd, ts)
                if not isinstance(content, list):
                    continue
                for c in content:
                    if not isinstance(c, dict):
                        continue
                    if is_user and c.get("type") == "text":
                        for m in CMD.finditer(c.get("text", "")):
                            hit(m.group(1), "claude", sess, cwd, ts)
                    if c.get("type") != "tool_use":
                        continue
                    inp = c.get("input") or {}
                    if c.get("name") == "Skill" and inp.get("skill"):
                        hit(inp["skill"], "claude", sess, cwd, ts)
                    elif c.get("name") in ("Read", "Bash"):
                        for m in set(SKILL_PATH.findall(json.dumps(inp))):
                            hit(m, "claude", sess, cwd, ts)


def scan_codex():
    for f in glob.glob(f"{HOME}/.codex/sessions/**/*.jsonl", recursive=True):
        sess, cwd = "codex:" + os.path.basename(f), ""
        with open(f, errors="ignore") as fh:
            for line in fh:
                try:
                    o = json.loads(line)
                except ValueError:
                    continue
                p = o.get("payload") or {}
                if o.get("type") in ("session_meta", "turn_context") and p.get("cwd"):
                    cwd = p["cwd"]
                if p.get("type") not in ("function_call", "custom_tool_call", "local_shell_call"):
                    continue
                s = json.dumps(p.get("arguments") or p.get("input") or p.get("action") or "")
                for m in set(SKILL_PATH.findall(s)):
                    hit(m, "codex", sess, cwd, o.get("timestamp", ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=f"{HOME}/.tflow/usage.json")
    a = ap.parse_args()
    hist = {"version": 1, "sessions": {}}
    if os.path.exists(a.out):
        with open(a.out) as fh:
            hist = json.load(fh)
    scan_claude()
    scan_codex()
    hist["sessions"].update(found)  # a rescan replaces that session's record
    dates = [r[2] for s in hist["sessions"].values() for r in s.values() if r[2]]
    hist["first_seen"] = min(dates) if dates else ""
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    tmp = a.out + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(hist, fh, indent=1, sort_keys=True)
    os.replace(tmp, a.out)
    skills = {k for s in hist["sessions"].values() for k in s}
    print(f"{len(found)} sessions with skill use this scan; history: "
          f"{len(hist['sessions'])} sessions, {len(skills)} skills, since {hist['first_seen']}")


if __name__ == "__main__":
    main()
