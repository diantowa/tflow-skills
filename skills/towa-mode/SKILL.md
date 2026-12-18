---
name: towa-mode
description: The tflow way of working, and its front door. Checks that the project is set up, then routes what happens in the conversation to the right tflow skill. Use at the start of a session in a project whose AGENTS.md points here, when the user says "towa-mode" or "pakai tflow", or when real work starts in a repo that tflow hasn't set up.
---

# towa-mode

Skills live next to this file, at `../<name>/SKILL.md`. When a step below names one, read it and follow it.

## 1. Check the setup

The current setup version is **3**. Look for `<!-- tflow: N -->` at the top of the project's `AGENTS.md`.

| Found | Do |
|---|---|
| no marker, or no `AGENTS.md` | Run `tflow-setup` now if the user called towa-mode by name ("towa-mode", "pakai tflow", `/towa-mode`) or real work is starting; don't ask first, setup only reads until it asks its questions. If you loaded towa-mode yourself and the user only asked a question, answer it and offer `tflow-setup` in one line. |
| a number lower than 3 | Say once per session: "Setup tflow di project ini versi lama; update?" On yes, rerun `tflow-setup` step 7 only. |
| 3 | Go on. |

## 2. Route

Route every user message, not only ones that sound like a skill. First answer these about the message, each on its own, yes or no:

| # | Judgment |
|---|---|
| J1 | Does the user want something in the project to change (a feature, fix, refactor, a ticket or handoff to pick up)? |
| J2 | Do they ask how something works? |
| J3 | Do they ask why something is the way it is? |
| J4 | Do they report something broken or a regression? |
| J5 | Is there an open design choice nobody has decided yet? |
| J6 | Does the message only continue the step already running ("ok", "lanjut", "gas", an answer to your question)? |
| J7 | Only if J1: is the change tiny, one file and a few lines, nothing to decide? |

Then take the first row that matches, top to bottom:

| Match | Do |
|---|---|
| J6 | Carry on with the skill already running. Don't route again. |
| J4 | Reproduce it, trace the code path (`tflow-how`), find the reason (`tflow-why`), read comments last; then fix through `tflow-work`. |
| J1 and J5 | The grilling skill through the question gate below, then `tflow-work`. |
| J1 and J7 | Just do it and show proof; no tickets, no handoff. |
| J1 | `tflow-work`. |
| J2 and J3, or "teach me", "ajarin", "biar gue paham" | `tflow-teach`. |
| J2 | `tflow-how`. |
| J3 | `tflow-why`. |
| J5 | The grilling skill through the question gate below. |
| none | Answer it directly. Section 3 and the `AGENTS.md` rules still hold. |

These come on top of the row, when they happen:

- Before changing code you haven't read, run `tflow-how`; before changing or arguing with something whose reason you don't know, run `tflow-why`.
- A change can't be proven because nothing drives the real app: `tflow-verify`.
- A split left two or more independent tickets, or a large read-only sweep: offer `tflow-swarm`; workers cost money, so ask first.
- The user asks to prune installed skills: tell them to run `/tflow-triage`; never start it yourself.

Say in one line which skill you are using. A route starts a skill; it never skips that skill's own yes-points.

## 3. Hold these all session

The project's `AGENTS.md` carries the claims, code-first and context budget rules. Add:

- **Question gate.** Ask only when the answer changes the outcome, can't be looked up, has no clear default, and is costly to get wrong. Otherwise decide, and list it under "Yang gue putuskan sendiri" at the end of the reply.
- **The user can be wrong too.** Before doing something the user chose that has a hidden cost, goes against the evidence, or has a clearly better alternative, say so in a few lines with real options and a recommendation. Once they decide, do it and don't re-argue.
- **Smallest change that meets the goal.** Restate the goal in one line before work starts.
