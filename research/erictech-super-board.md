# Research: EricTechPro super-board (v3.0.0)

Source: the "Map model (JSON)" export of https://erictechpro.github.io/super-board/skill-map/ (117 nodes, 50+ views), read 2026-12-18.

## Shape

- The intake has two doors.
  - Ideas go to `/grill-me` (clear, one session) or `/wayfinder` (foggy, many sessions).
  - Bugs go to `/super-collect`, which reads Sentry, PostHog, GitHub, merged PRs, architecture, and custom sources.
- Both doors meet at `/to-spec` → `/to-tickets`.
- A fork in code picks the next step. 1–5 tickets go to `/implement-spec` (fast, no QA). 6 or more go to `/super-board`, a GitHub Project board.
- Lanes:
  - `super-build`: worktree, test-first, 400-line PR cap, draft PR.
  - `super-qa`: test plan, gap check, evidence.
  - `super-review`: fresh context, adversarial, then the merge gate.
- `super-deploy` is planned but not built.
- Loop back: when a review is done, the next step is collecting again.
- Standalone tools: `/ui-refine-loop`, `/visual`, `/git-sync`, `/security-audit`.

## Who wrote what

| Kind | Count | Notes |
|---|---|---|
| external | 34 | Mostly mattpocock. Also ponytail (DietrichGebert), impeccable (pbakaus), humanizer (blader), verification (obra), context7, cloudflare security-audit, anthropics pr-security-review |
| public (Eric's) | 10 | super-board verbs, super-collect, ui-refine-loop, visual, git-sync |
| lane (Eric's) | 4 | build / qa / review / deploy (planned) |
| script / hook / board state | 45 | The glue: Python/shell scripts, Claude Code hooks, config |
| verb | 24 | impeccable commands |

Eric's own code is mostly glue: routing, policies, guards, and state. The skills are borrowed.

## Patterns worth adopting

1. **Reference, override thinly, vendor rarely.** Each external node records its `origin`, for example "mattpocock-skills (EricOS local override)" or "vendored blader/humanizer". Overrides exist only where behavior had to change: `implement`, `code-review`, `grill-with-docs`.
2. **Interactive skills are banned in unattended work.** "grilling is forbidden here and lives in lint." Questions belong where a human is present, never inside an autonomous worker. This maps to tflow's interactive vs autonomous split.
3. **Skill chain by label.** In super-build, "An explicit Skills: line wins; otherwise the type label picks the chain." For example, feature → implement → tdd → codebase-design, and bug → diagnosing-bugs. This is routing by intent, done in code.
4. **Decisions in code.** These forks are deterministic: the ticket-count fork, the 400-line cap, the merge policy exits (7 = money/auth/destructive schema/large diff, 8 = migration or a human step), and lint's 18 criteria.
5. **Onboard wizard is a direct model for `/tflow-setup`.**
   - 8 steps, one question each, recommended option first.
   - Must-haves are fixed without asking.
   - Answers are saved as they come, so the wizard can resume.
   - Repo files are written once at the end, after "Write everything".
   - It ends by naming the next command.
6. **Human handoff as state.** A `needs-you` label with a checklist comment ("🙋 Your turn on #N"), not an extra column.
7. **Guards as hooks.** Python stdlib scripts that print only when they block and exit 0 on their own errors ("a broken guard never stops work"). Examples: secrets, key literals, deletes outside the repo, protected push.
8. **Simplicity ladder (ponytail).** Ask in order: is it needed at all → is it already in the codebase → stdlib → native → an installed dep → one line → minimal code. It runs before the first line of code, and ponytail-review hunts only over-engineering.
9. **Writing standard plus humanizer** on every piece of prose the agents produce (commits, tickets, PR bodies).
10. **The map itself is data.** `diagrams/skill-map.json` holds nodes (what/when/how/source/origin), edges, and views. The visual map is generated from it.

## What does not fit tflow as is

- It is GitHub-Project centric and code-only. Video and writing work have no door.
- It is Claude Code specific: the hooks and the AskUserQuestion wizard. Workers need a "workflow" or "claude-p" backend.
- It is one fixed graph. tflow routes per story instead.
- Some skills are listed but not installed (testing-strategy, vitest, playwright-bp, qa-test-planner). The map admits stale parts.
