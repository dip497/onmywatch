---
name: show-me
description: 'Show the current topic instead of explaining it. "/show-me" draws the smallest picture in the chat, and a page if it needs a real diagram. "/show-me sheet" or "/show-me share" builds one HTML sheet of lettered panels, to open or publish. "/show-me flow" maps what was built as a user flow: screens, decisions, error paths and review marks.'
disable-model-invocation: true
argument-hint: '[sheet | flow | share] [topic]'
---

# show-me

Show the idea. The picture comes first.

Arguments: $ARGUMENTS

If the first word is `sheet`, `flow` or `share`, it picks the page and the rest is the topic. Otherwise the arguments are the topic, or the current conversation if there are none, and you pick the level.

## Pick the level

Stop at the first level that makes it clear. Read only the file your level names, from this skill's folder.

| Level | Use when | Form | Read next |
|---|---|---|---|
| Words | One fact or one rule | Two or three sentences | Nothing |
| Text picture | Logic, one call path, files, a change | A code block in the chat | Nothing |
| Small diagram | Up to 4 parts in one line | A text box diagram in a code block | Nothing |
| Sheet | 5 or more parts talking, branches or loops, a comparison, or `sheet` or `share` | One HTML page of lettered panels, opened for the reader | `playbooks/sheet.md` |
| Walkthrough | How something works and why, with more than one view | One HTML page with tabs and guided steps | `playbooks/walkthrough.md` |
| Flow | A user journey through UI states, or `flow` | One HTML map of screens and decisions | `playbooks/flow.md` |

**Never put Mermaid, SVG or HTML in the chat.** The terminal shows them as source code, not as a picture. If a text picture does not read correctly in a monospace code block, build a page.

## Text pictures

Pick the one shape that fits. Use a second only if it shows something the first cannot.

- **Logic** as pseudocode: `on(save) / if unchanged / return cached`.
- **Runtime flow** as a call tree, indented by who calls whom.
- **UI** as a component tree, with the state and the file of each part.
- **Ownership** as a shallow file tree with one comment per folder.
- **A change** as a `diff` of any shape above: `+` new, `-` gone.

Keep only what answers the question.

## Writing

Write about 80% of the way to ASD-STE100 Simplified Technical English. Code, quotes and UI labels stay as they are.

- One topic per sentence. At most 20 words for an instruction, 25 for a description.
- Active voice, simple tenses, short common words. No idioms, metaphors or jokes.
- One name for one thing. Names from the code stay exact.

Every line, mark and colour must carry meaning. Never draw boxes for decoration.
