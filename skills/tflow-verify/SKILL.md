---
name: tflow-verify
description: Build a project-local verify skill that drives the real app the way a user does and captures evidence. Use when a project has no scripted way to prove behavior, or when /tflow-setup or /tflow-work reports "no way to verify".
disable-model-invocation: true
---

# tflow-verify

Adapted from pstack's `create-verification-skill`. "Tests pass" proves the code; this proves the app: launch it, use a feature the way a user would, and keep evidence.

Output: a skill `verify-<app>/` inside the project (`.agents/skills/` and `.claude/skills/` link to one copy). In private mode it lives in the companion and is linked in, per the private-mode rules of `/tflow-setup`.

## 1. Interview the repo, not the user

Answer from the code, the scripts, CI and the environment table in `AGENTS.md`. Ask only what you cannot observe.

- **Surface:** what a user touches: web UI, CLI or TUI, API, desktop, mobile, library. Pick the primary one, note the rest.
- **Run:** how the app starts, and **where** (local, remote host by ssh alias, CI only), from the environment table. Ports, env var *names*, seed data, login.
- **Drive:** existing harnesses first: Playwright or Cypress specs, API tests, curl-able routes, expect or PTY scripts. Only then a generic recipe: a browser tool for web, a PTY or tmux for CLIs, HTTP for APIs.
- **Observe:** what evidence exists: screenshots, terminal transcripts, response bodies, logs, exit codes, DB rows.
- **Isolate:** can a second instance run beside the user's (own port, data dir, profile)? If not, the skill must refuse to drive a shared instance.

If the app does not start as it is, fix that or report exactly why before writing anything. A skill written against a broken base teaches wrong steps.

Never write secrets, IPs or connection strings into the skill: env var names and ssh aliases only.

## 2. Write `verify-<app>/SKILL.md`

Frontmatter: `name: verify-<app>` and a description naming the app, the surface and when to use it. Then these sections, each with real commands and selectors from this repo, not examples:

- **Launch:** the command that starts the app from empty data (migrations, seed), and the sign that it is ready to use, not just running.
- **Doctor:** one read-only check: is it up, the right build, a port we own, login valid. Run it first whenever anything looks off.
- **Drive:** the recipe, with stable handles (labels, data attributes, routes, prompt strings) over coordinates.
- **Evidence:** what to capture and where it is saved. Use the real user path, never test-only endpoints. Capture the action and the resulting state, and check side effects (files, rows, requests).
- **Cleanup:** stop only what this run started, never by process name. Evidence survives cleanup.
- **Helpers:** any script it ships is executable and its call is shown in the body.

## 3. Seed the feature map

Write `verify-<app>/features/<feature>.md` for the top 3 to 5 user-facing features, found from routes, commands, menus or docs. Each file: how to reach it, one happy-path drive, what proves it worked.

## 4. Prove it once

Run the new skill end to end: launch, doctor, drive one mapped feature, capture evidence, clean up. Confirm the evidence still exists after cleanup. Fix the skill until this passes. Hand over only a skill that has worked once.

## 5. Wire it in

Point the **Verify** section of `AGENTS.md` at `verify-<app>`, and keep the plain build and test commands there too. Report what was proven, the evidence path, and the features still unmapped.
