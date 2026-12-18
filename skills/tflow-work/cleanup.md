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
