# Attack pass

Adapted from pstack's `interrogate`, cut to one reviewer. Runs only for **tier 3** changes, before the gate asks for a yes.

Give an authorized independent reviewer (or yourself on a separate pass) the task's one-line intent, "done when", the diff, and this brief, as written:

> Break this change. Check the real change with a failing test, isolated reproduction or inspection of the actual deliverable. Separate demonstrated failures from plausible risks. Never trigger live effects to prove a risk. Look first at what tier 3 guards: auth and permissions, money, data loss, secrets, prod config. Report findings only; do not fix.

Then:

1. Recheck each finding safely against the current state. Keep it only if the output shows the failure and the failure breaks the intent. Merge findings that share a root cause.
2. Fix the kept findings that are in scope, and verify again.
3. Show the user the findings, what was fixed, and what is left open, together with the tier-3 gate.
