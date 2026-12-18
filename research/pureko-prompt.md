# Prompt: pureko — agent-skill hygiene

Paste into an agent session opened in `/Users/yu/Spaces/pureko`.

---

You're working on pureko (Rust CLI, disk/cache cleaner, v0.3.2). Read the repo first: README, the category registry, how risk tiers are assigned, and how `-n --json` preview output is shaped. Follow the existing conventions; don't invent a parallel system.

Goal: pureko should understand AI-agent skill and plugin storage. Today it only knows agent *logs* (`app` category: `~/.codex`, `~/.gemini`). Three gaps, found while auditing one machine (114 global skills, 88 never used):

## 1. Skill/plugin junk as a category

Observed on a real machine:

- `~/.claude/plugins/cache` = 248 MB. One plugin kept 10 old versions, two others kept 3 each. Only the version the plugin config points at is live.
- `~/.claude/skills/.trash`: 3 leftover entries.
- `~/.npm/_npx` = 34 MB of one-shot `npx` installs (e.g. `npx skills`).
- The same skill existing twice: as a real directory in `~/.claude/skills/<name>` and also in `~/.agents/skills/<name>`. Real dirs, not symlinks.

Expected tiers (check against pureko's own tier definitions, and push back if one doesn't fit):

- Old plugin cache versions, `_npx`, `.trash` → tier 1 (comes back on its own, or was already thrown away).
- Duplicate skill copies → tier 3 (could hold local edits). Report them and show a diff summary if the two copies differ. Never pick a winner on your own.

Never touch the active plugin version or anything a symlink points to. Work out which version is active from the plugin's own metadata, not from the newest mtime.

## 2. Provenance check

`~/.agents/.skill-lock.json` (written by the `npx skills` CLI) records where each installed skill came from: source, sourceUrl, commit, skillFolderHash. A skill folder in `~/.agents/skills` that has no lock entry was installed by hand. If it's deleted, nothing can restore it.

- Skill with a lock entry → it can be reinstalled (`npx skills add <source> -s <name>`). Show that command in the explanation.
- Skill with no lock entry → tier 2 at least, worded plainly: "no record of where this came from; once removed, it's gone."
- Lock entry with no folder → stale record. Report it; don't treat it as junk.

## 3. Save usage evidence before cleaning logs

Agent session logs are the only record of which skills actually get used. The `app` category cleaning `~/.codex`/`~/.gemini`, and Claude Code's own 30-day `cleanupPeriodDays`, both wipe that evidence.

Before pureko cleans agent logs, offer to write a counts-only summary, e.g. `~/.local/share/pureko/skill-usage.json`:

- Skill name → uses, number of sessions, number of projects, last-used date, which agents.
- Merge with the previous summary; don't overwrite it.
- Never store prompt text, file contents, or message bodies. Store names, counts and dates only.

A reference scanner that already does this extraction is at `/Users/yu/.t3/projects/tflow-skills/research/skill_usage.py`. It is read-only; port the logic, don't shell out to it. It counts: Claude `Skill` tool calls, `<command-name>` slash commands, and Read/Bash/Codex tool calls that open `skills/<name>/SKILL.md`. Skills that only appear in the prompt's skill list don't count as use.

## Rules

- Keep pureko's workflow: preview with `-n --json`, plain-language explanation by tier, set aside / restore, and remove only what the user approved. Tier 2/3 are never auto-removed.
- Cross-platform: resolve paths per OS the same way existing categories do. Skip paths that don't exist; never error on them.
- Tests: use fixture dirs (fake plugin cache with several versions, a lock file with stale and missing entries, a duplicate skill). Don't test against the real home directory.
- Before coding, write a short plan covering: where each piece goes in the category registry, the tier for each item, and anything in this brief that contradicts pureko's current design. Then wait for an OK.
- Don't commit or release without being asked.
