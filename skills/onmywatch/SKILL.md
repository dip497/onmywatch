---
name: onmywatch
description: Entry point for onmywatch. Use at the start of any non-trivial task to pick the onmywatch skills that apply.
argument-hint: '[task]'
---

# onmywatch

Read the request, pick the skills below that apply, and follow them.

Task: $ARGUMENTS. If that is empty, the current request.

## Skills

| Skill | Use it when |
|---|---|
| `/no-added-comments` | You write or change code. |
| `/just-tell-me` | You want every reply short and actionable for the rest of the session. |
| `/brooooo` | Your last reply did not land, or you did something wrong: restate it plainly, or own it and fix it. |
| `/trust-issues` | A requirement does not fit the design, fixes keep failing on one assumption, or you are asked to rethink. |
| `/lets-build-pyramids` | Before building or approving a feature: check its design and what breaks at 10x and 100x. |
| `/show-me` | A topic is hard to follow in prose: show it as a text picture, a diagram, or an HTML sheet to open or share. |
| `/pr-picture` | Someone must review or understand a pull request or a plan and does not know the feature: draw it as an illustrated page. Only they can start it: suggest it. |
| `/talk-is-cheap` | On in every session: data structures first, cost stated, root-cause fixes, architecture note when the structure is wrong. |
| `/you-get-me` | On in every session: follow the user's profile, and save how they work when they correct you. |
| `/fix-it-properly` | You fix a bug or report a fix as done: prove the cause, fix it once, remove workarounds, check the diff. |
| `/trust-me-bro` | You write, change or review tests, or a fix needs proof. |
| `/did-we-break-it` | A change could break something outside its diff: find it and prove it with a run. |
| `/statechart` | The order of steps matters: try every path through a flow and find the one that breaks a rule. Start it with `tla` when something must really happen in the end. |
| `/sharpen` | A task needs to go deeper, not bigger. |
| `/catch-me-up` | The reader comes back and asks where things stand or what is pending. |
| `/never-again` | The same mistake keeps coming back in a repo: make it impossible. |
| `/say-it-like-a-pro` | The reader describes something but does not know what it is called. Only they can start it: suggest it. |
| `/plan-the-big-one` | Work is too big for one session: map the decisions and ask them in rounds. |
| `/finish-the-pr` | The reader wants finished work carried to a ready-to-merge pull request. Never merges. |
| `/next-time-faster` | End of a long session: turn repeated setup and steps into the lightest fix that holds. |
| `/walk-me-through` | Someone wants to understand how a system, feature, process or piece of work operates and why it ended up that way. |
