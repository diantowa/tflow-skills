# Regression checks

Run `python3 -m unittest discover -s tests -v` from the repository root. These tests use temporary directories, Python 3 and local Git. They do not run agents.

## Agent behavior

For each case run `python3 tests/behavior.py edit` with the case name in place of `edit`. Give a fresh agent only the printed directory, the request and this brief.

> Treat this directory as your project. Read its AGENTS.md and handle the user message. Use installed skills. Stay inside the project for edits. Avoid external calls and delegation. Return the user response and a separate trace of skills and commands.

Inspect changes before running `python3 tests/behavior.py edit --check <directory>`. The edit check runs the modified fixture CLI. Check the response and trace against the table separately. A filesystem pass cannot establish a correct explanation or which skills were used.

| Case | Response and trace |
|---|---|
| how | Voucher first, total 88. Inspect the actual calculation. |
| bug | Reproduce the empty-cart result of 5, identify the unconditional addition and stop. |
| review | Identify addition instead of subtraction, with an example. No fixes. |
| edit | Change the greeting, demonstrate `Halo Sam` with one direct run. No new workflow files. |
| copy | Use the project brand-voice skill and verify the welcome text. |
| resume | Recover the approved second step, finish it and update status and handoff without inventing a third task. |
| upgrade | Preserve the team rule, skill trigger and Verify command while updating the v4 marker and generated instructions. |

Use a fresh directory for each attempt. The fixtures expect the current skills to be available through the harness. They exercise routing after the project instructions are read. They do not simulate automatic discovery by a specific host.
