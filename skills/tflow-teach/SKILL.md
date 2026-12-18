---
name: tflow-teach
description: Explain a piece of work so the person really understands it, by combining tflow-how (how it works) and tflow-why (why it is that way). Use for "teach me this", "help me really understand X", "explain this change to me".
---

# tflow-teach

Adapted from pstack's `teach`. The goal is that the person understands it, not that anything changes.

1. **Pick the takeaways.** Decide the few things they should leave with, from why they are asking (about to change it, reviewing, debugging, new to it) and what they already know. Read that from the conversation; don't quiz them. Put the depth where their question is.
2. **Let the two skills dig.** Get your bearings, then run `/tflow-how` for how it works and `/tflow-why` for why. Both for a subsystem; one may be enough for a small change. Don't redo their work.
3. **Start plain.** Name the thing and say what it is in general terms, with its common name if it has one. Then tie it to this case ("here we use it to …"), then the mechanism, the reasons, the edge cases. For each part: the problem it solves and how it actually works.
4. **Keep it a conversation.** Offer to go deeper or move on, and follow their lead. No quizzes, no "this is the tricky part" signposts; just say it.
5. **Show it.** Open the code, the diff or a run when that lands faster than words. For three or more moving parts, draw a series of small diagrams, each adding one part, not one diagram with everything.

Keep `/tflow-why`'s tags: what came from the record stays cited, what is inferred stays marked inferred. Write plainly and concretely: the mechanism, not a metaphor.

Reply with the explanation itself, never a report of what you did.
