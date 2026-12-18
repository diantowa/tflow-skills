# Sizing

## Fits or split

Pick **split** if any of these is true. Otherwise pick **fits**.

| Signal | Why it breaks one context |
|---|---|
| More than one concern (for example a schema change, an API and a UI) | Each concern pulls its own files into context |
| Changes more than the file or line limit for the model's tier (below) | Reading and verifying that much fills the budget |
| An open design choice remains after intake | Deciding mid-build wastes context on dead paths |
| The path is unknown: you cannot name the files to change yet | Exploring needs a context of its own |
| Needs a migration plus the code that uses it | Two deploy steps, two risk gates |

### Limits by model tier

| Tier | Files | Changed lines |
|---|---|---|
| strong | ~10 | ~400 |
| cheap | ~3 | ~150 |

The tier is the one in `~/.tflow/agents.json` for the model that will build the ticket. A model not listed there counts as cheap.

Exploring an unknown path is its own ticket: "Find where X lives and write the plan", which ends in a handoff. Run it like `/tflow-how`: a read-only subagent explores, and only its summary enters the session.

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

For a strong tier, the PRD can be three lines. For a cheap tier, write it in full: a weaker model holds on to written goals and non-goals better than to a conversation.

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
| 3 | auth or permissions, money or billing, secrets, destructive schema migration, prod config, deleting data, more than ~400 changed lines |
| 2 | public or shared interfaces, dependencies or lockfiles, CI, non-destructive migration |
| 1 | everything else |

An environment of tier 3 (prod) makes the change tier 3, whatever the code.
