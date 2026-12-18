"""Count real skill invocations in local Claude Code and Codex session logs.

Only counts explicit use: a Skill tool call, a /slash command, or a tool call
that reads or cats a skills/<name>/SKILL.md file. Skill listings inside system
or developer prompts are ignored. Nothing leaves this machine; output holds
skill names, counts, dates and project dirs only, never prompt text.
"""
import json, os, re, sys, collections, glob

HOME = os.path.expanduser("~")
SKILL_PATH = re.compile(r"skills/([A-Za-z0-9_.:-]+)/SKILL\.md")
CMD = re.compile(r"<command-name>/?([A-Za-z0-9_.:-]+)</command-name>")

uses = collections.defaultdict(lambda: {"n": 0, "sessions": set(), "projects": set(), "last": "", "agents": set()})


def hit(name, agent, session, project, ts):
    name = name.split(":")[-1]  # plugin:skill -> skill
    u = uses[name]
    u["n"] += 1
    u["sessions"].add(session)
    if project:
        u["projects"].add(project)
    u["agents"].add(agent)
    if ts and ts > u["last"]:
        u["last"] = ts


def scan_claude():
    for f in glob.glob(f"{HOME}/.claude/projects/**/*.jsonl", recursive=True):
        sess = os.path.basename(f)
        with open(f, errors="ignore") as fh:
            for line in fh:
                if '"Skill"' not in line and "command-name" not in line and "SKILL.md" not in line:
                    continue
                try:
                    o = json.loads(line)
                except Exception:
                    continue
                ts, cwd = o.get("timestamp", ""), o.get("cwd", "")
                msg = o.get("message") or {}
                content = msg.get("content")
                if o.get("type") == "user" and isinstance(content, str):
                    for m in CMD.finditer(content):
                        hit(m.group(1), "claude", sess, cwd, ts)
                if isinstance(content, list):
                    for c in content:
                        if not isinstance(c, dict):
                            continue
                        if c.get("type") == "text" and o.get("type") == "user":
                            for m in CMD.finditer(c.get("text", "")):
                                hit(m.group(1), "claude", sess, cwd, ts)
                        if c.get("type") != "tool_use":
                            continue
                        inp = c.get("input") or {}
                        if c.get("name") == "Skill" and inp.get("skill"):
                            hit(inp["skill"], "claude", sess, cwd, ts)
                        elif c.get("name") in ("Read", "Bash"):
                            s = json.dumps(inp)
                            for m in set(SKILL_PATH.findall(s)):
                                hit(m, "claude", sess, cwd, ts)


def scan_codex():
    for f in glob.glob(f"{HOME}/.codex/sessions/**/*.jsonl", recursive=True):
        sess, cwd = os.path.basename(f), ""
        with open(f, errors="ignore") as fh:
            for line in fh:
                try:
                    o = json.loads(line)
                except Exception:
                    continue
                p = o.get("payload") or {}
                if o.get("type") in ("session_meta", "turn_context") and p.get("cwd"):
                    cwd = p["cwd"]
                if p.get("type") not in ("function_call", "custom_tool_call", "local_shell_call"):
                    continue
                s = json.dumps(p.get("arguments") or p.get("input") or p.get("action") or "")
                for m in set(SKILL_PATH.findall(s)):
                    hit(m, "codex", sess, cwd, o.get("timestamp", ""))


scan_claude()
scan_codex()
out = {k: {"n": v["n"], "sessions": len(v["sessions"]), "projects": sorted(v["projects"]),
           "last": v["last"][:10], "agents": sorted(v["agents"])} for k, v in uses.items()}
json.dump(out, open(sys.argv[1], "w"), indent=1)
print(len(out), "skills/commands seen")
