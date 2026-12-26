---
name: towa-mode
description: Coordinate natural requests in a tflow project, including follow-ups, questions, reviews, changes and proof. Load at session start, after compaction, on “pakai tflow”, or when project work starts without setup.
---

# towa-mode

Apply on every turn. Use the current project instructions. Load a named tflow skill from `../<name>/SKILL.md` only when needed. Reuse loaded instructions and findings while they still apply.

## Recover the task

- Carry forward the active goal, user limits and pending decisions. A reply to a question resolves only that question. “Lanjut”, “ok” or “gas” continues the last clear step. Incorporate any new constraints first.
- Only for a continuation with no active step, check the latest relevant handoff in `docs/handoff/` (or the private companion), its plan and current files. Resume the next unfinished, approved item through `tflow-work`. Skip completed work. If multiple options remain or nothing identifies the task, ask one short question. Never infer permission for a gated action from stale notes.
- An unattended worker follows only its assigned brief. No onboarding, interviews, delegation or follow-on tickets. Report missing decisions to the coordinator.

## Decide what the user wants

Identify all outcomes and exclusions before choosing tools. Questions, bug reports, comparisons, reviews and requests for evidence alone are read-only. “Review dulu” or “jangan ubah” blocks edits, installs, setup writes and fixes. A request to change something authorizes only its scope. A new goal takes priority over pending work.

Check the `<!-- tflow: N -->` marker in `AGENTS.md`. Current version is **5**. On explicit onboarding or first substantive change without setup, run `tflow-setup` once, then resume any original task. Skip onboarding for one-off checks, questions and trivial edits. For an explicit upgrade run `tflow-setup` in upgrade mode. Otherwise on older versions offer a targeted upgrade once during substantive work. Continue under existing rules if declined. Preserve newer versions.

## Combine only the steps that help

Use all applicable rows in dependency order. A request for proof or explanation never displaces a requested change. Follow explicit user ordering.

| Need | Action |
|---|---|
| Review, critique or compare | Inspect the actual work. Lead with findings, impact, evidence and trade-offs. |
| How it works or where it lives | Use `tflow-how` for a walkthrough. Inspect a clear target directly for internal preparation. |
| Current symptom | Reproduce safely or inspect, trace the cause. If unclear use `diagnosing-bugs` where available, or test one hypothesis at a time. Fix only when requested. |
| Historical rationale | Use `tflow-why` for a decision, regression history or a constraint that could change the solution. |
| Learn or connect how and why | Use `tflow-teach` with findings already gathered. |
| Change | Inspect affected users and check [change risk](../tflow-work/sizing.md#change-risk-tier) and environment first. A tiny, obvious, reversible tier 1 edit can run directly with a focused check. All tier 2–3 changes, tickets, comment sweeps, uncertain risk and larger edits use `tflow-work`. |
| Prove | Show current evidence or run the project's check against the final result. Use `tflow-verify` for gaps or requested automation. For comparisons establish a baseline before edits. |

For a broad read-only investigation, offer `tflow-swarm` only if parallelism would help and wait for approval. For other requests answer directly. Pruning installed skills stays user-invoked via `/tflow-triage`.

## Select expertise as the task unfolds

Before each phase, match the task, stack, artifacts and discovered constraints against project triggers in `AGENTS.md` and available skill descriptions. Prefer the most specific applicable project skill, then global skills. Load the smallest complementary set and follow it. Reconsider when the task changes domain, including non-code work inside code repos. Respect explicit skill requests and invocation restrictions.

For an uncovered need, run `python3 -I <towa-mode-dir>/scripts/catalog.py <domain> [specialty]` with concise skill terms. It searches `~/.tflow/library.json` and returns up to five names and descriptions. Skip if unavailable. Catalog entries are candidates. Outside approved setup, offer a relevant project-local install only if worthwhile. Otherwise use a direct approach and disclose material limits. Keep workflow decisions here and technical details in the specialist.

## Keep conversation simple

Ask only for consequential unknowns without a safe default. Use `grilling` for linked design decisions or an explicit interview. Reuse settled answers. Flag hidden costs with a recommendation before acting. Surface the result, evidence, significant assumptions and blockers. Keep internal skill choices and intermediate research out of routine replies unless the harness requires disclosure.
