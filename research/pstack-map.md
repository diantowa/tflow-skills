# pstack → tflow

Source: `cursor/plugins` repo, `pstack/skills/*/SKILL.md` and `pstack/skills/poteto-mode/` (router, principles, playbooks), read 2026-12-18.

| pstack | tflow | Decision and reason |
|---|---|---|
| how | `/tflow-how` | Taken. A fixed brief makes answers consistent in process and shape. Auto-invocable on "how does X work" about the project. |
| why | `/tflow-why` | Taken. Reasons come from the record (commits, PRs, notes), never from comments. Auto-invocable; routed from `/tflow-work` bug intake. |
| teach | `/tflow-teach` | Taken. Stacks how + why for the user's own understanding. |
| figure-it-out, show-me-your-work | `/tflow-work` split + handoff | Covered by tickets and the handoff's Open list. |
| architect | `/tflow-work` intake grilling | Covered: open design choices are settled before sizing. |
| tdd | composed | Called from `/tflow-work` step 6 when installed. |
| typescript-best-practices | per-project stack skill | Proposed by `/tflow-setup` step 6 for TS repos; never global. |
| no-comments, deslop | `tflow-work/cleanup.md` | Taken, cut down: one pass on our diff only. |
| create-verification-skill | `/tflow-verify` | Taken. Generates `verify-<app>` per project, proven once end to end. |
| blast-radius | `/tflow-work` pre-flight | Taken as a step: list every caller of what changes; raises the risk tier. |
| interrogate | `tflow-work/attack.md` | Taken, cut to one reviewer, tier 3 only. Kept the core: a finding needs a run. |
| benchmark-checklist | principle "Explain the number" | Taken as a one-line principle; a full checklist only if perf work becomes common. |
| arena | — | Not taken: N parallel candidates cost N sessions and break one-task-per-session. |
| swarm | — | Not taken: parallel fan-out conflicts with the session budget. Revisit for large read-only sweeps. |
| thermo-nuclear-code-quality-review | — | Not taken: Claude-port extra, not in the Cursor pstack; overlaps cleanup + attack. |
| poteto-mode (router) | `/tflow-work` | The pattern taken: route by playbook, principles fire only on their trigger. |
