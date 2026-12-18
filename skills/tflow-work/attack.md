# Attack pass

Adapted from pstack's `interrogate`, cut to one reviewer. Runs only for **tier 3** changes, before the gate asks for a yes.

Give a fresh subagent (or, without one, yourself reading as a stranger) the task's one-line intent, "done when", the diff, and this brief, as written:

> Break this change. Prove each finding with a run against the real code: a failing test, a repro script, or command output that shows the wrong behavior. A finding without a run is not a finding. Look first at what tier 3 guards: auth and permissions, money, data loss, secrets, prod config. Report findings only; do not fix.

Then:

1. Rerun each finding's command yourself. Keep it only if the output shows the failure and the failure breaks the intent. Merge findings that share a root cause.
2. Fix the kept findings that are in scope, and verify again.
3. Show the user the findings, what was fixed, and what is left open, together with the tier-3 gate.
