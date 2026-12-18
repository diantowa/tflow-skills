#!/usr/bin/env python3
"""Agent roster and parallel dispatcher for tflow-swarm.

  swarm.py detect             find installed harnesses, merge into ~/.tflow/agents.json
  swarm.py list               show the roster
  swarm.py run PLAN.json      run the jobs in PLAN, at most max_workers at once

A plan is {"out": DIR, "jobs": [{"id", "agent", "mode": "read"|"write",
"model": "" , "cwd": DIR, "prompt_file": PATH, "timeout": SECONDS}]}.
Each job writes DIR/<id>.out (stdout+stderr) and DIR/<id>.json (status).
"""
import json, os, shutil, subprocess, sys, time

ROSTER = os.path.expanduser("~/.tflow/agents.json")

# Flags taken from each CLI's --help. "read_enforced" is true only when the
# harness itself blocks writes in read mode; otherwise give read jobs a
# throwaway worktree.
HARNESSES = {
    "claude": {"read": ["claude", "-p", "--allowedTools", "Read,Grep,Glob", "{prompt}"],
               "write": ["claude", "-p", "--permission-mode", "acceptEdits", "{prompt}"],
               "model": ["--model", "{model}"], "read_enforced": True},
    "codex": {"read": ["codex", "exec", "-s", "read-only", "{prompt}"],
              "write": ["codex", "exec", "-s", "workspace-write", "{prompt}"],
              "model": ["-m", "{model}"], "read_enforced": True},
    "agy": {"read": ["agy", "-p", "{prompt}"],
            "write": ["agy", "-p", "--dangerously-skip-permissions", "{prompt}"],
            "model": ["--model", "{model}"], "read_enforced": False},
    "pi": {"read": ["pi", "--no-session", "--tools", "read,grep,find,ls", "-p", "{prompt}"],
           "write": ["pi", "--no-session", "-p", "{prompt}"],
           "model": ["--model", "{model}"], "read_enforced": True},
    "opencode": {"read": ["opencode", "run", "{prompt}"],
                 "write": ["opencode", "run", "{prompt}"],
                 "model": ["-m", "{model}"], "read_enforced": False},
    "cursor-agent": {"read": ["cursor-agent", "-p", "--trust", "{prompt}"],
                     "write": ["cursor-agent", "-p", "--trust", "--force", "{prompt}"],
                     "model": ["--model", "{model}"], "read_enforced": False},
}

# Models the user named; tiers are theirs to confirm.
SEED_MODELS = {"agy": [{"id": "hydrogen", "tier": "cheap", "verified": False}],
               "codex": [{"id": "luna", "tier": "cheap", "verified": False}]}


def load():
    if os.path.exists(ROSTER):
        with open(ROSTER) as f:
            return json.load(f)
    return {"max_workers": 3, "agents": {}}


def save(r):
    os.makedirs(os.path.dirname(ROSTER), exist_ok=True)
    with open(ROSTER, "w") as f:
        json.dump(r, f, indent=2)
        f.write("\n")


def detect():
    r = load()
    for name, tpl in HARNESSES.items():
        a = r["agents"].setdefault(name, {})
        a["installed"] = shutil.which(name) is not None
        for k, v in tpl.items():
            a.setdefault(k, v)  # never overwrite the user's edits
        a.setdefault("models", SEED_MODELS.get(name, []))
    save(r)
    show(r)


def show(r=None):
    r = r or load()
    print(f"max_workers: {r['max_workers']}   ({ROSTER})")
    for name, a in r["agents"].items():
        models = ", ".join(f"{m['id']}:{m['tier']}{'' if m.get('verified') else '?'}"
                           for m in a.get("models", [])) or "-"
        print(f"{'+' if a.get('installed') else '-'} {name:13} read-only:"
              f"{'yes' if a.get('read_enforced') else 'NO '}  models: {models}")


def argv(agent, mode, model, prompt):
    a = load()["agents"][agent]
    if not a.get("installed"):
        sys.exit(f"{agent} is not installed")
    cmd = [x.replace("{prompt}", prompt) for x in a[mode]]
    if model:
        cmd[1:1] = [x.replace("{model}", model) for x in a["model"]]
    return cmd


def run(plan_path):
    with open(plan_path) as f:
        plan = json.load(f)
    out = plan["out"]
    os.makedirs(out, exist_ok=True)
    limit = load().get("max_workers", 3)
    queue, live = list(plan["jobs"]), []
    while queue or live:
        while queue and len(live) < limit:
            j = queue.pop(0)
            with open(j["prompt_file"]) as f:
                cmd = argv(j["agent"], j.get("mode", "read"), j.get("model", ""), f.read())
            log = open(os.path.join(out, j["id"] + ".out"), "w")
            p = subprocess.Popen(cmd, cwd=j["cwd"], stdout=log, stderr=subprocess.STDOUT,
                                 stdin=subprocess.DEVNULL)
            live.append((j, p, log, time.time()))
            print(f"start {j['id']} ({j['agent']} {j.get('model') or 'default'})", flush=True)
        time.sleep(1)
        for item in list(live):
            j, p, log, t0 = item
            timed_out = time.time() - t0 > j.get("timeout", 1800)
            if p.poll() is None and not timed_out:
                continue
            if timed_out and p.poll() is None:
                p.kill()
                p.wait()
            log.close()
            status = {"id": j["id"], "agent": j["agent"], "model": j.get("model", ""),
                      "exit": p.returncode, "timed_out": timed_out,
                      "seconds": round(time.time() - t0)}
            with open(os.path.join(out, j["id"] + ".json"), "w") as f:
                json.dump(status, f)
            live.remove(item)
            print(f"done  {j['id']} exit={p.returncode}{' TIMEOUT' if timed_out else ''}", flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "detect":
        detect()
    elif cmd == "list":
        show()
    elif cmd == "run" and len(sys.argv) == 3:
        run(sys.argv[2])
    else:
        sys.exit(__doc__)
