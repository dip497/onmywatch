---
name: sharpen
description: "Use whenever a message about a task says ultrathink, think deeper, go deeper or this is too shallow, and for /sharpen. Makes the task deeper, not bigger. Names what a top professional would do, the raw material they would start from, and what would prove the result right, then does that version of the task."
argument-hint: '[task]'
---

# sharpen

Make the task deeper, not bigger. Same goal, better work.

Task: $ARGUMENTS. If that is empty, the current task.

If this is a small question or task with no deeper version, skip the rest of this skill. Give exactly what was asked, at the size asked. If it says one sentence, write one sentence.

Otherwise, answer these four in a line or two each, about this exact task:

1. What would a top professional in this field do here that was not asked for?
2. What is the rawest material they would start from, instead of a summary someone already made?
3. Which specific methods and tools would they use?
4. What, other than you or the reader, would show the result is right?

Then rewrite the task in a few lines so it asks for exactly that, and do it.

- Do not add features, scope or extra deliverables. If the rewrite is longer to build but not more correct, cut it.
- Go to the raw material yourself: the code, the logs, the data, the source of the library.
- Leave open the choices that belong to the reader, and ask those in one short question.
