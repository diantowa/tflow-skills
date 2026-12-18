---
name: tflow-work
description: Do one piece of work in a set-up project. Sizes the task against one session first; work that fits is built now, work that doesn't is split into session-sized tickets. Use when the user asks for a feature, fix or refactor ("tolong…", "bikin…", "benerin…"), or picks up a ticket or handoff. Not for questions, and not for tiny obvious edits.
---

# tflow-work

Runs one task from intake to handoff. The first decision is the size: does the task fit in **one session** (about 200k tokens, see the session budget rule in `AGENTS.md`)? That one decision sets how heavy the rest is.

Paths are relative to this skill's folder. `<notes>` means `docs/` in open mode and the companion repo in private mode (`AGENTS.md` says which).

Same question gate and candor as `/tflow-setup`: ask only weighty questions, decide the rest, list it under "Yang gue putuskan sendiri".

## Steps

1. **Load.** Read `AGENTS.md`, `CONTEXT.md` and the newest file in `<notes>/handoff/`. Do not ask what these already answer.
   - No argument and an open handoff: continue its "Next" item.
   - No `AGENTS.md`: stop and suggest `/tflow-setup` first.

2. **Intake.** Pin the task to one sentence and a "done when".
   - From the user's words, a ticket in `<notes>/work/`, or the handoff.
   - A bug: reproduce it first, then trace the code path that runs. Form the hypothesis from the code and the run; read comments only after, as claims to check. For a regression, find when and why the behavior changed with `/tflow-why`. If the cause is unclear, use `diagnosing-bugs` if installed.
   - Open design choices: grill in small rounds (`grilling` if installed) until none is left. Then size.

3. **Size.** Pick **fits** or **split** with [sizing.md](sizing.md). Say the pick and the one signal that decided it, in one line. No third bucket. When unsure, pick split.

4. **Branch on size.**
   - **fits:** go to step 5.
   - **split:** write `<notes>/work/<slug>.md`: a short spec, then tickets in the format from [sizing.md](sizing.md). Every ticket must size as fits for the tier that will build it. Show it, get a yes, then go to step 8. The tickets are built in later sessions, one per session. If two or more tickets have no blockers between them, offer `/tflow-swarm` to build them in parallel.

5. **Pre-flight.** Before touching code, check:
   - already done or already in progress (branch, open PR, ticket status);
   - the environment tier of everything the task will touch (from the table in `AGENTS.md`);
   - the blast radius: search for every caller and user of the symbols, routes, config keys and tables you will change. Each one outside the task is a place that can break; list them, and let them raise the risk tier;
   - the change risk tier from [sizing.md](sizing.md).

   If any check stops the task, report it and go to step 8.

6. **Build and verify.**
   - Make the smallest change that meets "done when". Follow the house style in `AGENTS.md`.
   - If the repo has tests, write or extend a test first (`tdd` if installed).
   - Verify with the Verify section of `AGENTS.md`: its commands, where it says they run (local, remote host or CI). Check the real behavior the task changes, not only that it compiles. Keep the evidence: command and result. If `AGENTS.md` has no way to verify this, say so plainly and suggest `/tflow-verify`; never report done without evidence.
   - If the change turns out bigger than sized, stop. Re-size it, and split the rest into tickets.
   - Run the cleanup pass from [cleanup.md](cleanup.md) on your diff.
   - A task that only cleans comments out of existing code uses the sweep mode in [cleanup.md](cleanup.md) instead.

7. **Gate.** Act on the change risk tier:
   - **1:** commit, if the project lets the agent commit.
   - **2:** show a short diff summary and the evidence, then commit.
   - **3:** run the attack pass from [attack.md](attack.md) first. Then stop before commit, push or merge. Show the diff summary, evidence, attack findings and why it is tier 3. Wait for an explicit yes.

8. **Handoff.** Always write `<notes>/handoff/<YYYY-MM-DD>-<slug>.md`:
   - **Done:** what changed, with evidence;
   - **Next:** the next ticket or step, as one line `/tflow-work` can pick up;
   - **Open:** decisions still open, and where work stopped if it is unfinished.

   Tick the ticket in `<notes>/work/` if there is one.

   Then offer to start the next item yourself, as one question. Offer only what this harness can do, recommended first:
   - **New session:** open a fresh session or thread on the next item with the prompt `Use tflow-work and continue from <handoff path>`, through the harness's own way to start one (a new thread, a background agent, a CLI run). The user can watch it and talk to it there.
   - **Background:** run it as a one-job `/tflow-swarm` in its own worktree, and check its work when it ends. Never for a risk-3 ticket.
   - **Parallel:** when the next items are independent tickets, offer `/tflow-swarm` for all of them.
   - **Later:** stop here; the handoff is enough for whoever picks it up.

   A fresh session keeps the budget rule: the next item never runs in this one. If the harness cannot start another session, say so in one line and give the exact prompt to paste. Close with "Yang gue putuskan sendiri".

## Principles

Each applies only when its trigger fits.

- **Fix the root cause.** Debugging: trace the symptom back to the first place things went wrong and fix it there. A guard is a fix only when the state it handles is legitimate.
- **Attack the premise.** Two fixes that share one assumption have failed: write the assumption down and test it directly before a third fix.
- **Find the reason first.** About to change, remove or argue with something (code, a rule, a user's statement) whose reason you don't know: run `/tflow-why` before you judge it.
- **Don't block on reversible work.** Tempted to ask "should I do X?" when X is easy to undo: do it, show it, let the user correct it. Ask only before what is hard to undo.
- **Prove it works.** Before saying done: evidence from the real artifact, not "it compiles" or "it should".
- **Explain the number.** Before you report or act on a number you measured (speed, size, error rate): name what limits it, count errors, run it more than once, and check it measured the work you think it did.

The session budget rule applies at every step: near 200k, open no new topic; at 300k, jump to step 8 even if unfinished.
