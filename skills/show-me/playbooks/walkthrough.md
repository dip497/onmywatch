# Walkthrough page

Follow "Start" in `references/build-and-check.md`, then write a spec with `views` instead of `panels`. Each view is a tab with a short guided tour; each step is one point, with an optional `body` and at most one exhibit from `references/exhibits.md`:

```json
{"title": "...", "meta": "...", "lead": {"answer": "...", "points": ["..."]},
 "views": [
   {"label": "Flow", "summary": "What happens when a person signs in.",
    "steps": [
      {"title": "A sentence that states this step's point.", "body": "One or two sentences.", "path": [...]},
      {"title": "...", "diagram": {...}}]}]}
```

Steps open one at a time with Previous / Next (or the arrow keys); number keys switch views. To build a picture up, repeat the diagram in the next step with one more node, marked `new`. There is no word cap on a walkthrough; keep each step to one point instead. For review screenshots, build a copy with `--open-all`: every view and step open.

Then follow "Build" in `references/build-and-check.md`.

Example specs: `examples/walkthroughs/`.
