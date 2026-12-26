<img src="assets/icon.svg" width="64" height="64" alt="">

# tflow-skills

Describe the result you want. Tflow combines the relevant skills for code, documents, video and design, checks the result and remembers unfinished work.

## Skills

| Skill | Invoked by | What it does |
|---|---|---|
| `towa-mode` | conversation or user | Combines the requested outcomes with project and global skills, respects limits and recovers ongoing work. |
| `/tflow-setup` | user or conversation | Onboards one project: detects kind, stack, history and mode, asks only weighty questions, writes `AGENTS.md`, `CONTEXT.md` and the environment table. Handles brownfield repos and private mode. |
| `/tflow-work` | user or conversation | Implements and checks changes. Splits work at meaningful boundaries and continues approved plans. |
| `/tflow-how` | user or conversation | Traces a project question at the depth required. |
| `/tflow-teach` | user or conversation | Combines how and why into one plain explanation, at the person's pace. |
| `/tflow-verify` | user or conversation | Uses existing checks or a direct run. Builds reusable verification when requested or approved. |
| `/tflow-why` | user or conversation | Finds the reason behind code, a decision or a statement from the record (commits, PRs, notes), tagging record vs inferred. |
| `/tflow-swarm` | user, or offered from conversation | Runs independent tickets or read-only sweeps in parallel on other harnesses (claude, codex, agy, pi, opencode, cursor-agent) from a machine roster with cheap and strong model tiers, each in its own worktree, then re-checks every result. |
| `/tflow-triage` | user | Audits globally installed skills by real usage and removes the unused ones, with a backup and restore commands. |

Start with “pakai tflow” in a project. Setup writes a pointer into `AGENTS.md`. From then on use ordinary language. Only `/tflow-triage` stays explicit because it can remove installed skills. See [how it works](docs/how-it-works.md).

## Examples

- “Kenapa ini error? Cek aja dulu.” Diagnose and explain without edits.
- “Benerin dan buktiin.” Reuse the diagnosis, implement the fix and show the result.
- “Lanjut.” Resume the active step or recover the next approved ticket after a context change.

## Project rules

Setup v5 records skills, evidence expectations, environment permissions and how to verify actual behavior. The agent manages context and saves unfinished work before compaction. It checks the relevant code or artifact, distinguishes inference from observed facts and uses history when the reason matters. A project can upgrade its existing instructions without repeating onboarding.

## Risk tiers

One 1/2/3 scale for both environments and changes:

| Tier | Environment | Change |
|---|---|---|
| 1 | local, preview, personal staging | everything else |
| 2 | shared staging (ask before wiping data) | shared interfaces, dependencies, CI, non-destructive migrations |
| 3 | prod, or unknown (read-only, approve every write) | auth, money, secrets, destructive migrations, prod config, >~400 lines, publishing or overwriting the only source |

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
  towa-mode/     SKILL.md, scripts/catalog.py
  tflow-setup/   SKILL.md, brownfield.md, environments.md, private-mode.md, scripts/detect.py
  tflow-work/    SKILL.md, sizing.md, cleanup.md, attack.md, noncode.md, scripts/comment_only.py
  tflow-verify/  SKILL.md, reusable.md
  tflow-how/     SKILL.md
  tflow-why/     SKILL.md
  tflow-teach/   SKILL.md
  tflow-swarm/   SKILL.md, scripts/swarm.py
  tflow-triage/  SKILL.md, scripts/scan.py, scripts/triage.py
docs/            how-it-works.md
research/        design notes and source studies (super-board, pstack map, triage)
```

## Tests

Run `python3 -m unittest discover -s tests -v` for the local scripts. The [behavioral checks](tests/README.md) exercise natural requests in disposable projects.
