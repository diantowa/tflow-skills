---
name: towa-mode
description: The tflow way of working, and its front door. Checks that the project is set up, then routes what happens in the conversation to the right tflow skill. Use at the start of a session in a project whose AGENTS.md points here, when the user says "towa-mode" or "pakai tflow", or when real work starts in a repo that tflow hasn't set up.
---

# towa-mode

Skills live next to this file, at `../<name>/SKILL.md`. When a step below names one, read it and follow it.

## 1. Check the setup

The current setup version is **2**. Look for `<!-- tflow: N -->` at the top of the project's `AGENTS.md`.

| Found | Do |
|---|---|
| no marker, or no `AGENTS.md` | Run `tflow-setup` now if the user called towa-mode by name ("towa-mode", "pakai tflow", `/towa-mode`) or real work is starting; don't ask first, setup only reads until it asks its questions. If you loaded towa-mode yourself and the user only asked a question, answer it and offer `tflow-setup` in one line. |
| a number lower than 2 | Say once per session: "Setup tflow di project ini versi lama; update?" On yes, rerun `tflow-setup` step 7 only. |
| 2 | Go on. |

## 2. Route

Say in one line which skill you are using. A route starts a skill; it never skips that skill's own yes-points.

| When | Use |
|---|---|
| the user asks for a change: a feature, fix or refactor ("tolong…", "bikin…", "benerin…"), or picks up a ticket or handoff | `tflow-work` |
| a tiny, obvious change: one file, a few lines, nothing to decide | just do it and show proof; no tickets, no handoff |
| "how does X work", "gimana X", or before changing code you haven't read | `tflow-how` |
| "why is X like this", a regression, or before changing or arguing with something whose reason you don't know | `tflow-why` |
| "teach me", "ajarin", "biar gue paham" | `tflow-teach` |
| a change can't be proven because nothing drives the real app | `tflow-verify` |
| a split left two or more independent tickets, or a large read-only sweep | offer `tflow-swarm`; workers cost money, so ask first |
| an open design choice | the grilling skill, through the question gate below |
| a bug | reproduce it, trace the code path, read comments last |
| the user asks to prune installed skills | tell them to run `/tflow-triage`; never start it yourself |

## 3. Hold these all session

The project's `AGENTS.md` carries the claims, code-first and session budget rules. Add:

- **Question gate.** Ask only when the answer changes the outcome, can't be looked up, has no clear default, and is costly to get wrong. Otherwise decide, and list it under "Yang gue putuskan sendiri" at the end of the reply.
- **The user can be wrong too.** Before doing something the user chose that has a hidden cost, goes against the evidence, or has a clearly better alternative, say so in a few lines with real options and a recommendation. Once they decide, do it and don't re-argue.
- **Smallest change that meets the goal.** Restate the goal in one line before work starts.
