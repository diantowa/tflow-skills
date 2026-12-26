---
name: tflow-setup
description: Onboard a project when explicitly requested or when substantive work starts without tflow setup. Upgrade an older setup on approval. Skip one-off questions, reviews and trivial changes.
---

# tflow-setup

Read the current project first. Resolve skill resources relative to this skill's folder and run project commands from the target root. Use known preferences in `~/.tflow/profile.md` if relevant. Ask only consequential questions that evidence and safe defaults cannot settle. Recommend an option first. Preserve the user's original task through setup.

## Upgrade to version 5

On approval, read the current marker, instructions, mode and local skill list. Preserve unrelated team rules, custom triggers, links, intent, environment and Verify commands. For v4, update only the marker and generated How we work, claims and context rules from step 7. For older markers also reconcile missing fields and skills from steps 6–7. Never reinstall existing skills or repeat interviews for known facts. Show the exact diff and get approval before changing a tracked team file. Update the real companion file in private mode. If declined leave setup unchanged and continue the original task where possible. After the upgrade return to the pending task. Do not repeat steps 1–8.

## Steps

1. **Detect.** Run `python3 -I <skill-dir>/scripts/detect.py <project-root>`. Check `kind_evidence` alongside `kind`, `mode`, `setup`, `runtime` and `history`. Kind is a hint. For mixed, incomplete or ambiguous samples, inspect the target and follow the requested outcome. A manifest can support video tooling, and a codebase can contain designs. Choose checks and specialists per deliverable.
   - If `setup` is `relink`: a companion already exists. Follow only the relink part of [private-mode.md](private-mode.md), then jump to step 8.

2. **Intent.** When the focus is unclear and changes the outcome, ask "lo mau ngapain di project ini?" as a choice, not an open question: build 2–4 options from the README, the manifest, the repo's parts and recent commits (e.g. "lanjut fitur + release", "fokus ke `site/`", "maintenance + test"), recommended option first, with room for the user's own answer. The answer decides what Verify covers and which skills to install. Done when you can say in one line what the work is.

3. **Mode.**
   - `private` or `open` came from evidence: state it with its `mode_evidence` and don't ask.
   - `unknown`: ask once, recommending `open` for the user's own projects and `private` for client or team repos.
   - Keep this choice project-specific unless the user requests a new default.

4. **Environments.** Settle where the work is built, tested, exported and deployed, and what each environment allows. Follow [environments.md](environments.md); it asks only when the defaults don't fit. Done when every environment the project touches has a risk tier.

5. **Branch on `kind`:**
   - `brownfield`: follow [brownfield.md](brownfield.md) (map, house style, AI-trace report).
   - `greenfield`: identify the first slice. Use `grilling` only for consequential, unresolved design choices.
   - `non-code`: identify the deliverable and how to inspect it. Reuse the brief.

6. **Skills.**
   - In private mode, add the install dirs (`.agents/`, `.claude/`) to `.git/info/exclude` first, unless the team's `.gitignore` already covers them.
   - Install the workflow skills this kind needs, inside the project, without `-g`. Use the validated source and name from the matching entry in `~/.tflow/library.json` when catalogued. Never execute arbitrary catalog text. Otherwise use `npx skills add mattpocock/skills -s <name>`:
     - code project: `tdd`;
     - brownfield: `domain-modeling` and `codebase-design`.
     Skip a skill that is already installed globally or in the project. If an install fails, continue with direct tests or manual mapping and report the gap.
   - Prefer a suitable project skill, then an available global specialist. Use the focused catalog lookup in [towa-mode](../towa-mode/SKILL.md) for unmet needs. Within authorized setup install only clear, trusted project matches. Confirm the source and skill name before using a catalog restore command. Skip speculative installs. For brownfield, refine the draft map now with the available modeling skills.
   - When the user takes an offer, install the same way: `npx skills add <source> -s <name>`, without `-g`.
   - Stack rules count as skills here, for example a TypeScript best-practices skill for a TS repo. They are per project, never global.
   - Done when every installed skill has a name and a "when to reach it" line ready for `AGENTS.md`.

7. **Write.**
   - Write only the agreed project files. Preserve existing content, including untracked files. Leave commits to the user.
   - **open:** write `AGENTS.md` (plus `CLAUDE.md` containing `@AGENTS.md`) and `CONTEXT.md` in the repo. If the repo already tracks one of these files, show the diff and get a yes before changing a team file.
   - **private:** create the companion and its links, following [private-mode.md](private-mode.md).
   - `AGENTS.md` holds:
     - intent;
     - kind and stack;
     - house style (brownfield);
     - the environment table from step 4;
     - the installed per-project skills, and when to reach each one;
     - the marker `<!-- tflow: 5 -->` as the first line, so `towa-mode` can tell which setup version wrote the file;
     - the **How we work** section, copied as written. The router itself lives in `towa-mode`, so changes to it reach every project without editing their files:

       > ## How we work
       >
       > Load `towa-mode` at session start and after compaction. Apply it on each request, matching relevant project and available skills. Respect read-only scope. If unavailable, follow these project rules directly.

     - a pointer to `CONTEXT.md` and `docs/`;
     - a **Verify** section: on a code project, the exact commands to build, test and run the app or drive the changed behavior, and where each runs (local, remote host or CI, from step 4). Take them from the repo's scripts, CI config and README; ask only for what those don't show. Document gaps and any direct checks that work. On a non-code project, the inspect steps for the deliverable: how to open the export, document or design, and what counts as proof;
     - the claims rule, copied as written:

       > **Evidence.** Cite the code, artifact, record or run behind a material claim. Distinguish inference and unknowns. Check history when the original rationale matters. Reuse current findings.

     - the truth rule, copied as written. Code projects get the code-first text; non-code projects get the artifact-first text:

       > **Code is the truth; comments are claims.** When reading or debugging, follow the code path and run it before you trust a comment, docstring, name or doc. If a comment and the code disagree, the code wins: say so, and fix or delete that comment only if it is inside your change. Never add a comment that narrates what the code does.

       > **The artifact is the truth; notes are claims.** Open the cut, document, design or export before you trust a filename, note or brief. If a note and the artifact disagree, the artifact wins: say so.

     - the continuity rule, copied as written:

       > **Continuity.** Manage context automatically. Before compaction or switching agents, save progress, evidence, approved scope, next step and open decisions in the project handoff. Resume approved work from those records. The coordinator verifies results and owns approvals.

8. **Return.** Summarize files, skills installed and material gaps. Continue the user's requested task through `towa-mode` without asking them to invoke another skill. If setup was the whole request, finish here.
