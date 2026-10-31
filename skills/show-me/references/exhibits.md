# Exhibits

Use one exhibit key per panel or step. The working example of each is in `examples/walkthroughs/exhibit-gallery.json`.

## Plain

```json
"tree": {"root": "name", "sub": "role", "items": [["`child/`", "what it owns"]]},
"anno": [{"text": "part of a real line", "why": "what to notice", "kind": "note | wrong"}],
"table": {"head": ["Option", "Status"], "rows": [["One", "ok: Holds"], ["Two", "bad: Breaks at 10x"]]},
"limits": [{"label": "Measured thing", "value": "14 of 20", "pct": 70}],
"flow": [{"text": "Step"}, {"text": "New step", "new": true}],
"timeline": [["2024", "started"], ["Now", "today"]],
"path": [{"where": "`file.py:40` or 'Support desk'", "what": "What happens here.", "passes": "What goes to the next step"}],
"decisions": [{"choice": "What was chosen", "over": ["What lost"], "why": "The reason", "confidence": "direct | supported | inferred | unknown", "source": "Where it is written"}],
"gaps": [{"question": "What we could not find", "looked": "Where we looked", "ask": "Who could answer"}],
"code": {"where": "file.py:40", "text": "the snippet"}
```

A decision without a source must be `unknown`; the builder refuses it otherwise.

## Diagram: draw the mechanism, not its name

Pick `diagram` when the point is which parts talk, where data flows, or the hop being added.

```json
"diagram": {"nodes": [{"id": "api", "label": "API", "sub": "owns the read", "col": 0, "row": 0, "store": false, "new": false}],
            "edges": [{"from": "api", "to": "db", "label": "on miss: query", "new": true}]}
```

- Leave out `col` and `row` and the builder places the boxes left to right, in the order the arrows run. Set them only to fix a layout; a node can set just one of them. A state machine is a diagram whose arrows are labelled with events.
- Keep to 9 boxes, 12 arrows and 1 or 2 parts marked `new`. The builder warns above that: it is probably two diagrams.
- Show only the parts the point depends on. To compare options, draw the edge each option adds or removes.
- Label every edge with what it does: `writes`, `on miss: query`, `polls every 30 s`.
- Edges go straight or with one bend. If two edges would cross or pass through a box, move the nodes.
- `new` is dashed: new, proposed, or a step the reader runs. `store` is a filled box for data at rest.

## Drawn exhibits for what boxes and arrows show badly

```json
"sequence": {"actors": ["Browser", "API", "DB"],
             "messages": [{"from": "Browser", "to": "API", "text": "POST /login"},
                          {"from": "API", "to": "API", "text": "check rate limit"},
                          {"from": "API", "to": "Browser", "text": "401", "reply": true, "error": true}]},
"schema": {"tables": [{"name": "users", "columns": [["id", "uuid", "pk"], ["email", "text"]]},
                      {"name": "orders", "columns": [["id", "uuid", "pk"], ["user_id", "uuid", "fk users.id"]]}]},
"schedule": {"start": "2026-10-01", "end": "2026-12-31", "today": "2026-10-26",
             "rows": [{"label": "Design", "from": "2026-10-01", "to": "2026-10-20", "status": "done"},
                      {"label": "Build", "from": "2026-10-20", "to": "2026-11-30", "status": "late"},
                      {"label": "Beta", "from": "2026-12-01", "to": "2026-12-20", "status": "new"}]}
```

- `sequence` is for who calls whom, in time order. `reply` is dashed, `error` is red, `new` is dashed, and a message to the same actor loops back.
- `schema` is for tables and keys. Mark a column `pk` or `fk table.column`; the builder draws each foreign key from that column. Do not list links yourself.
- `schedule` is for work over time. `status` is `done` (green), `late` (red) or `new` (dashed, for planned work); no status is grey.

## Colour

Colour means something or it is not used. Normal is ink, new is dashed, `ok:` is green, `bad:` is red. No other colour.
