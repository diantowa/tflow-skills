---
name: tflow-how
description: Trace how a project feature or artifact works, where it lives or what uses it. Use for project walkthroughs and focused investigation.
---

# tflow-how

Start with the narrowest evidence that answers the question. Reuse relevant findings from the current revision.

- One symbol, file or artifact in view: inspect it directly.
- Several connected parts: follow the actual path from entry point through transformations to the visible result. Check callers when reasoning about impact.
- Broad independent exploration that would crowd out the task: if permitted, delegate a bounded read-only question to a fresh subagent with the scope, constraints and evidence needed. Otherwise explore locally.

Run a safe representative example when it resolves uncertainty. For non-code, open the document, cut, design or export. Compare any notes or comments you rely on against the actual behavior. Cite the source or observation, distinguish inference and identify meaningful gaps.

For an internal step, pass the result to the next step without a separate walkthrough. For a user question, answer directly at the requested depth. Use `tflow-why` only when historical rationale matters.
