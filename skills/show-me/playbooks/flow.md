# Flow page

Use it to show what was built as a user flow, so a person can review it the way they review a design. Follow "Start" in `references/build-and-check.md`, then write a spec with `flows` instead of `panels`. A flow is a graph: `states` are screens or decisions, `links` join them.

```json
{"title": "...", "meta": "...", "lead": {"answer": "...", "points": ["..."]},
 "flows": [
{"id": "sign-in", "label": "Sign in", "platform": "iOS", "frame": "phone", "start": "form",
 "summary": "One sentence: where the flow starts and ends.",
 "states": [
   {"id": "form", "title": "Sign in", "sub": "Empty form", "note": "Shows in the full-size view.", "image": "shots/form.png"},
   {"id": "email-ok", "decision": "Email looks valid?"},
   {"id": "bad-email", "title": "Sign in", "sub": "Email is not valid", "html": "<div style='padding:24px;color:var(--ink)'>…</div>"}],
 "links": [
   {"from": "form", "to": "email-ok", "label": "Tap Sign in"},
   {"from": "email-ok", "to": "bad-email", "label": "No", "error": true},
   {"from": "bad-email", "to": "email-ok", "label": "Fix and tap again"}]}]}
```

- **Read the real UI first.** Map the entry point, the actions, and the success, loading, error, retry and permission states that matter. Do not invent screens to fill the map.
- **A screen** has a `title`, an optional `sub` (which variant it is) and `note`, and one picture: `image` (a real screenshot, a path from the JSON folder; prefer this), `html` (a mock-up that uses the CSS variables such as `var(--ink)` and `var(--note)` so both themes work, with no `id` attributes), or one exhibit above.
- **A decision** is a question the app answers, such as `"Billing active?"`. Its links carry the answers: `Yes`, `No`, `Failed`.
- **Every link has a label**: what the user did or what the system answered. Mark failure paths `"error": true`; they are red. A link back to an earlier state is found by the builder and drawn dashed. Do not mark it.
- Every state must be reachable from `start`. The builder places states left to right, orders each column, then swaps neighbours while that removes crossings. A crossing it cannot remove is a warning, not an error. Set `"row": 0, 1, …` to order a column or `"col"` to move a state. **Never remove a real link or state to clear a warning**: the map must show every path the product has.
- `frame` is `phone`, `browser` or `none`. `width` is the screen width in CSS pixels, set on the flow (default 390 for `phone`, 720 otherwise) or on one state to override it. The full-size view draws each screen at its width and scales it down to fit; a click shows it at its real width.
- **Screenshots**: take them at device scale 2 (twice the CSS width in pixels); the builder warns when one is too small for its width and will look soft. `crop: [x, y, width, height]` (image pixels, needs Pillow) cuts a close-up out of a screenshot; give that state a smaller `width`, such as half the crop width. `imageDark` is the same screen in dark mode; the page shows it when the reader is in the dark theme. Screenshots are stored once and shrunk to twice their width when Pillow is installed.
- More than one flow adds a flow picker. Keep flow and state ids stable: review marks are stored under them in the reader's browser, and a mark clears by itself when its screen changes.

Readers drag or scroll to move the map, use `−`, `+`, `Fit to screen`, Ctrl + wheel or the `+`, `-`, `0` keys to zoom, and click a screen or decision to see it full size. The full-size view lists where it comes from and where each link goes, with left and right arrow keys to step back and forward; the path from the start is highlighted on the map. `#flow-id/state-id` in the link opens that state. Flow pages need JavaScript.

A state can also show one exhibit from `references/exhibits.md`.

Then follow "Build" in `references/build-and-check.md`.

Example specs: `examples/flows/`.
