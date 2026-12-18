# Cleanup pass

Adapted from pstack's `/deslop` and `/no-comments`. Runs on **your diff only**, before the gate. Comments outside the diff belong to the team: report the misleading ones, never mass-delete them.

## Who runs it

A reviewer that did not write the change. The author agent defends its own comments.

- A subagent is available: give it the diff and this file, and ask for a report only.
- No subagent: re-read the diff as a stranger, comments hidden in your head first: does the code alone say what happens?

## AI slop in code

Remove what the task did not need:

- try/catch, guards or fallbacks for states that cannot happen;
- abstractions with one caller: wrappers, helpers, options nobody passes;
- dead code, unused imports, debug logging;
- defensive copies, casts and checks the types already rule out;
- changes outside the task: reformatting, renames, drive-by edits.

## Comments: keep only these

1. Legal or license headers.
2. Behavior forced by something we cannot change: a vendor, platform, protocol or dependency. Link the issue or doc if there is one.
3. Doc comments that define a public API contract.
4. Tool directives the tooling needs, such as formatter or type-checker pragmas, when the rule they silence is style-only.

Not sure a comment fits the list: delete it.

## Everything else

| Comment in the diff | Do |
|---|---|
| Narrates what the code does | Delete |
| Commented-out code | Delete (git keeps it) |
| Explains a surprise in **our** code | Delete, and fix the code so the surprise is gone: rename, extract, add a type. If that is out of scope, report it open |
| A workaround note ("hack", "fine for now", "temporary") | Fix the root cause in scope, or report it open. Never polish it into a shorter excuse |
| A constraint ("do not remove", "must stay in this order") | Offer to enforce it with a type, test or lint, then delete the comment. Without a yes, keep it and report it |
| A lint or type suppression | Look up the rule. If it guards correctness or safety, remove the suppression and fix the code |

Report: deletions, code fixes made, constraints offered, and anything left open.

## Sweep mode: comments in existing code

For when the user asks to clean comments out of code this task did not write ("bersihin komentar", "no-comment di modul X"). It is its own task through `tflow-work`, never mixed into another change.

- **Comments only.** No code change rides along, not even a rename the table above asks for. Slop in the code itself is a normal refactor task. Behavior-changing fixes go in the report as follow-up tickets.
- **Same rules.** Keep the four kinds above. Delete narration and commented-out code. Workarounds, surprises and constraints are **reported, not deleted**: they point at something real in code the team owns.
- **Size per module.** Each module or folder is one ticket, sized as **cheap** in [sizing.md](sizing.md). Tickets don't touch each other's files, so two or more can go to `/tflow-swarm`.
- **Proof, both needed:**
  1. `python3 <this skill folder>/scripts/comment_only.py <base>`, run from the project root, exits 0: every changed line is a comment, a blank, or a trailing comment cut off unchanged code. It prints anything else; docstrings and unknown file types land there for a person to judge.
  2. The Verify commands in `AGENTS.md` still pass (build, tests).
- **Risk tier 1**, since behavior cannot change once proof 1 passes. A file the team marks as owned by others (CODEOWNERS, vendored code) is skipped and reported.

Report per module: comments deleted, comments kept and why, and the reported list (workarounds, surprises, constraints) as candidate tickets.
