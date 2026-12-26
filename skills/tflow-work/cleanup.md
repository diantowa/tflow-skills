# Cleanup pass

Adapted from pstack's `/deslop` and `/no-comments`. Runs on **your diff only**, before the gate. Comments outside the diff belong to the team: report the misleading ones, never mass-delete them.

## Who runs it

For a focused change, re-read the diff with comments hidden. Does the code alone say what happens? For broad or risky changes, reuse an independent reviewer when available. Give them the diff and this file for a report only.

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
4. Tool directives, including build tags, encoding declarations, shebangs, formatter controls and type-checker pragmas.

If the effect of removing a comment is unclear, keep it and flag the uncertainty.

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
- **Scope.** Apply [sizing.md](sizing.md) and the normal risk gates. Split large sweeps by independent module. Skip and report vendored files and files owned by other teams. Keep directives and suppressions untouched.
- **Check the actual diff.** Use an isolated change with a known Git base. Run `python3 <this skill folder>/scripts/comment_only.py <base>` from the project root. It compares tracked files in the working tree against that base. Check status separately for new files and make sure the staged changes match what you reviewed before committing.
- **Review and verify.** Exit 0 means the changes look like ordinary comments. Inspect the diff for directives, data embedded in strings, and language-specific behavior the scanner might miss. On a nonzero exit, inspect the flagged files and leave ambiguous edits out. Use a language-aware check for unsupported formats. Run the project's Verify commands against the final change. A passing scan alone never lowers risk.

Report per module: comments deleted, comments kept and why, and the reported list (workarounds, surprises, constraints) as candidate tickets.
