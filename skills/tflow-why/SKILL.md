---
name: tflow-why
description: Find the reason behind a piece of code, a decision or a statement, from the record instead of guessing. Use for "why is X like this", "why did we pick Y", regressions, and before changing or arguing with something whose reason is unknown.
---

# tflow-why

Answers "why?" from the record, not from the code's shape and not from comments.

## Where the reason lives

Search in this order, and stop when the reason is clear:

1. The commits that introduced the target and changed it later: `git log -L <start>,<end>:<file>`, `git log -S <symbol>`, `git blame`, then `git show` on the hits.
2. The PRs and issues those commits link to (`gh pr view`, `gh issue view`, or the tracker named in `AGENTS.md`), including review discussion.
3. Project notes: `CONTEXT.md`, ADRs, `<notes>/work/`, `<notes>/handoff/`.
4. The person: if the record is silent and the reason changes what you do next, ask one question. Say what you already found.

For a statement the user made, not code, skip to step 3 and then 4: check the notes, then ask why, briefly, before you agree or argue.

## Answer

- Lead with the reason in one or two lines.
- Tag every claim:
  - **[record]** with its source: commit hash, PR number, file and line;
  - **[inferred]** for your own reading, with what it rests on.
- Say what the record does not answer. Never fill that gap with a plausible story.
- If the reason no longer holds (the constraint is gone, the vendor bug is fixed), say so; that is what makes a change safe.
