# Skill triage: draft (2026-12-18)

This is a read-only study. Nothing has been moved or deleted yet.

## Method

- **Logs scanned:** local Claude Code (`~/.claude/projects`, 1.6 GB) and Codex (`~/.codex/sessions`, 1.0 GB).
- **What counts as a use:**
  - a `Skill` tool call,
  - a `/slash` command,
  - a tool call that reads `skills/<name>/SKILL.md`.
- **What does not count:** skill listings inside system or developer prompts.
- **Window:** 2026-11-12 → 2026-12-18. Claude deletes sessions after 30 days by default (`cleanupPeriodDays` is unset), so older evidence is gone.
- **Not scanned:** OpenCode, Gemini, Factory, Pi, Cursor.
- **Privacy:** the scanner ran locally and kept only names, counts, dates and project dirs.

## Result: 26 of 114 global skills were used at least once

| Skill | Uses | Sessions | Projects | Agent | Source |
|---|---|---|---|---|---|
| ego-browser | 36 | 26 | 8 | claude, codex | manual |
| brainstorming | 25 | 21 | 12 | codex | obra/superpowers |
| context7-mcp | 11 | 11 | 11 | codex | manual |
| diagnosing-bugs | 16 | 13 | 3 | codex | mattpocock |
| tactile-design | 14 | 7 | 4 | claude | kosta4a |
| grilling / grill-me / grill-with-docs | 11 / 8 / 1 | 4 / 3 / 1 | 3 / 2 / 1 | claude | mattpocock |
| better-* (8 skills) | 4–14 each | 2–3 | **1** | claude | jakubkrehel |
| writing-for-agents | 3 | 2 | 2 | claude | mattpocock |
| pureko | 61 | 3 | 3 | claude | manual (own project, so this is a dev signal, not a usage signal) |
| typesafe-ai, handoff, herdr, cua-driver, impeccable, lean-ctx, upskill, web-perf | 1–3 | 1 | 1 | | |

**88 skills had zero uses in the window.** That includes most of mattpocock (to-spec, to-tickets, wayfinder, tdd is not even installed globally), plus taste-skill ×11, gsap ×8, emilkowalski ×6, and the Cloudflare/Go/DB skills.

Caveats:
- 5 weeks is short. Zero uses here means "not lately", not "never useful".
- A high count can also mean over-triggering. `brainstorming`'s description starts with "You MUST use this before any creative work". Codex loaded it in 21 sessions, which may be the description forcing itself in rather than the user choosing it.

## Draft decision table

These tiers are adapted from pureko's risk tiers.

| Tier | Meaning | Skills | Action |
|---|---|---|---|
| **Keep global** | Used across many projects, or a meta tool | ego-browser, context7-mcp, grilling, typesafe-ai, writing-for-agents, handoff (+ tflow later) | stay in `~/.agents/skills` |
| **1: comes back by itself** | Has a lock entry, so `npx skills add` can reinstall it | all locked, unused or single-project skills (~70) | move to the catalog and uninstall globally |
| **2: costs** | Manual install with no source in the lock file | 22 skills (cloudflare ×6, cratedb ×2, lean-ctx, rex, ardia, fusio-maxima, …) | record the source path or a backup before moving. Never automatic |
| **3: yours** | The user's own or local overrides | pureko, tactile-design (real dir in `~/.claude/skills`), cua-driver | never touched by triage |
| **Duplicate or overlap** | Same job, several skills | grill-me ⊂ grilling, design-taste-frontend-v1 / gpt-taste / minimalist-ui, emilkowalski animation ×4 vs better-motion | pick one per job, catalog the rest |
| **Ask the user** | Judgment call | brainstorming (12 projects, but possibly over-triggering), diagnosing-bugs (3 projects), tactile-design (4) | decide per row |

## Notes for pureko

- **Skill hygiene as a junk category.** Leftovers that look like build or app junk:
  - `~/.claude/plugins/cache` is 248 MB and holds old plugin versions (frontend-design has 10, claude-md-management 3, project-artifact 3).
  - `~/.claude/skills/.trash` holds 3 old entries.
  - `~/.npm/_npx` is 34 MB.
  - Two skills exist both as real dirs in `~/.claude/skills` and in `~/.agents/skills` (cua-driver, tactile-design).
- **Provenance check.** 22 skills in `~/.agents/skills` have no lock entry. pureko could flag "no source on record" the way it flags `leftovers`, as tier 2: you can't get it back once it's gone.
- **Evidence vs cleanup tension.** pureko's `app` category cleans agent logs (`~/.codex`, `~/.gemini`). Those logs are the only usage evidence for triage, and Claude already deletes sessions after 30 days. Options:
  - pureko writes a usage summary (counts only) before it cuts logs, or
  - tflow snapshots `usage.json` on each triage.
  In either case the counts survive the cleanup.
