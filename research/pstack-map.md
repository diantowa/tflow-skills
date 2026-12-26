# pstack → tflow

Source: `cursor/plugins` repo, `pstack/skills/*/SKILL.md` and `pstack/skills/poteto-mode/` (router, principles, playbooks), read 2026-12-18.

| pstack | tflow | Decision and reason |
|---|---|---|
| how | `/tflow-how` | Taken. Inspect directly or delegate broad exploration. Auto-invocable on "how does X work" about the project. |
| why | `/tflow-why` | Taken. Reasons come from the record (commits, PRs, notes), never from comments. Use when the rationale affects a decision. |
| teach | `/tflow-teach` | Taken. Stacks how + why for the user's own understanding. |
| figure-it-out, show-me-your-work | `/tflow-work` split + handoff | Covered by tickets and the handoff's Open list. |
| architect | `/tflow-work` intake grilling | Covered: open design choices are settled before sizing. |
| tdd | composed | Installed per project by `/tflow-setup`; `/tflow-work` step 6 follows it, and still writes the test first if the install failed. |
| typescript-best-practices | per-project stack skill | Proposed by `/tflow-setup` step 6 for TS repos; never global. |
| no-comments, deslop | `tflow-work/cleanup.md` | Taken, cut down: one pass on our diff plus explicit comment sweeps. |
| create-verification-skill | `/tflow-verify` | Taken. Use existing checks first. Generate a reusable skill on request. |
| blast-radius | `/tflow-work` pre-flight | Taken as a step: list every caller of what changes; raises the risk tier. |
| interrogate | `tflow-work/attack.md` | Taken, cut to one reviewer, tier 3 only. Kept the core: a finding needs a run. |
| benchmark-checklist | `/tflow-work` step 6 | Taken as a one-line principle; a full checklist only if perf work becomes common. |
| arena | — | Not taken yet: N candidates for one task. Possible later through the `/tflow-swarm` roster (same ticket to N workers, main session picks). |
| swarm | /tflow-swarm | Taken. Workers are separate sessions on any installed harness, so they do not spend the main session's budget. Adds a machine roster (`~/.tflow/agents.json`) with model tiers, so cheap models take read-only sweeps and fully specified risk-1 tickets. |
| thermo-nuclear-code-quality-review | — | Not taken: Claude-port extra, not in the Cursor pstack; overlaps cleanup + attack. |
| poteto-mode (router) | `towa-mode` | The pattern taken: route by playbook, principles fire only on their trigger. `/tflow-work` is the work playbook the router starts. |
