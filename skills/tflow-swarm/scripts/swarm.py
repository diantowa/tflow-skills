#!/usr/bin/env python3
"""Agent roster and parallel dispatcher for tflow-swarm.

  swarm.py detect             find installed harnesses, merge into ~/.tflow/agents.json
  swarm.py list               show the roster
  swarm.py models AGENT       list the models that harness offers right now
  swarm.py run PLAN.json      run the jobs in PLAN, at most max_workers at once

A plan is {"out": DIR, "backend": "headless"|"herdr" (optional),
"jobs": [{"id", "agent", "mode": "read"|"write", "model": "", "cwd": DIR,
"prompt_file": ABSOLUTE PATH, "timeout": SECONDS, "machine": ""}]}.
Each job writes DIR/<id>.out (output) and DIR/<id>.json (status).

Backends:
  headless  one non-interactive process per job (claude -p, codex exec, ...).
  herdr     one interactive agent per job in a Herdr pane you can watch and
            step into. Write jobs get a Herdr worktree each. Only works when
            this script runs inside a Herdr pane (HERDR_ENV=1). "machine"
            names a saved Herdr SSH machine to run the worker on.
"""
import json, os, re, shutil, subprocess, sys, threading, time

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

# Interactive arguments for the herdr backend, and Herdr's name for each
# harness (from `herdr agent`). No "-p": the agent stays open in its pane,
# and an approval it asks for shows up as "blocked" for the user to answer.
HERDR = {
    "claude": {"kind": "claude", "read": ["--allowedTools", "Read,Grep,Glob"],
               "write": ["--permission-mode", "acceptEdits"]},
    "codex": {"kind": "codex", "read": ["-s", "read-only"], "write": ["-s", "workspace-write"]},
    "agy": {"kind": "agy", "read": [], "write": []},
    "pi": {"kind": "pi", "read": ["--tools", "read,grep,find,ls"], "write": []},
    "opencode": {"kind": "opencode", "read": [], "write": []},
    "cursor-agent": {"kind": "cursor", "read": [], "write": []},
}

# Models the user named; tiers are theirs to confirm.
# Commands that print a harness's current models. Harnesses without one
# (claude, codex) take the aliases or ids their docs give.
MODEL_LIST = {"agy": ["agy", "models"], "opencode": ["opencode", "models"],
              "pi": ["pi", "--list-models"], "cursor-agent": ["cursor-agent", "models"]}

SEED_MODELS = {"agy": [{"id": "gemini-4-hydrogen-medium", "tier": "cheap", "verified": False}],
               "codex": [{"id": "luna", "tier": "cheap", "verified": False}]}


def load():
    if os.path.exists(ROSTER):
        with open(ROSTER) as f:
            return json.load(f)
    return {}


def save(r):
    os.makedirs(os.path.dirname(ROSTER), exist_ok=True)
    with open(ROSTER, "w") as f:
        json.dump(r, f, indent=2)
        f.write("\n")


def detect():
    r = load()
    r.setdefault("max_workers", 3)
    r.setdefault("backend", "headless")
    r.setdefault("herdr", {"machine": "", "split": "right"})
    r.setdefault("agents", {})
    for name, tpl in HARNESSES.items():
        a = r["agents"].setdefault(name, {})
        a["installed"] = shutil.which(name) is not None
        for k, v in tpl.items():
            a.setdefault(k, v)  # never overwrite the user's edits
        a.setdefault("herdr", HERDR[name])
        a.setdefault("models", SEED_MODELS.get(name, []))
        a.setdefault("list_models", MODEL_LIST.get(name, []))
    save(r)
    show(r)


def show(r=None):
    r = r or load()
    herdr = "installed" if shutil.which("herdr") else "not installed"
    inside = "inside a pane" if os.environ.get("HERDR_ENV") == "1" else "not inside"
    print(f"max_workers: {r['max_workers']}   backend: {r.get('backend', 'headless')}"
          f"   herdr: {herdr}, {inside}   ({ROSTER})")
    for name, a in r["agents"].items():
        models = ", ".join(f"{m['id']}:{m['tier']}{'' if m.get('verified') else '?'}"
                           for m in a.get("models", [])) or "-"
        print(f"{'+' if a.get('installed') else '-'} {name:13} read-only:"
              f"{'yes' if a.get('read_enforced') else 'NO '}  models: {models}")


def models(agent):
    a = load()["agents"].get(agent)
    if not a:
        sys.exit(f"{agent} is not in the roster; run detect")
    cmd = a.get("list_models") or []
    if not cmd:
        sys.exit(f"{agent} has no command that lists models; use the ids or aliases its docs give")
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as e:
        sys.exit(f"{' '.join(cmd)} failed: {e}")
    print(p.stdout or p.stderr)


def argv(agent, mode, model, prompt):
    a = load()["agents"][agent]
    if not a.get("installed"):
        sys.exit(f"{agent} is not installed")
    cmd = [x.replace("{prompt}", prompt) for x in a[mode]]
    if model:
        cmd[1:1] = [x.replace("{model}", model) for x in a["model"]]
    return cmd


def write_status(out, status):
    with open(os.path.join(out, status["id"] + ".json"), "w") as f:
        json.dump(status, f)


def run(plan_path):
    with open(plan_path) as f:
        plan = json.load(f)
    os.makedirs(plan["out"], exist_ok=True)
    roster = load()
    backend = plan.get("backend") or roster.get("backend", "headless")
    if backend == "herdr":
        run_herdr(plan, roster)
    else:
        run_headless(plan, roster)


def run_headless(plan, roster):
    out = plan["out"]
    limit = roster.get("max_workers", 3)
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
            write_status(out, {"id": j["id"], "backend": "headless", "agent": j["agent"],
                               "model": j.get("model", ""), "exit": p.returncode,
                               "timed_out": timed_out, "seconds": round(time.time() - t0)})
            live.remove(item)
            print(f"done  {j['id']} exit={p.returncode}{' TIMEOUT' if timed_out else ''}", flush=True)


def herdr(machine, *args):
    cmd = ["herdr"] + (["--machine", machine] if machine else []) + list(args)
    p = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if p.returncode:
        raise RuntimeError(f"{' '.join(args[:2])}: {(p.stderr or p.stdout).strip()}")
    text = p.stdout.strip()
    return json.loads(text) if text.startswith("{") else text


def pane_of(resp):
    """The new pane's id from a create/split response: result.pane or result.root_pane."""
    res = resp.get("result", {})
    for key in ("pane", "root_pane"):
        if isinstance(res.get(key), dict) and res[key].get("pane_id"):
            return res[key]["pane_id"]
    raise RuntimeError(f"no pane id in herdr response: {json.dumps(resp)[:300]}")


def herdr_job(j, roster, out):
    a = roster["agents"][j["agent"]]
    h = a["herdr"]
    mode = j.get("mode", "read")
    machine = j.get("machine") or roster.get("herdr", {}).get("machine", "")
    name = ("sw-" + re.sub(r"[^a-z0-9_-]", "-", j["id"].lower()))[:32]
    status = {"id": j["id"], "backend": "herdr", "agent": j["agent"], "model": j.get("model", ""),
              "name": name, "machine": machine}
    t0 = time.time()
    try:
        if mode == "write" or not a.get("read_enforced"):
            resp = herdr(machine, "worktree", "create", "--cwd", j["cwd"], "--branch", f"swarm/{j['id']}",
                         "--label", f"swarm {j['id']}", "--no-focus")
            status["worktree"] = True
        elif machine:  # --current means nothing on another machine
            resp = herdr(machine, "workspace", "create", "--cwd", j["cwd"],
                         "--label", f"swarm {j['id']}", "--no-focus")
        else:
            resp = herdr("", "pane", "split", "--current", "--direction",
                         roster.get("herdr", {}).get("split", "right"), "--cwd", j["cwd"], "--no-focus")
        status["pane"] = pane = pane_of(resp)
        time.sleep(1)  # let the new shell reach its prompt
        args = list(h[mode])
        if j.get("model"):
            args += [x.replace("{model}", j["model"]) for x in a["model"]]
        herdr(machine, "agent", "start", name, "--kind", h["kind"], "--pane", pane, *(["--"] + args if args else []))
        herdr(machine, "agent", "prompt", name,
              f"Read {j['prompt_file']} and do exactly what it says. When you are done, reply with your report.",
              "--wait", "--timeout", str(j.get("timeout", 1800) * 1000))
        status["state"] = herdr(machine, "agent", "get", name).get("result", {}).get("agent", {}).get("status", "unknown")
    except RuntimeError as e:
        status["error"] = str(e)
    if status.get("pane"):
        try:
            text = herdr(machine, "agent", "read", name, "--source", "recent-unwrapped", "--lines", "400")
            with open(os.path.join(out, j["id"] + ".out"), "w") as f:
                f.write(text if isinstance(text, str) else json.dumps(text, indent=2))
        except RuntimeError as e:
            status.setdefault("error", str(e))
    status["seconds"] = round(time.time() - t0)
    write_status(out, status)
    print(f"done  {j['id']} state={status.get('state', '-')}"
          f"{' ERROR ' + status['error'] if 'error' in status else ''}", flush=True)


def run_herdr(plan, roster):
    if os.environ.get("HERDR_ENV") != "1":
        sys.exit("herdr backend needs this to run inside a Herdr pane (HERDR_ENV=1). "
                 "Open the session in Herdr, or use the headless backend.")
    gate = threading.Semaphore(roster.get("max_workers", 3))

    def worker(j):
        with gate:
            print(f"start {j['id']} ({j['agent']} {j.get('model') or 'default'}, herdr)", flush=True)
            herdr_job(j, roster, plan["out"])

    threads = [threading.Thread(target=worker, args=(j,)) for j in plan["jobs"]]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "detect":
        detect()
    elif cmd == "list":
        show()
    elif cmd == "models" and len(sys.argv) == 3:
        models(sys.argv[2])
    elif cmd == "run" and len(sys.argv) == 3:
        run(sys.argv[2])
    else:
        sys.exit(__doc__)
