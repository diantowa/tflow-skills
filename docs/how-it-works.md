# How tflow works

## The idea

Keep the agent focused. Few skills are loaded globally, each project is set up once, each ticket gets a fresh context the agent manages itself, and every claim has a source.

## Three parts

| Part | Where it lives | Loaded | What it does |
|---|---|---|---|
| Pointer | the project's `AGENTS.md`: the `<!-- tflow: N -->` marker and a "How we work" line | every turn, by any harness | sends the agent to `towa-mode` |
| `towa-mode` | your skills folder, usually `~/.agents/skills/towa-mode/SKILL.md` | once a session | checks the setup version, routes the conversation to a skill, holds the question gate |
| Skills | `~/.agents/skills/tflow-*/SKILL.md` (symlinks to this repo) | when `towa-mode` routes to them, or their description matches | the fixed steps for one kind of work |

You talk normally. `towa-mode` matches what is happening to a skill, reads that skill's file and follows it, and says in one line which one it is using. Slash commands still work, but you don't need them.

This copies pstack's split. There, `/setup-pstack` writes machine settings once and `poteto-mode` is the per-session router that reads them and asks for a rerun when they are out of date. In tflow, `tflow-setup` writes the project's files once, and `towa-mode` is the router. The router lives in one file, so a change to it reaches every set-up project. The marker tells `towa-mode` when a project was set up by an older version.

In a repo with no `AGENTS.md` from tflow, `towa-mode` (or `tflow-setup`'s own description) still matches when real work starts, and setup runs first.

## Lifecycle of a project

```
"setup project ini"
   └─ tflow-setup ─ reads the repo, asks only weighty questions, writes AGENTS.md (rules + towa-mode pointer),
                    CONTEXT.md, environment table, Verify section
"tolong bikin fitur X"
   └─ tflow-work
        1 load      AGENTS.md, CONTEXT.md, newest handoff
        2 intake    one sentence + "done when"; bugs are reproduced first
        3 size      fits one context, or split (limits depend on the model's tier)
        4 split  →  <notes>/work/<slug>.md: PRD → spec → tickets, then a yes
                    └─ independent tickets? offer tflow-swarm
        5 pre-flight  already done? environment tier, blast radius, change risk tier
        6 build     smallest change, test first, verify against the real app, cleanup pass
        7 gate      tier 1 commit · tier 2 show diff + evidence · tier 3 attack pass, then explicit yes
        8 handoff   <notes>/handoff/<date>-<slug>.md: Done / Next / Open → next ticket in a fresh subagent, or after a compact
```

Along the way, `towa-mode` routes every message. The model answers a few yes/no judgments about it (asks for a change? asks how or why? reports a bug? an open design choice? only says "lanjut"?) and a table in `towa-mode` picks the skill, so you never need to name one. Some examples:

| You say | Skill |
|---|---|
| "gimana X bekerja?" | `tflow-how`: a read-only subagent reads the code and answers in a fixed shape |
| "kenapa X begini?" | `tflow-why`: commits, PRs and notes first, then one question; tags record vs inferred |
| "ajarin gue X" | `tflow-teach`: how + why, at your pace |
| "gimana buktiin ini jalan?" with no way to drive the app | `tflow-verify`: builds a project-local verify skill |
| "X rusak sejak kemarin" | reproduce, then `tflow-how` and `tflow-why`, then the fix through `tflow-work` |
| "ok", "lanjut", "gas" | carries on with the skill already running |
| anything else | a plain answer; the session rules still hold |

`tflow-triage` (pruning globally installed skills) stays slash-only, because it removes things from your machine.

## What stops a trigger from going too far

- A trigger only starts a skill. Every yes-point inside it still holds: split plans, tier 2 and 3 gates, and swarm spending.
- A tiny obvious edit skips the ceremony: just do it and show proof.
- Questions never start `tflow-work`.

## Weaker models

Split limits follow the tier of the model that will build the ticket (`~/.tflow/agents.json`): ~10 files / ~400 lines for strong, ~3 / ~150 for cheap, and unlisted models count as cheap. Cheap-tier tickets carry exact steps, files and a verify command, so the worker decides nothing.

## Where things are written

| What | Where |
|---|---|
| rules, towa-mode pointer, Verify | `AGENTS.md` (+ `CLAUDE.md` with `@AGENTS.md`) |
| domain words | `CONTEXT.md` |
| work plans | `<notes>/work/<slug>.md` |
| handoffs | `<notes>/handoff/<date>-<slug>.md` |
| swarm prompts and outputs | `<notes>/swarm/<run>/` |
| machine roster | `~/.tflow/agents.json` |
| skills triage must keep | `~/.tflow/keep.txt` |

`<notes>` is `docs/` in an open project, or the companion repo in private mode.
