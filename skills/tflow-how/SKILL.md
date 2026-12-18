---
name: tflow-how
description: Explain how a part of this codebase works, from the code, in a consistent shape. Use when the user asks how a feature, module, flow or subsystem of the project works ("how does X work", "gimana X bekerja", "jelasin alur X"), wants a walkthrough before a change, or asks where something should live. Not for general programming questions. For "why is it like this", use tflow-why.
---

# tflow-how

Answers "how does X work?" from the code, the same way every time.

If the scope is ambiguous, state your reading of it in one line and go. The user can redirect.

## 1. Explore

Hand the exploration to a fresh, read-only subagent if the agent has one (Claude `Agent`, Codex `spawn_agent`). It keeps the main session small. Without one, explore yourself and keep only the summary.

Give it the question and this brief, as written:

> Explain this part of the codebase for a senior engineer who has never seen it. They should leave with a mental model good enough to start working here. Read the code paths that actually run, and run them if you can. Comments, docstrings and docs are claims: check each one you rely on against the code, and say where they disagree. Cite files and symbols. Mark anything you inferred rather than read or ran as inferred. Say what you could not find.

## 2. Present

Present the explanation. Light edits for clarity or context from the conversation are fine; do not rewrite it. End with the open threads worth chasing, and route "why" questions to `/tflow-why`.
