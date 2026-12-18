# How tflow works

## The idea

Keep the agent focused. Few skills are loaded globally, each project is set up once, each session does one task, and every claim has a source.

## Two layers

| Layer | Where it lives | Loaded | What it does |
|---|---|---|---|
| Router | the project's `AGENTS.md`, section "How we work" | every turn, by any harness | maps what is happening in the conversation to a skill |
| Skills | `~/.agents/skills/tflow-*/SKILL.md` (symlinks to this repo) | only when a router row or a description matches | the fixed steps for one kind of work |

You talk normally. When something in the conversation matches a router row, the agent reads that skill's file and follows it, and says in one line which skill it is using. Slash commands still work, but you don't need them.

This copies pstack's design: there, `poteto-mode` lists triggers and the agent reads `../<name>/SKILL.md` by path. In tflow the router sits in `AGENTS.md`, which every harness loads by itself, so it works in Claude Code, Codex, agy, pi and the rest without a mode to switch on.

Before a project is set up there is no router, so only skill descriptions can match. `tflow-setup` is the one to match then ("setup project ini").

## Lifecycle of a project

```
"setup project ini"
   └─ tflow-setup ─ reads the repo, asks only weighty questions, writes AGENTS.md (rules + router),
                    CONTEXT.md, environment table, Verify section
"tolong bikin fitur X"
   └─ tflow-work
        1 load      AGENTS.md, CONTEXT.md, newest handoff
        2 intake    one sentence + "done when"; bugs are reproduced first
        3 size      fits one session, or split (limits depend on the model's tier)
        4 split  →  <notes>/work/<slug>.md: PRD → spec → tickets, then a yes
                    └─ independent tickets? offer tflow-swarm
        5 pre-flight  already done? environment tier, blast radius, change risk tier
        6 build     smallest change, test first, verify against the real app, cleanup pass
        7 gate      tier 1 commit · tier 2 show diff + evidence · tier 3 attack pass, then explicit yes
        8 handoff   <notes>/handoff/<date>-<slug>.md: Done / Next / Open → fresh session
```

Along the way, questions route on their own:

| You say | Skill |
|---|---|
| "gimana X bekerja?" | `tflow-how`: a read-only subagent reads the code and answers in a fixed shape |
| "kenapa X begini?" | `tflow-why`: commits, PRs and notes first, then one question; tags record vs inferred |
| "ajarin gue X" | `tflow-teach`: how + why, at your pace |
| "gimana buktiin ini jalan?" with no way to drive the app | `tflow-verify`: builds a project-local verify skill |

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
| rules, router, Verify | `AGENTS.md` (+ `CLAUDE.md` with `@AGENTS.md`) |
| domain words | `CONTEXT.md` |
| work plans | `<notes>/work/<slug>.md` |
| handoffs | `<notes>/handoff/<date>-<slug>.md` |
| swarm prompts and outputs | `<notes>/swarm/<run>/` |
| machine roster | `~/.tflow/agents.json` |
| skills triage must keep | `~/.tflow/keep.txt` |

`<notes>` is `docs/` in an open project, or the companion repo in private mode.
