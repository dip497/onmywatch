---
name: catch-me-up
description: "Catches the reader up on this conversation: what changed since their last message, in plain words, then every decision waiting on them with a recommended pick. Use when they come back and ask 'catch me up', 'where are we', 'what is pending', 'what is left', 'what happened' or 'status'. Read-only."
argument-hint: '[topic]'
---

# catch-me-up

The reader stepped away. They remember their last real message and nothing after it. Give them what changed and what waits on them, so they can decide from this reply alone.

Topic: $ARGUMENTS. If that is empty, the whole conversation.

## 1. Gather

Change nothing in this turn: no edits, no jobs, no posts.

- Start from their last message before this one. Notifications and agent reports are not their messages.
- Collect your own work, what workers reported, and anything they were asked earlier and never answered, however old.
- Check what can have moved since: the branch, the pull request, the run, the worker. A remembered status is not a status. If you cannot check it, say "not checked". If you find something else than was reported, say both, and do not call the earlier report false because you looked in the wrong place.

Something waits on them only when they alone can do it: a choice, an approval, a step that cannot be undone, access you lack. Work you can do yourself is not on their list. Never invent a decision to fill it.

## 2. Reply

When nothing waits on them and little happened, two or three plain sentences are the whole reply. Otherwise:

1. **One sentence:** what waits on them, or that nothing does.
2. **What changed**, under 100 words: one line for each thing they asked for, with what it means for them and its state: done, running, failed or not checked. "Search was slow because an index was missing. Fixed." Not "search review: done". Failures come before successes.
3. **Waiting on you**, numbered. For each: the decision on its own example, lettered options with your pick first and why, and what happens if they do nothing. List every one; never a count in place of the list.
4. **What I do next** without them, in one line, if anything.

Plain words. No commit ids, paths, commands or test counts unless they need one to act. Call things by names they used, not labels you made up.
