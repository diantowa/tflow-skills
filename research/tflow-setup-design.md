# /tflow-setup: design draft (2026-12-18)

The command that onboards one project. It is user-invoked, so it adds no context load. It follows the Eric wizard pattern:

- one question per step, recommended option first;
- answers saved as it goes;
- files written once, at the end;
- it ends by naming the next command.

## Flow

**0. Detect (code, no questions).**
- **Kind:** git repo or not. Media files with no code means a non-code project, e.g. video.
- **Age:** commit count, number of authors, first commit date.
- **Existing agent files:** `AGENTS.md`, `CLAUDE.md`, `.claude/`, `.agents/`, `CONTEXT.md`, `docs/adr`.
- **Stack:** from manifests (`Cargo.toml`, `package.json`, `svelte.config.*`, …).
- **House style:**
  - comment density per file;
  - commit message convention, and whether any commit carries a `Co-Authored-By` or "Generated with" trailer;
  - test layout.
- **Ship paths:** `Dockerfile` (`COPY . .`), release/zip scripts.

The result is **greenfield**, **brownfield** or **non-code**. Brownfield means real history and no tflow docs yet.

**1. Intent.** "Lo mau ngapain di project ini?" Skip it if the detection already makes the intent obvious.

**2. Privacy mode.** Detected first, asked only if nothing decides it.
- **Private, detected.** The project's own `.gitignore` already ignores agent files: `AGENTS.md`, `CLAUDE.md`, `.claude/`, `.cursor/`, `.agent*`. The team has decided no AI docs live in the repo, so setup takes that as the answer and asks nothing.
- **Open, detected.** Agent files are already tracked.
- **Neither.** Ask once; the global profile remembers the default.

**3a. Brownfield (approved):**
- **Map, read-only.** Modules, data flow, risky spots → `CONTEXT.md` plus mermaid diagrams, built with mattpocock `domain-modeling` / `codebase-design`.
- **House style.** Write the conventions found in step 0 as rules the agent follows. Example: "comments: rare, only why", when that is what the repo does.
- **AI-trace report.** Report only: AI-style comments, trailers. Cleanup is a separate decision, made with the team, in its own PR. It is never part of setup.

**3b. Greenfield:** `grilling` to settle intent and scope, then a spec (PRD-style skill from the catalog if the project warrants it).

**3c. Non-code:** intent, plus the per-domain skills from the catalog (e.g. hyperframes for video).

**4. Skills.** Pick the per-project skills from `~/.tflow/library.json` that match the intent and stack. Install them with `npx skills add <source> -s <name>` (no `-g`).

**5. Write and hand off.** Show what will be written, write it, and name the next command.


## Private mode: the companion repo

Goal: the agent works with full context, and the project repo, its history and its shipped artifacts stay free of AI docs and workflow traces. This is about workflow leakage, not about hiding AI use where a contract or policy requires disclosure.

### Shape

Every private project gets a **companion repo**: a separate git repo that holds everything the agent knows about the project.

```
~/Spaces/pureko/               the project (the team's repo, untouched)
  AGENTS.md -> ../pureko-notes/AGENTS.md     symlink, ignored by the project's own .gitignore
  CLAUDE.md -> ../pureko-notes/CLAUDE.md     symlink, same

~/Spaces/pureko-notes/         the companion (its own git repo, its own remote)
  AGENTS.md         the real instructions: source of truth
  CLAUDE.md         one line: @AGENTS.md (plus Claude-only bits if ever needed)
  CONTEXT.md        domain language, module map
  house-style.md    the team's conventions, captured in brownfield step 3a
  docs/             diagrams (mermaid), specs, ADRs
  memory/           decisions and preferences for this project
  link.json         project remote URL, known checkout paths, mode, created date
```

**Symlinks, not pointer files.** When an agent edits `AGENTS.md` from inside the project, the edit lands in the companion repo and gets versioned there. The project's own `.gitignore` already hides those names, so nothing shows up in `git status`. One source of truth, and no "update the pointer" step.

### Rules

- **The project's ignore rules are the boundary.** Only names the project already ignores go into its tree. Anything else the agent needs locally (per-project skills in `.agents/skills/`, `.claude/settings.local.json`) goes into `.git/info/exclude`. Never edit the project's `.gitignore`: that would be a visible change to the team's file.
- **One companion per project**, never one repo for all projects. Client projects carry different confidentiality terms. One leaking, being shared with a teammate, or a client asking for deletion then touches only that project.
- **Neutral name**, `<project>-notes`. It can show up in a Finder window or a shared screen.
- **Companion content is knowledge, not code.** Short snippets for context are fine. Copies of source files or secrets never go in. The project repo stays the only home of its code.

### Where the companion's history lives

This is one question per project, asked at setup. It depends on the project's NDA, which only the user knows:

- **Personal private remote** (GitHub, Gitea…). Gives backup and lets you pick the work up on another machine. Fine for your own projects and for clients that don't restrict where knowledge about their system lives.
- **Local git only**, with history kept on this machine and backup by whatever covers the disk. For strict NDAs, where architecture notes about the client's system must not sit on third-party infra.

It never goes under the client's org or infra: that's exactly where the workflow shouldn't show.

### Lifecycle

- **Setup:**
  - create the companion and run `git init`;
  - write the files;
  - symlink `AGENTS.md` and `CLAUDE.md` into the project;
  - add the extra names to `.git/info/exclude`;
  - install the local hooks;
  - record the checkout path in `link.json`.
- **New machine or fresh clone:** setup matches the project's git remote against `link.json` in known companions, clones the companion if it's missing, and relinks. Nothing to rewrite.
- **Worktrees:** a local `post-checkout` hook recreates the symlinks in each new worktree. Hooks and `info/exclude` are shared by all worktrees (verified). Symlink targets are absolute paths, so `../` never breaks.
- **Saving:** at the end of a session, or at `handoff`, the agent commits the companion with a plain message. Push only when the user asks, same as any repo.

### Guards (local hooks in the project, never committed)

- **commit-msg:** refuse `Co-Authored-By:` AI trailers and "Generated with" lines.
- **pre-commit:** refuse staging anything that resolves into the companion path, in case someone runs `git add -f`.
- **Agent side:** turn commit/PR attribution off in local settings. The exact Claude Code key needs checking against current docs.

### What leaks most

Files are the easy part. The common leaks are commit trailers, PR footers, AI-style comments ("This function handles…", emoji, over-explaining), and a sudden style shift in the code. Private mode leans on `house-style.md` plus the commit-msg hook for those.

### Known limits

- A Dockerfile with `COPY . .` copies the two symlinks as dangling links, unless the project's `.dockerignore` covers them. Setup reports this; it never edits the team's files.
- On Windows, symlinks need Developer Mode. Fallback there: plain pointer files, ignored the same way.
- Re-verify against current docs: Codex follows a symlinked `AGENTS.md`; Claude Code's `@AGENTS.md` import and its attribution setting.
