<img src="assets/icon.svg" width="64" height="64" alt="">

# tflow-skills

A small, agent-agnostic workflow skill pack. It keeps agents focused: few skills loaded globally, one project set up once, one task per session, and every claim backed by a source.

It composes existing skills (Matt Pocock's, pstack's ideas, super-board's ideas) instead of re-implementing them, and keeps routing decisions in files and code rather than in the agent's head.

## Skills

| Skill | Invoked by | What it does |
|---|---|---|
| `towa-mode` | conversation or user | The front door and router, like pstack's `poteto-mode`. Checks the project's setup version, runs `/tflow-setup` if needed, routes the conversation to the skills below, holds the question gate. |
| `/tflow-setup` | user or conversation | Onboards one project: detects kind, stack, history and mode, asks only weighty questions, writes `AGENTS.md`, `CONTEXT.md` and the environment table. Handles brownfield repos and private mode. |
| `/tflow-work` | user or conversation | Runs one task from intake to handoff. Sizes it first: **fits** one session → build now; **split** → session-sized tickets. Pre-flight, verify, cleanup pass, risk gate, handoff. |
| `/tflow-how` | user or conversation | Explains how part of the codebase works, from the code, with a fixed brief and a read-only subagent. |
| `/tflow-teach` | user or conversation | Combines how and why into one plain explanation, at the person's pace. |
| `/tflow-verify` | user or conversation | Generates a project-local `verify-<app>` skill that drives the real app and captures evidence, proven once end to end. |
| `/tflow-why` | user or conversation | Finds the reason behind code, a decision or a statement from the record (commits, PRs, notes), tagging record vs inferred. |
| `/tflow-swarm` | user, or offered from conversation | Runs independent tickets or read-only sweeps in parallel on other harnesses (claude, codex, agy, pi, opencode, cursor-agent) from a machine roster with cheap and strong model tiers, each in its own worktree, then re-checks every result. |
| `/tflow-triage` | user | Audits globally installed skills by real usage and removes the unused ones, with a backup and restore commands. |

You don't need the slash commands. `/tflow-setup` writes a one-line pointer to `towa-mode` into the project's `AGENTS.md`, and `towa-mode` picks the skill from what you say, the way pstack's `poteto-mode` does. Only `/tflow-triage` stays slash-only. Full picture: [docs/how-it-works.md](docs/how-it-works.md).

Typical flow:

```
/tflow-setup  →  /tflow-work  →  ticket → handoff → next ticket (fresh subagent, or after compact) → …
                     ↑ /tflow-how, /tflow-why when a question comes up
                     ↓ split with independent tickets → /tflow-swarm
```

## Weaker models

Split limits depend on the model that will build the ticket: ~10 files / ~400 lines for a strong tier, ~3 files / ~150 lines for a cheap one (unlisted models count as cheap). A split writes PRD → spec → tickets in one file, each part bounding the next; cheap-tier tickets also get exact steps, files and a verify command, so no design choice is left to the worker.

Model tiers live in `~/.tflow/agents.json`, written by `python3 skills/tflow-swarm/scripts/swarm.py detect` and filled in by you.

## Rules every set-up project gets

`/tflow-setup` writes these into the project's `AGENTS.md`, so they hold on every turn:

- **Every claim has a source.** Tagged as checked, record or inferred. Unknown reason → find it (`/tflow-why`), then ask; never invent one.
- **Code is the truth; comments are claims.** Follow and run the code path before trusting a comment, docstring, name or doc.
- **Context budget.** Aim for 200k tokens, never pass 300k, and it is the agent's job: state lives in the handoff file, each ticket gets a fresh subagent where the harness has them, otherwise work goes on after a compaction. A new session is the last resort.
- **How we work.** A `<!-- tflow: N -->` marker and a pointer to `towa-mode`, the router.
- **Verify.** Exact commands to build, test and run the app, and where they run (local, remote host, CI).

## Risk tiers

One 1/2/3 scale for both environments and changes:

| Tier | Environment | Change |
|---|---|---|
| 1 | local, preview, personal staging | everything else |
| 2 | shared staging (ask before wiping data) | shared interfaces, dependencies, CI, non-destructive migrations |
| 3 | prod, or unknown (read-only, approve every write) | auth, money, secrets, destructive migrations, prod config, >~400 lines |

## Install

With the [skills CLI](https://github.com/vercel-labs/skills), on any machine whose git can reach this repo:

```sh
npx skills add diantowa/tflow-skills -g      # all skills, globally, for the agents you pick
npx skills update                            # later, to pull new versions
```

That copies the skills into `~/.agents/skills` and links them for each agent. Nothing else is needed: `/tflow-triage` never removes `tflow-*` or `towa-mode`, and `/tflow-swarm` writes its roster on first use. Scripts need Python 3 and only the standard library.

To edit tflow itself, link the folders instead, so edits take effect without reinstalling:

```sh
for s in skills/*/; do
  n=$(basename "$s")
  ln -sfn "$PWD/$s" ~/.agents/skills/"$n"
  ln -sfn "$PWD/$s" ~/.claude/skills/"$n"
done
```

Antigravity (agy) is the exception: it resolves links and refuses to read files outside its allowed folders, so a linked skill shows up in its list but cannot be opened. Copy instead, and run this again after each edit:

```sh
for s in skills/*/; do
  n=$(basename "$s")
  for d in ~/.gemini/antigravity-cli/skills ~/.gemini/config/skills; do
    rsync -a --delete "$s" "$d/$n/"
  done
done
```

Then, in each project, say "pakai tflow" (or run `/tflow-setup`).

## Layout

```
skills/
  towa-mode/     SKILL.md
  tflow-setup/   SKILL.md, brownfield.md, environments.md, private-mode.md, scripts/detect.py
  tflow-work/    SKILL.md, sizing.md, cleanup.md, attack.md, scripts/comment_only.py
  tflow-verify/  SKILL.md
  tflow-how/     SKILL.md
  tflow-why/     SKILL.md
  tflow-teach/   SKILL.md
  tflow-swarm/   SKILL.md, scripts/swarm.py
  tflow-triage/  SKILL.md, scripts/scan.py, scripts/triage.py
docs/            how-it-works.md
research/        design notes and source studies (super-board, pstack map, triage)
```

## Status

Early and private. Thresholds (10/3 files, 400/150 lines, 200k/300k) are first guesses, to be calibrated on real projects.
