---
name: tflow-setup
description: Onboard one project. Reads the repo, asks only what it can't look up, and writes the project's agent docs and per-project skills. Use when the user wants to set up, onboard or start using tflow in a project ("setup project ini", "onboard repo ini"), or starts work in a repo that has no AGENTS.md written by tflow.
---

# tflow-setup

Onboards the current project once, so no agent has to be re-fed the same context. Calling it is the yes: run straight through to written files.

- facts come from code;
- every gap with a safe default gets that default, listed at the end;
- only questions that pass the gate reach the user, one at a time, recommended option first. A repo with clear evidence may need none;
- every file is written once, at the end.

Paths are relative to this skill's folder.

## Question gate

Ask only when the answer changes the outcome, can't be looked up, has no known preference in `~/.tflow/profile.md`, and is costly to get wrong. Decide everything else and list it under "Yang gue putuskan sendiri" at the end.

**Candor:** when the user's choice has a hidden cost or goes against the evidence, say so in one line, offer the real alternatives, then follow their decision.

## Steps

1. **Detect.** Run `python3 -I scripts/detect.py`. It reads the repo, writes nothing and asks nothing. Treat its JSON as facts. Done when you have `kind`, `mode`, `setup`, `runtime` and `history`.
   - If `setup` is `relink`: a companion already exists. Follow only the relink part of [private-mode.md](private-mode.md), then jump to step 8.

2. **Intent.** Ask "lo mau ngapain di project ini?" as a choice, not an open question: build 2–4 options from the README, the manifest, the repo's parts and recent commits (e.g. "lanjut fitur + release", "fokus ke `site/`", "maintenance + test"), recommended option first, with room for the user's own answer. The answer decides what Verify covers and which skills to offer. Skip it only when the user's opening message already says what the work is. Done when you can say in one line what the work is.

3. **Mode.**
   - `private` or `open` came from evidence: state it with its `mode_evidence` and don't ask.
   - `unknown`: ask once, recommending `open` for the user's own projects and `private` for client or team repos.
   - Save the answer as the default in `~/.tflow/profile.md`.

4. **Environments.** Settle where code is built, tested and deployed, and what each environment allows. Follow [environments.md](environments.md); it asks only when the defaults don't fit. Done when every environment the project touches has a risk tier.

5. **Branch on `kind`:**
   - `brownfield`: follow [brownfield.md](brownfield.md) (map, house style, AI-trace report).
   - `greenfield`: run the `grilling` skill on intent and scope until the first slice of work is clear. If the project warrants a spec, offer a PRD-style skill from the catalog.
   - `non-code`: ask what the deliverable is (video, document, design…), then go to step 6.

6. **Skills.**
   - From `~/.tflow/library.json`, pick only the skills this intent, stack and kind need, with the reason per skill. Don't stop to ask: list them in the hand-off as an offer.
   - When the user takes the offer, install inside the project with `npx skills add <source> -s <name>`, without `-g`.
   - In private mode, add the install dirs (`.agents/`, `.claude/`) to `.git/info/exclude` first, unless the team's `.gitignore` already covers them.
   - Stack rules count as skills here, for example a TypeScript best-practices skill for a TS repo. They are per project, never global.
   - Done when the list is ready for the hand-off (it may be empty).

7. **Write.**
   - Write them once, without a preview: new files are untracked and `git` shows and undoes them. Don't commit them; the user decides that.
   - **open:** write `AGENTS.md` (plus `CLAUDE.md` containing `@AGENTS.md`) and `CONTEXT.md` in the repo. If the repo already tracks one of these files, show the diff and get a yes before changing a team file. That is the one yes setup asks for itself.
   - **private:** create the companion and its links, following [private-mode.md](private-mode.md).
   - `AGENTS.md` holds:
     - intent;
     - kind and stack;
     - house style (brownfield);
     - the environment table from step 4;
     - the installed per-project skills, and when to reach each one;
     - the marker `<!-- tflow: 3 -->` as the first line, so `towa-mode` can tell which setup version wrote the file;
     - the **How we work** section, copied as written. The router itself lives in `towa-mode`, so changes to it reach every project without editing their files:

       > ## How we work
       >
       > Work through towa-mode: at the start of a session, load the `towa-mode` skill and follow it. It is in your skills folder (usually `~/.agents/skills/towa-mode/SKILL.md`). If you have no such skill, skip this section.

     - a pointer to `CONTEXT.md` and `docs/`;
     - a **Verify** section: the exact commands to build, test and run the app or drive the changed behavior, and where each runs (local, remote host or CI, from step 4). Take them from the repo's scripts, CI config and README; ask only for what those don't show. If nothing drives the real app yet, write that down as an open item and offer `/tflow-verify` in the hand-off;
     - the claims rule, copied as written:

       > **Every claim has a source.** Tag what you state as checked (you ran or read it: name the command, file or commit), from the record (cite it), or inferred (say so, and what it rests on). Never present an inference as fact. When you don't know why something is the way it is, in the code or in what the user said, find the reason before you judge or change it: the record first (`/tflow-why`), then one short question. If no reason turns up, say so; don't invent one. Once the next step is clear, take it: don't re-argue settled decisions.

     - the code-first rule, copied as written:

       > **Code is the truth; comments are claims.** When reading or debugging, follow the code path and run it before you trust a comment, docstring, name or doc. If a comment and the code disagree, the code wins: say so, and fix or delete that comment only if it is inside your change. Never add a comment that narrates what the code does.

     - the context budget rule, copied as written:

       > **Context budget: aim for 200k tokens, never pass 300k. Managing it is the agent's job, not the user's.** Keep the state in files: before the context nears 200k, write or refresh the handoff (done, next, open decisions) in `docs/` (or the companion), so a compaction or a fresh context loses nothing. Then keep working, first option the harness has: (1) subagents or background agents: coordinate, and run each next ticket in a fresh one with the ticket and the handoff, then check its evidence and gate it here (`tflow-work` step 8); (2) compaction: let the harness compact, or ask the user for `/compact` in one line when you can't trigger it, then continue from the handoff; (3) neither: offer a fresh session with the exact prompt. At 300k, hand off at once and mark where work stopped. You cannot count tokens exactly: treat a compaction, or re-reading files you already read, as a sign you are past 200k.

     Keep it short. It loads on every turn.

8. **Hand off.** Report what was written and where, and the skill offer from step 6. Close with "Yang gue putuskan sendiri" (every default you took, so the user can correct one in a word), then name the next step as a `/tflow-work` call: usually the first slice of work from step 2 or 5.
