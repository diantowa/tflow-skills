---
name: tflow-setup
description: Onboard one project. Reads the repo, asks only what it can't look up, and writes the project's agent docs and per-project skills. Use when the user wants to set up, onboard or start using tflow in a project ("setup project ini", "onboard repo ini"), or starts work in a repo that has no AGENTS.md written by tflow.
---

# tflow-setup

Onboards the current project once, so no agent has to be re-fed the same context. It works like a wizard:

- facts come from code;
- only weighty questions reach the user, one at a time, recommended option first;
- every answer is kept in the session as you go;
- every file is written once, at the end.

Paths are relative to this skill's folder.

## Question gate

Ask only when the answer changes the outcome, can't be looked up, has no known preference in `~/.tflow/profile.md`, and is costly to get wrong. Decide everything else and list it under "Yang gue putuskan sendiri" at the end.

**Candor:** when the user's choice has a hidden cost or goes against the evidence, say so in one line, offer the real alternatives, then follow their decision.

## Steps

1. **Detect.** Run `python3 -I scripts/detect.py`. It reads the repo, writes nothing and asks nothing. Treat its JSON as facts. Done when you have `kind`, `mode`, `setup`, `runtime` and `history`.
   - If `setup` is `relink`: a companion already exists. Follow only the relink part of [private-mode.md](private-mode.md), then jump to step 8.

2. **Intent.** Ask "lo mau ngapain di project ini?", unless the repo and the user's opening message already make it obvious. Done when you can say in one line what the work is.

3. **Mode.**
   - `private` or `open` came from evidence: state it with its `mode_evidence` and don't ask.
   - `unknown`: ask once, recommending `open` for the user's own projects and `private` for client or team repos.
   - Save the answer as the default in `~/.tflow/profile.md`.

4. **Environments.** Settle where code is built, tested and deployed, and what each environment allows. Follow [environments.md](environments.md). Done when every environment the project touches has a risk tier.

5. **Branch on `kind`:**
   - `brownfield`: follow [brownfield.md](brownfield.md) (map, house style, AI-trace report).
   - `greenfield`: run the `grilling` skill on intent and scope until the first slice of work is clear. If the project warrants a spec, offer a PRD-style skill from the catalog.
   - `non-code`: ask what the deliverable is (video, document, design…), then go to step 6.

6. **Skills.**
   - From `~/.tflow/library.json`, pick only the skills this intent, stack and kind need. Propose them as one list, with the reason per skill.
   - Install the approved ones inside the project with `npx skills add <source> -s <name>`, without `-g`.
   - In private mode, add the install dirs (`.agents/`, `.claude/`) to `.git/info/exclude` first, unless the team's `.gitignore` already covers them.
   - Stack rules count as skills here, for example a TypeScript best-practices skill for a TS repo. They are per project, never global.
   - Done when every proposed skill is installed or declined.

7. **Write.**
   - Show the file list and a short preview, then write them once.
   - **open:** write `AGENTS.md` (plus `CLAUDE.md` containing `@AGENTS.md`) and `CONTEXT.md` in the repo. If the repo already tracks an `AGENTS.md`, show the diff and get a yes before changing a team file.
   - **private:** create the companion and its links, following [private-mode.md](private-mode.md).
   - `AGENTS.md` holds:
     - intent;
     - kind and stack;
     - house style (brownfield);
     - the environment table from step 4;
     - the installed per-project skills, and when to reach each one;
     - the **How we work** section, copied as written (it is the router: it makes the tflow skills start from conversation, no slash command needed):

       > ## How we work
       >
       > tflow skills live at `~/.agents/skills/<name>/SKILL.md`. When a row matches, read that file and follow it, without waiting for a slash command. Say in one line which one you are using. A trigger starts a skill; it never skips the skill's own yes-points.
       >
       > | When | Use |
       > |---|---|
       > | the user asks for a change: a feature, fix or refactor ("tolong…", "bikin…", "benerin…") | `tflow-work` |
       > | a tiny, obvious change: one file, a few lines, nothing to decide | just do it and show proof; no tickets, no handoff |
       > | "how does X work", "gimana X", or before changing code you haven't read | `tflow-how` |
       > | "why is X like this", a regression, or before changing or arguing with something whose reason you don't know | `tflow-why` |
       > | "teach me", "ajarin", "biar gue paham" | `tflow-teach` |
       > | a change can't be proven because nothing drives the real app | `tflow-verify` |
       > | a split left two or more independent tickets, or a large read-only sweep | offer `tflow-swarm`; workers cost money, so ask first |
       > | an open design choice | the grilling skill, through the question gate |
       > | a bug | reproduce it, trace the code path, read comments last |

     - a pointer to `CONTEXT.md` and `docs/`;
     - a **Verify** section: the exact commands to build, test and run the app or drive the changed behavior, and where each runs (local, remote host or CI, from step 4). Take them from the repo's scripts, CI config and README; ask only for what those don't show. If nothing drives the real app yet, write that down as an open item and offer `/tflow-verify` in the hand-off;
     - the claims rule, copied as written:

       > **Every claim has a source.** Tag what you state as checked (you ran or read it: name the command, file or commit), from the record (cite it), or inferred (say so, and what it rests on). Never present an inference as fact. When you don't know why something is the way it is, in the code or in what the user said, find the reason before you judge or change it: the record first (`/tflow-why`), then one short question. If no reason turns up, say so; don't invent one. Once the next step is clear, take it: don't re-argue settled decisions.

     - the code-first rule, copied as written:

       > **Code is the truth; comments are claims.** When reading or debugging, follow the code path and run it before you trust a comment, docstring, name or doc. If a comment and the code disagree, the code wins: say so, and fix or delete that comment only if it is inside your change. Never add a comment that narrates what the code does.

     - the session budget rule, copied as written:

       > **Session budget: aim for 200k tokens, never pass 300k.** Work on one task per session. Near 200k, start no new topic: finish only the topic still open, then write a handoff: what is done, what is next, and the open decisions, saved to `docs/` (or the companion). Tell the user to start a fresh session from it. Past 200k, write the handoff as soon as that open topic closes. At 300k, write it even if the topic is unfinished, and mark where it stopped. You cannot count tokens exactly: treat a compaction, or re-reading files you already read, as a sign you are past 200k.

     Keep it short. It loads on every turn.

8. **Hand off.** Report what was written and where. Close with "Yang gue putuskan sendiri", then name the next step as a `/tflow-work` call: usually the first slice of work from step 2 or 5.
