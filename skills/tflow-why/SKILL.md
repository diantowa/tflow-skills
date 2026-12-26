---
name: tflow-why
description: Recover the historical reason for a design, constraint or regression from project records. Use when the user asks why a decision was made or its rationale affects the proposed work.
---

# tflow-why

Distinguish the question first. For a current failure, inspect the failing path and reproduce safely. For “why change it?”, compare evidence, benefits, costs and the option to leave it alone. Neither requires a history search by default.

For historical intent, reuse any evidence already gathered. Follow the most relevant sources and stop when the reason is clear.

1. Read a linked decision, project note, ADR or the relevant handoff. For code, locate the introducing change with `git log -L`, `git log -S` or `git blame`, then inspect it with `git show` when history exists.
2. Check related issues, PRs and review discussion if available and needed.
3. If records are silent, say so. Ask only when a missing decision affects the next action and guessing is costly.

Give the reason with its source. Separate verified behavior, recorded intent and inference. Mention a changed constraint if it affects the decision. For internal use, pass the finding on without a separate report.
