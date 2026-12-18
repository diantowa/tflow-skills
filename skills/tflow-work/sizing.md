# Sizing

## Fits or split

Pick **split** if any of these is true. Otherwise pick **fits**.

| Signal | Why it breaks one session |
|---|---|
| More than one concern (for example a schema change, an API and a UI) | Each concern pulls its own files into context |
| Changes more than ~10 files, or ~400 changed lines | Reading and verifying that much fills the budget |
| An open design choice remains after intake | Deciding mid-build wastes context on dead paths |
| The path is unknown: you cannot name the files to change yet | Exploring is a session of its own |
| Needs a migration plus the code that uses it | Two deploy steps, two risk gates |

Exploring an unknown path is its own ticket: "Find where X lives and write the plan", which ends in a handoff. Run it like `/tflow-how`: a read-only subagent explores, and only its summary enters the session.

## Ticket format

```markdown
- [ ] **<title>**
  - Problem: <one line>
  - Done when: <checkable result>
  - Touches: <files or areas, best guess>
  - Blocked by: <ticket titles, or none>
  - Risk: <1 | 2 | 3>
```

Order tickets so each one leaves the project working. Prefer a thin end-to-end slice first over one layer at a time.

## Change risk tier

Same 1/2/3 scale as environments. The highest matching row wins.

| Tier | Change touches |
|---|---|
| 3 | auth or permissions, money or billing, secrets, destructive schema migration, prod config, deleting data, more than ~400 changed lines |
| 2 | public or shared interfaces, dependencies or lockfiles, CI, non-destructive migration |
| 1 | everything else |

An environment of tier 3 (prod) makes the change tier 3, whatever the code.
