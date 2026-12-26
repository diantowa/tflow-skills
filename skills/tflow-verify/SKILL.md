---
name: tflow-verify
description: Prove behavior or inspect a deliverable using existing evidence and direct checks. Also handles explicit requests to build reusable verification.
---

# tflow-verify

1. Identify the exact claim, target and expected result. “Buktiin” refers to the preceding work. If asked for a change too, verify after the change. For a comparison, capture equivalent before and after runs.
2. Reuse valid evidence for the same inputs, state and revision unless a fresh run was requested. Otherwise use the project's Verify steps or existing local verification skill. If those miss the behavior, exercise the real CLI, UI, API or library directly, or open the actual export, document or design.
3. Respect environment permissions. Isolate data and instances. Avoid shared mutations, redact secrets and clean up only resources this check created. If blocked, report what is unproven and why.
4. Show the observed result and how it was obtained. For one-off proof, stop here. No new skills, project instructions, persistent transcripts or changes to the subject under test.

For recurring or complex checks, offer reusable automation if it will save work. Only when requested or already approved, follow [reusable.md](reusable.md) to build or update it. Apply the usual change and team-file gates.
