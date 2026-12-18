---
name: tflow-triage
description: Shrink the global skill set to what is actually used, using evidence from local agent logs. Moves the rest to a catalog you can reinstall from.
disable-model-invocation: true
---

# tflow-triage

Every global skill's description loads on every turn of every agent. Triage keeps the global set small: skills with evidence of use stay, and the rest move to `~/.tflow/library.json`, where each entry has a one-line restore command for a per-project install.

The scripts decide; paths below are relative to this skill's folder. You run them, show the result, and put the `ask` rows to the user. Only `apply` changes anything outside `~/.tflow`.

## Steps

1. **Record evidence.** Run `python3 -I scripts/scan.py`. It merges explicit skill use from Claude Code and Codex logs into `~/.tflow/usage.json`. The output holds counts only and nothing leaves the machine. Done when it prints a history summary.

2. **Plan.** Run `python3 -I scripts/triage.py plan`. Done when every global skill has a tier.

3. **Show the user.**
   - Give the tier totals.
   - List the `ask` rows, each with its numbers and a recommendation.
   - Mention `stale` rows once.
   - Tier 2, 3 and `keep` rows are listed but need no decision.

   Candor applies. Say so when the numbers are weak:
   - The evidence window is short (`evidence_days`).
   - A high count may come from a description that forces itself in ("You MUST use this…") rather than from the user choosing the skill.

   Done when the user has answered every `ask` row. Ask about all of them together, recommended option first, never one at a time.

4. **Apply tier 1.**
   - Collect the names the user approved: all tier-1 rows, plus any `ask` row the user chose to move.
   - Run `python3 -I scripts/triage.py apply NAME...`. It backs up `~/.agents/skills` and the lock file to `~/.tflow/attic/<date>/`, writes the catalog entries, then runs `npx skills remove -g`.
   - Done when it reports "still on disk: none".

5. **Keep decisions.** Add any skill the user chose to keep to `~/.tflow/keep.txt`, so the next run doesn't ask again.

6. **Report.**
   - What moved, how many global skills remain, and where the backup is.
   - The restore line: `npx skills add <source> -s <name>`, run inside the project, without `-g`.
   - A "Yang gue putuskan sendiri" block for anything you decided without asking.

## Tiers

Tiers are adapted from pureko's risk tiers: the higher the tier, the more it costs to undo.

| Tier | Meaning | Triage does |
|---|---|---|
| keep | listed in `~/.tflow/keep.txt` | nothing |
| 1 | has a lock entry, so it can be reinstalled | moves it on approval |
| 2 | no lock entry: nothing records where it came from | reports it. The user records the source before anything moves |
| 3 | the user's own copy (real dir in `~/.claude/skills`) | reports it, never touches it |
| ask | the evidence can't decide | asks |
| stale | lock entry with no folder | reports it |

Tier 2, 3, `keep` and `stale` never move through `apply`. The script refuses them.
