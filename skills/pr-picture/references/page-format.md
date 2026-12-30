# Page format

## pr.json

| Field | Meaning |
|---|---|
| `work_item`, `title` | `"Issue 42"` and the work item title |
| `pr`, `target`, `commit` | Filled in by `collect.py`, except `target` of a merged pull request |
| `palette` | `ink` dark text and outlines, `sky` page background, `accent` pins. Ink on sky must be easy to read |
| `states` | Buttons above the scene. `before` and `after` are required; add one more, such as `open`, only for something still wrong. Each has `id`, `button`, `heading` (the large headline; for `before` say the problem as the ticket does), `caption` |
| `chapters` | `title` and `changes`, grouped the way a user thinks of them |
| `notice` | What people will notice: `who`, `color`, `text` |
| `unchanged` | Optional. Something a reviewer would expect to change and that did not |
| `questions` | For the author: `title`, `text`, `source` |
| `loose_ends` | Optional. Missing tests, a duplicate pull request, an empty description |
| `other_files` | `{"path": "what changed"}` for files in no card, usually tests and build files |

A change:

```json
{ "title": "Borrowing a sixth book", "who": "Omar", "color": "#ff9d3b", "icon": "page",
  "before": { "flow": "pass",  "good": false, "label": "Allowed", "text": "The limit of five was never checked." },
  "after":  { "flow": "block", "good": true,  "label": "Refused", "text": "Return a book first, then borrow the next." },
  "api": "POST /loans", "files": ["full/path/from/files.json"] }
```

`flow` is what happens: `pass` draws an arrow that arrives, `block` draws a barrier. `good` is whether that is right:
green or red. So a limit that lets too much through is `pass` with `good: false`. `who` and `label` are one or two short words, up to about
15 letters. `api` is optional. For something wholly new, `before` says what people had to do without it, and `who` is
someone who was there in both.

`files` and `other_files` use the paths from `files.json`. A file may be in several cards.

For a plan leave `pr`, `target`, `commit`, `files` and `other_files` empty. `before` is how it works today and `after` is
what the plan says will happen.

Cards are numbered in order: `c1`, `c2`, ... Questions are `q1`, `q2`, ... Pins in the scene use these ids;
pin the main ones, not all.

Icons: page list stage link key people laptop chat search spark phone shield bell bin hand loop gear pen door clock
truck database mail chart lock

## hero.js

Defines one function, `scene()`, that returns the inside of an SVG of 1400 by 690. The same drawing serves all states:

- `class="on-before"` shows a part only in that state; `class="on-after on-open"` in two states. No such class: always.
- `class="p1"`, `p2`, `p3` makes a part pop in, in that order. Put it on a `<g>` inside the `on-` group,
  and any `transform` on another `<g>` inside that one: the animation replaces it.

Helpers, all returning SVG text. `INK`, `RED`, `GREEN`, `BLUE`, `ORANGE`, `YELLOW`, `PURPLE`, `GREY`, `SKY` are colours.

| Helper | Draws |
|---|---|
| `person(x, y, scale, colour)` | A person standing with feet at x, y; 110 tall at scale 1 |
| `text(x, y, words, size, colour)` | Centred text |
| `bubble(x, y, width, [lines], fill, tailX)` | Speech bubble, top left at x, y; the tail points down at tailX |
| `sign(x, y, width, words, fill, textColour)` | A label plate centred at x, y |
| `icon(name, x, y, scale)` | One of the icons, about 70 wide at scale 1 |
| `pin(x, y, id)` | A numbered pin that jumps to that card or question |

The top of a head is at `y - 110 * scale`. A bubble over a person has `tailX` equal to the person's x and ends about 25
above the head; its height is 38 plus 25 for each line, and the tail adds 18.

Text 18 or larger. A line of text is about 0.55 times size times letters wide; leave room for that. Draw everything
else with ordinary SVG shapes, outlined in `INK` with a stroke of 4 to 7. Keep tilts small: the overlap check measures
upright boxes.
