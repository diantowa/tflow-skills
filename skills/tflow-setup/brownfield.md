# Brownfield

An existing codebase, often with a team and a style that came before any agent. Learn it before changing it. All three parts are read-only.

1. **Map.**
   - Use mattpocock `domain-modeling` and `codebase-design` if they're installed. Otherwise do the same by hand: modules, entry points, data flow, the domain words the code uses, and the risky spots (no tests, high churn: `git log --format= --name-only | sort | uniq -c | sort -rn | head`).
   - Write `CONTEXT.md`, plus one or two mermaid diagrams in `docs/`.
   - Done when a new agent could find where a given feature lives from `CONTEXT.md` alone.

2. **House style.**
   - Turn detect's `history` (conventional commit ratio) and `comment_density`, plus a read of a few representative files, into rules for `AGENTS.md`. Cover:
     - naming;
     - comment density and tone;
     - error handling;
     - test layout;
     - commit message format.
   - Each rule states what the repo does, e.g. "comments: rare, only the why" when density is low.
   - The agent's own habits give way to the team's. The goal is code that reads as if the team wrote it.

3. **AI-trace report.** List what already looks AI-written:
   - `ai_trailers` in history;
   - comments that narrate the obvious, emoji in code, over-explained docstrings.

   Report counts and a few file paths. Cleanup is never part of setup: it's a team decision, in its own PR, because cosmetic diffs in team code cost reviews and `git blame`.
