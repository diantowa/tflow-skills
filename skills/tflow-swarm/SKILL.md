---
name: tflow-swarm
description: Run independent tickets or read-only sweeps in parallel on other agent harnesses (claude, codex, agy, pi, opencode, cursor-agent…) and models from the machine roster, then check their work. Use when a split plan has tickets with no blockers between them, or a large read-only sweep, and the user wants it faster or cheaper. Always offer first and get a yes, because workers cost money.
---

# tflow-swarm

Fan work out to separate agent sessions, one per ticket, each in its own worktree. Each worker has its own context, so the main session's budget pays only for the plan and the check.

The roster lives in `~/.tflow/agents.json` (per machine, not per project). Script: `scripts/swarm.py` (Python 3, standard library).

## Steps

1. **Roster and harness.** Run `python3 scripts/swarm.py detect` (it merges, never overwrites), then `list`.
   - Ask one question: which harness runs the workers? Options are the installed harnesses only (`+` in the list), recommended first: one that has run a job here before (`verified` model), else the one this session runs on. Several may be picked.
   - Don't ask for models in that question. For each picked harness, run `swarm.py models <agent>` to see what it offers **today**. Claude and codex have no list command: use the aliases or ids from their own `--help` or docs, and say so.
   - Pick the model per job yourself from that live list (step 3 says which tier each job needs) and state the pick with its reason. Ask only when two picks differ a lot in cost and you can't tell which the user prefers.
   - Write each model you use into the roster's `models` with its tier and `"verified": false`; step 7 flips it after a clean job. The roster is a record of what worked here, not a fixed menu: the next run still reads the live list.
2. **Pick jobs.** Take tickets from `<notes>/work/<slug>.md`. Only tickets with `Blocked by: none` among themselves run together, and no two of them may touch the same file. Read-only sweeps (find all callers, audit a folder, summarize modules) are always safe to run in parallel.
3. **Match worker to job.**

   | Job | Worker |
   |---|---|
   | read-only sweep | cheap; prefer a harness whose read-only mode is enforced |
   | ticket of risk 1 written for a cheap tier (explicit steps, see [sizing.md](../tflow-work/sizing.md)) | cheap |
   | ticket of risk 2, or with any judgment left | strong |
   | ticket of risk 3 | never swarmed: the main session does it |

   Pick the backend (`backend` in the roster, or per plan):

   | Backend | When |
   |---|---|
   | `headless` | default; one non-interactive process per job, nothing to watch |
   | `herdr` | the session runs inside a Herdr pane (`HERDR_ENV=1`) and the user wants to watch or step into workers. Each worker is a live agent in its own pane. A saved Herdr SSH machine (`machine`) can host the workers. |

   Workers = number of jobs, capped by `max_workers` in the roster. Say which job goes to which harness and model in one table, and get a yes before starting. Workers cost money.
4. **Prepare.**
   - Write jobs: one worktree each. Headless: `git worktree add ../<repo>-swarm-<id> -b swarm/<id>`. Herdr: the script runs `herdr worktree create` itself.
   - Read jobs on a harness whose read-only mode is not enforced: give them a worktree too, and throw it away afterwards. The herdr backend does this on its own.
   - One prompt file per job in `<notes>/swarm/<run>/<id>.md`: the ticket, the project's AGENTS.md rules that apply, the per-project skills that match the ticket, the exact verify command, and this unattended brief, as written:

     > Work unattended. Skip onboarding, grilling, questions and delegation. Decide from the ticket and AGENTS.md within the assigned scope. Load the named per-project skills and follow them. If a decision is missing, stop and report the blocker. Report what you changed and the verify output. Leave commits to the main session.

     Workers see no conversation, so the prompt must stand alone.
   - Write `plan.json` (format in the script's header). Prompt file paths must be absolute.
5. **Run.** `python3 scripts/swarm.py run <plan.json>`. Each job writes `<id>.out` and `<id>.json` (headless: exit code, time, timeout; herdr: pane, agent name, final state).
   - Herdr state `blocked` means the worker is waiting at an approval or a question. Read it with `herdr agent read <name>`, then ask the user. Never answer an approval on the user's behalf.
   - A herdr timeout does not prove the prompt failed: read the pane before sending anything again.
6. **Check.** A worker's report is a claim. For each job:
   - read the diff in its worktree, not only its report;
   - run the verify command yourself;
   - a failed or timed-out job is rerun once on a stronger model, or taken back into the main session.
   The coordinator applies the normal gates before integration. Workers leave uncommitted diffs, so preserve and apply each verified diff or commit it in its worktree when authorized before merging. Run the tests after each integration. Remove only worktrees whose results have been preserved. Herdr: close only the panes and worktree workspaces this run created (`herdr worktree remove --workspace <id>`, `herdr pane close <pane>`), never others.
7. **Hand off.** Tick verified, integrated tickets only, mark successful first-time models `"verified": true` in the roster, and write the handoff as in `/tflow-work` step 8, with one line per job: worker, model, result.

## Rules

- Never pass secrets or connection strings in prompts. Workers use their own logins.
- Never run a worker against prod, or with access to it.
- Read-only workers on a harness without enforced read-only still go in a throwaway worktree.
- A swarm never replaces the gate: tier 2 diffs still get shown, and tier 3 is never swarmed.
