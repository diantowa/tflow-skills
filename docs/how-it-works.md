# How tflow works

Describe the outcome in your own words. The agent chooses the steps and specialists. You can still name a skill when you want it.

## From message to result

The project's `AGENTS.md` loads [towa-mode](../skills/towa-mode/SKILL.md) at session start and after compaction. The agent applies those instructions on each turn and reads only the skills that help with the current task. This depends on the harness loading the project instructions and exposing the skills.

| You say | Expected behavior |
|---|---|
| “Voucher dipotong sebelum pajak?” | Trace the calculation and answer with an example. |
| “Kenapa dulu kita pilih ini?” | Find the historical decision. Distinguish a recorded reason from a guess. |
| “Gue masih belum ngerti” | Teach from the existing findings using a different example. |
| “Login lambat, cek dulu” | Diagnose without editing. |
| “Perbaiki login dan buktiin lebih cepat” | Measure the baseline, diagnose, fix, repeat the measurement and apply the authentication risk gate. |
| “Review dulu” | Report findings and impact. Leave files alone. |
| “Rapihin dashboard di mobile” | Match project conventions and relevant design skills. Inspect the result. |
| “Bikin versi pendek video ini” | Preserve the source, edit a copy and play the export, even inside a code repo. |
| “Buktiin” | Show relevant evidence or exercise the actual behavior. Leave verification infrastructure unchanged. |
| “Lanjut” | Resume the active step or recover the next approved ticket from the relevant handoff. |

A message can request several outcomes. Explicit limits apply throughout. The router consults project skill triggers and global descriptions before searching for missing expertise in the optional local catalog. A specialist supplies domain knowledge. The coordinator retains responsibility for scope, evidence and approvals. Global cleanup with `/tflow-triage` stays user-invoked.

## Setup and upgrades

[Setup](../skills/tflow-setup/SKILL.md) reads the project, infers the environment and asks only for important missing choices. The requested deliverable helps resolve mixed projects. Setup records project skills, verification steps and the router pointer. Private projects use a companion. One-off questions and reviews need no onboarding.

Version 5 shortens the generated rules for evidence and continuity. Existing projects can upgrade in place. For v4, preserve local conventions, custom skills and verification commands. Review the diff before allowing changes to a tracked team file. Updating the skill pack alone does not rewrite any project.

## How much process to use

For a small, obvious tier 1 change, inspect dependencies, edit and check the result directly. For larger or sensitive work, [tflow-work](../skills/tflow-work/SKILL.md) sizes by what can be reviewed and verified together. A multi-file rename can fit. Independent releases can require separate tickets. Model tier informs the detail in delegated instructions.

Risk determines approval even when the edit is small. Production writes and other consequential actions require permission before execution. A tier 3 change requires an attack pass and approval before commit, push or merge. Parallel swarm work is opt-in.

After a change, verify the final state. Reuse suitable checks or try a direct run. [Reusable verification](../skills/tflow-verify/reusable.md) is for requested or approved automation. Open the artifact itself for non-code work. Report any gap in evidence.

## What persists

| Location | Purpose |
|---|---|
| `AGENTS.md`, `CLAUDE.md`, `CONTEXT.md` | Project rules, pointer and domain context |
| `<notes>/work/<slug>.md` | Approved plan and ticket status for split work |
| `<notes>/handoff/<date>-<slug>.md` | Evidence, next step, authorization and blockers for continuing work |
| `<notes>/swarm/<run>/` | Worker prompts and results |
| `~/.tflow/agents.json` | Machine roster and worker history |
| `~/.tflow/library.json` | Optional catalog of skill descriptions and sources |

Notes live under `docs/` in open mode or in the private companion. Finished one-off tasks need no extra handoff. See [regression checks](../tests/README.md) for isolated examples.
