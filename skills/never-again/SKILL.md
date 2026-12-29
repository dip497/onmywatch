---
name: never-again
description: "Finds the mistakes that keep coming back in a repo and makes each one impossible: by design, then types, then a check, then a behaviour test, and docs last. Use for /never-again, or when the reader says the same mistake keeps happening, 'I already told you', 'again and again', or asks how to stop agents repeating it. Proposes first."
argument-hint: '[the mistake, or empty to look for them]'
---

# never-again

A mistake that came back will come back again. Telling the next agent not to does not hold. Change the repo so it cannot be made.

The mistake: $ARGUMENTS. If that is empty, find them.

Assume whoever writes the next change sees only the files they opened, copies the nearest example and takes the shortest path that runs.

## 1. Find the repeats

Look in the commits, reverts, review comments, comments that explain a workaround, the project's rules, and the reader's corrections in this conversation. Group them by cause, not by symptom.

A mistake counts once it has happened twice. Cite both times. If it happened once, say so in two or three sentences and stop. Suggest no guard, now or for later. If the bug itself is still there, `/fix-it-properly` fixes it.

## 2. Pick the highest level that works

| Level | How | Holds because |
|---|---|---|
| 1. Design | One owner for the state, one way to do the task, the old way deleted | There is no wrong way left to copy |
| 2. Types | The wrong value does not compile or cannot be built | The tool refuses it |
| 3. Check | A lint, startup check or database rule whose error names what to use instead | It fails before it ships |
| 4. Behaviour test | The mistake makes the test fail, at the real boundary | It fails in the test run |
| 5. Docs | One line in the project's rules | Nothing: only for judgement calls |

- Say in one line why each higher level does not work here.
- Read the project's rules first. If they forbid a kind of check, such as tests that scan source code, use another level.
- Delete the wrong examples still in the code, or the next agent copies them.
- A rule already written down that was broken anyway needs a higher level, not better wording.

## 3. Propose, then stop

One row per mistake, the most frequent first: what goes wrong, both times it happened, the level, the change, how you will show the old mistake is refused, its size. Change nothing until the reader says yes.

## 4. Fix and prove

After the yes, one mistake at a time:

1. Make the change and move every caller to it.
2. Put the old mistake back and show that it is now refused. Then take it out. If you cannot run it, say so.
3. Make the check run where the project already runs its checks.
4. Remove the written rule that the change replaces.
