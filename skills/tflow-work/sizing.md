# Sizing

## Fits or split

First do a focused lookup if the path is unclear. Prefer **fits** when a single outcome can be implemented, reviewed and proven together in the available context. A consistent rename across four files or a small UI and API change with one end-to-end check can fit.

**Split** when there are independent deliverables or decisions, separate release or rollback boundaries, checks that must pass before dependent work, or too much context to review reliably. Separate a staged migration from its rollout, or editing a video from publishing it. A high risk rating alone calls for the appropriate gate.

Estimate by the actual builder and task. File and line counts are prompts to reassess cost. They never force tickets by themselves. Use a known model tier from `~/.tflow/agents.json` to tailor delegated instructions. For an unlisted model use observed capabilities, current context and explicit acceptance checks. Keep unresolved design decisions with the coordinator.

## Work file

A split writes one file, `<notes>/work/<slug>.md`, in three parts. Each part controls the next: the spec may not add what the PRD leaves out, and a ticket may not add what the spec leaves out.

```markdown
# <title>

## PRD
- Problem: <who hurts, and how>
- Users: <who uses this>
- Goals: <what changes for them>
- Non-goals: <what this will not do>
- Success: <how we will know it worked>

## Spec
<the design: data, interfaces, flows, decisions made and why. Short.>

## Tickets
<tickets, in the format below>
```

Keep each section proportional to the work. Link existing decisions instead of repeating them.

## Ticket format

```markdown
- [ ] **<title>**
  - Problem: <one line>
  - Done when: <checkable result>
  - Touches: <files or areas, best guess>
  - Blocked by: <ticket titles, or none>
  - Risk: <1 | 2 | 3>
```

A ticket for a cheap tier also gets, so no design choice is left to the worker:

```markdown
  - Steps: <numbered, one action each>
  - Files: <exact paths>
  - Verify: <the exact command and the output that means it passed>
```

If you cannot write the steps without deciding something, the ticket is for a strong tier.

Order tickets so each one leaves the project working. Prefer a thin end-to-end slice first over one layer at a time.

## Change risk tier

Same 1/2/3 scale as environments. The highest matching row wins.

| Tier | Change touches |
|---|---|
| 3 | auth or permissions, money or billing, secrets, destructive schema migration, prod config, deleting data, more than ~400 changed lines, publishing or sending a deliverable, overwriting the only copy of source media |
| 2 | public or shared interfaces, dependencies or lockfiles, CI, non-destructive migration |
| 1 | everything else |

Take the maximum across change and environment. Treat unknown deployment targets as tier 3. Never lower the original risk by splitting the change into smaller tickets.
