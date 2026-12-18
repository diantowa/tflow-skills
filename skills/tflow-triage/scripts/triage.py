"""Propose a tier for every global skill, and apply tier-1 moves.

  python3 -I triage.py plan [--json]      table (or JSON) of every skill + tier
  python3 -I triage.py apply NAME...      back up, catalog, then uninstall globally

Inputs: ~/.agents/skills, ~/.claude/skills, ~/.agents/.skill-lock.json,
~/.tflow/usage.json (from scan.py), ~/.tflow/keep.txt (one name per line).
apply only moves locked tier-1 or user-approved `ask` skills; it refuses the rest.
"""
import collections, datetime, json, os, subprocess, sys, tarfile, tempfile

HOME = os.path.expanduser("~")
AGENTS = f"{HOME}/.agents/skills"
CLAUDE = f"{HOME}/.claude/skills"
LOCK = f"{HOME}/.agents/.skill-lock.json"
TFLOW = f"{HOME}/.tflow"
TODAY = datetime.date.today()
ASK_PROJECTS = 2  # used in this many projects -> the user decides
GRACE_DAYS = 14   # unused but installed more recently than this -> the user decides


def load(path, default):
    try:
        with open(path) as fh:
            return json.load(fh)
    except FileNotFoundError:
        return default


def dirs(root):
    """name -> True if a real directory, False if a symlink."""
    if not os.path.isdir(root):
        return {}
    return {n: not os.path.islink(os.path.join(root, n))
            for n in os.listdir(root)
            if not n.startswith(".") and os.path.isdir(os.path.join(root, n))
            and os.path.exists(os.path.join(root, n, "SKILL.md"))}


def days_since(iso):
    if not iso:
        return None
    return (TODAY - datetime.date.fromisoformat(iso[:10])).days


def gather():
    lock = load(LOCK, {}).get("skills", {})
    usage = load(f"{TFLOW}/usage.json", {"sessions": {}})
    try:
        keep = {l.strip() for l in open(f"{TFLOW}/keep.txt") if l.strip() and not l.startswith("#")}
    except FileNotFoundError:
        keep = set()
    agg = collections.defaultdict(lambda: {"uses": 0, "projects": set(), "last": ""})
    for sess in usage["sessions"].values():
        for name, (n, project, last, _agent) in sess.items():
            a = agg[name]
            a["uses"] += n
            if project:
                a["projects"].add(project)
            a["last"] = max(a["last"], last)
    evidence_days = days_since(usage.get("first_seen", ""))
    agents, claude = dirs(AGENTS), dirs(CLAUDE)
    rows = []
    for name in sorted(set(agents) | set(claude) | set(lock)):
        u = agg.get(name, {"uses": 0, "projects": set(), "last": ""})
        rows.append({
            "name": name,
            "on_disk": name in agents or name in claude,
            "locked": name in lock,
            "real_claude_dir": claude.get(name, False),
            "keep": name in keep or name.startswith("tflow-") or name == "towa-mode",  # the pack never prunes itself
            "uses": u["uses"],
            "projects": len(u["projects"]),
            "last": u["last"],
            "installed_days": days_since(lock.get(name, {}).get("installedAt", "")),
            "evidence_days": evidence_days,
            "source": lock.get(name, {}).get("source", ""),
        })
    return rows, lock


def classify(s):
    """Return (tier, reason). Tiers: keep, 1, 2, 3, ask, stale.

    1  = locked, so `npx skills add` brings it back: safe to move to the catalog.
    2  = no lock entry: nothing records where it came from.
    3  = the user's own copy (real dir in ~/.claude/skills): never touched.
    ask = the evidence can't decide; the agent asks the user.
    stale = lock entry with no folder.
    """
    if not s["on_disk"]:
        return "stale", "lock entry, no folder"
    if s["keep"]:
        return "keep", "in keep.txt"
    if s["real_claude_dir"]:
        return "3", "real dir in ~/.claude/skills (your copy)"
    if not s["locked"]:
        return "2", "no lock entry: source unknown"
    if s["projects"] >= ASK_PROJECTS:
        return "ask", f"used in {s['projects']} projects"
    if s["uses"] == 0 and s["installed_days"] is not None and s["installed_days"] < GRACE_DAYS:
        return "ask", f"installed {s['installed_days']}d ago, too new to judge"
    return "1", "unused" if s["uses"] == 0 else "used in 1 project"


def plan(as_json):
    rows, _ = gather()
    for r in rows:
        r["tier"], r["reason"] = classify(r)
    if as_json:
        json.dump(rows, sys.stdout, indent=1)
        return
    order = {"ask": 0, "1": 1, "2": 2, "3": 3, "keep": 4, "stale": 5}
    print("| tier | skill | uses | projects | last | why |\n|---|---|---|---|---|---|")
    for r in sorted(rows, key=lambda r: (order[r["tier"]], r["name"])):
        print(f"| {r['tier']} | {r['name']} | {r['uses']} | {r['projects']} | {r['last'] or '-'} | {r['reason']} |")
    print("\n" + ", ".join(f"{t}: {sum(r['tier'] == t for r in rows)}" for t in order))


def apply(names):
    rows, lock = gather()
    by = {r["name"]: r for r in rows}
    # `ask` rows reach here only after the user approved them in the skill.
    bad = [n for n in names if n not in by or not by[n]["locked"] or not by[n]["on_disk"]
           or classify(by[n])[0] not in ("1", "ask")]
    if bad:
        sys.exit(f"refusing, not tier 1 or ask: {' '.join(bad)}")
    attic = f"{TFLOW}/attic/{TODAY.isoformat()}"
    os.makedirs(attic, exist_ok=True)
    tgz = f"{attic}/agents-skills-{datetime.datetime.now():%H%M%S}.tgz"
    with tarfile.open(tgz, "w:gz") as t:
        t.add(AGENTS, arcname="skills")
        t.add(LOCK, arcname=".skill-lock.json")
    lib = load(f"{TFLOW}/library.json", {"version": 1, "skills": {}})
    for n in names:
        e, r = lock[n], by[n]
        lib["skills"][n] = {
            **{k: e.get(k) for k in ("source", "sourceUrl", "skillPath", "skillFolderHash")},
            "usage": {"uses": r["uses"], "projects": r["projects"], "last": r["last"]},
            "status": f"removed-{TODAY.isoformat()}",
            "backup": tgz,
            "restore": f"npx skills add {e['source']} -s {n}",
        }
    with open(f"{TFLOW}/library.json", "w") as fh:
        json.dump(lib, fh, indent=1, sort_keys=True)
    # Run outside any project so the CLI only touches global scope.
    subprocess.run(["npx", "-y", "skills", "remove", "-g", "-y", *names],
                   cwd=tempfile.gettempdir(), check=True)
    left = [n for n in names if os.path.exists(os.path.join(AGENTS, n))]
    print(f"backup {tgz}\ncataloged {len(names)}; still on disk: {left or 'none'}")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "plan":
        plan("--json" in sys.argv)
    elif len(sys.argv) >= 3 and sys.argv[1] == "apply":
        apply(sys.argv[2:])
    else:
        sys.exit(__doc__)
