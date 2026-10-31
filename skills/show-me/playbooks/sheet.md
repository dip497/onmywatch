# Sheet

An engineering sheet: a title block, a short answer at the top, then lettered panels A, B, C in reading order. Each panel makes one point and proves it with one exhibit.

1. Follow "Start" in `references/build-and-check.md`.
2. **Write the lead and the panel titles first.** The lead is the answer in one sentence plus two or three points. Each panel title is its point as a sentence that can be true or false, at most 12 words: "Three skills can start on their own.", not "Triggers". At most 6 panels. Read the lead and titles in order; they must tell the whole story. For a plan or a change, end with a panel that says what does not change.
3. **Give each panel exactly one exhibit**, from `references/exhibits.md`:

```json
{
  "title": "Name Of The Sheet",
  "meta": "subject · source · date",
  "lead": {"answer": "One sentence.", "points": ["Point one.", "Point two."]},
  "panels": [
    {"title": "A sentence that states the point.", "ref": "where it comes from", "caption": "Optional: what to notice.",
     "half": false,
     "table": {"head": ["Option", "Status"], "rows": [["One", "ok: Holds"], ["Two", "bad: Breaks at 10x"]]}}
  ]
}
```

   `` `x` `` in any text becomes code. `"half": true` sets two short panels side by side.

4. Follow "Build" in `references/build-and-check.md`.

Example specs: `examples/sheets/`.
