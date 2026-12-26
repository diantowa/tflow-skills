# Private mode: the companion repo

The project repo carries no AI docs and no workflow traces. Everything the agent knows about the project lives in a **companion repo** beside it. The trigger is usually the team's own `.gitignore` ignoring agent files.

The boundary: only names the team's `.gitignore` already ignores go into the project tree. Anything else local goes in `.git/info/exclude`. The team's `.gitignore` and `.dockerignore` stay untouched; editing either would itself be a trace.

## Create (setup: new)

1. **Name and place.** Use `<project>-notes` beside the project. Ask where its history lives, because it depends on the client's NDA:
   - **personal private remote**, for backup and work on other machines;
   - **local git only**, for strict NDAs.

   It never lives under the client's org or infra.

2. **Create** the companion with `git init` and these files:
   ```
   AGENTS.md         the real instructions (step 7 of SKILL.md)
   CLAUDE.md         @AGENTS.md
   CONTEXT.md        docs/        memory/
   link.json         {"remote": "<project origin url>", "paths": ["<abs project path>"], "mode": "private", "created": "<date>"}
   ```
   Knowledge only: no copies of source files, no secrets.

3. **Link.**
   - Symlink `AGENTS.md` and `CLAUDE.md` from the project root to the companion files, using absolute paths.
   - Only link names that detect reported as `ignored_by` the team's `.gitignore`. Any other name the agent needs goes into `.git/info/exclude` first.
   - Check `git status --porcelain` afterwards. It must show nothing new.

4. **Hooks.** Install them in the project's `.git/hooks`. They're local, never committed, and shared by worktrees.
   - `post-checkout`: recreate the two symlinks if missing, for new worktrees.
   - `commit-msg`: refuse `Co-Authored-By:` AI trailers and "Generated with" lines.
   - `pre-commit`: refuse any staged path that resolves into the companion.

   If a hook of the same name already exists, chain to it rather than replacing it.

5. **Attribution off.** Turn off commit/PR attribution in the agent's local, untracked settings. For Claude Code that's `.claude/settings.local.json`; check the current key name in its docs first.

6. **Report ship risks** from detect's `ship`, e.g. `COPY . .` with no `.dockerignore` cover. Report them only; never edit the team's files.

## Relink (setup: relink)

The companion exists (another machine, a fresh clone, a new worktree). Add the current path to `link.json` `paths`, then redo steps 3 and 4. Nothing else is rewritten.

## Saving

When authorized, commit changed project notes in the companion at handoff or session end. Skip read-only requests. Push only when the user asks.
