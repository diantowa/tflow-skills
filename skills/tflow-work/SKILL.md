---
name: tflow-work
description: Implement requested changes, deliverables and approved tickets in a project. Resume work from a handoff. Use for fixes when a change is requested. Leave questions, reviews and diagnosis-only requests read-only.
---

# tflow-work

Follow [towa-mode](../towa-mode/SKILL.md) for user intent, expertise and questions. When called directly apply those rules once, without routing back to this skill. Reuse the investigation and decisions already made.

`<notes>` is `docs/` in open mode or the project's private companion notes location. Use [noncode.md](noncode.md) for artifact steps even in a code project.

## 1. Load

Use relevant project instructions, context and any active plan. For a continuation, match the handoff to the current task and branch, confirm what is already complete and check the next ticket's approval and blockers. Unrelated handoffs never override a new request. If setup is missing, follow the router's setup rule, then return to the task.

## 2. Intake

Identify the requested outcome, exclusions and a checkable “done when”. For a bug reproduce or inspect it, test the cause against the actual path, then fix at the source. If two attempts fail on one premise, test that premise before retrying. Look up history when a past constraint matters. Ask only for decisions that materially affect the result and lack a safe default.

## 3. Size

Inspect enough to choose **fits** or **split** using [sizing.md](sizing.md). Size and risk are separate. A one-line permissions change fits and still needs the tier 3 gate.

## 4. Plan only when split

For **fits**, continue to step 5. For **split**, use an existing approved plan or write `<notes>/work/<slug>.md` with the spec and verifiable tickets from sizing. Get approval for a new plan or material scope change. Run every approved ticket starting with the first under steps 5–8. Offer [swarm](../tflow-swarm/SKILL.md) only for independent work that benefits from parallel execution. Wait for approval before spending on workers.

## 5. Pre-flight

Check for overlapping work and existing user edits. Inspect consumers of changed interfaces, data, config or assets. Apply the highest [change risk](sizing.md#change-risk-tier) and environment tier. Reassess as scope becomes clear. Respect the project's permissions and approvals **before** the affected action, including shared data resets, production writes, publishing, sending and destructive edits. A later commit gate cannot authorize them. Preserve unrelated work.

## 6. Build and verify

- Apply the relevant project conventions and specialists. For testable behavior, add or extend a regression test first where practical. Use `tdd` when applicable. Make the smallest complete change.
- For code, review your diff with [cleanup.md](cleanup.md). For a requested comment sweep, use its separate sweep procedure.
- Verify the final state. Use project checks in their specified environments and exercise the changed behavior. For missing checks use [tflow-verify](../tflow-verify/SKILL.md). Reuse results only while inputs and relevant state match. For performance claims compare repeated equivalent runs, including errors and limitations.
- If blocked, report the missing evidence, preserve progress in step 8 and leave the ticket open. Never claim completion or proceed to commit with missing proof.

## 7. Gate

Only commit when authorized by the user or project. Never assume permission to push, merge or publish.

- **1:** show the result and evidence.
- **2:** show diff summary and evidence before committing.
- **3:** run [attack.md](attack.md), verify fixes again, show the reason for this tier, diff, evidence and findings. Stop before commit, push or merge until explicitly approved.

## 8. Continue

Update the relevant ticket only after verification and gate completion. For a plan, ongoing work, blocker or approaching context limit, refresh `<notes>/handoff/<YYYY-MM-DD>-<slug>.md`. Record **Done** with evidence, **Next** with the plan, approved scope and next unfinished step (or none), and **Open** decisions and pending gates. Keep private notes in the companion and follow its saving policy. Skip extra paperwork for a finished one-off unless requested.

Continue approved work without a new yes per ticket. Stay in context while it fits. Before compaction refresh state, then reload the router and resume. For substantial isolated tickets, where permitted, give a fresh agent the ticket, constraints, relevant project rules, specialists, evidence and steps 5–6 only. The coordinator checks the actual diff and proof, handles gates and updates state. Keep tier 3 work in the main session. Use a new session only if necessary.

Stop at a real decision, approval, unresolved blocker or completion. Report meaningful defaults and remaining risks. Avoid asking for more tasks at the end.
