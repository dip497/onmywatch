# The `tla` way: does it really happen in the end?

Use a TLA+ model. This is poteto's statechart engine with our page.

It needs Node 22.18 or later with npm, and no Java. The checker is [TLA-ts](https://github.com/aidenybai/tla-ts), a rewrite of TLC in TypeScript. The first run downloads it with npx, about 80 MB: tell the reader before you start it. To check a result with the original TLC, set `TLA2TOOLS` to the path of `tla2tools.jar`; that needs Java 11 or later.

## Write three files, side by side

`examples/shipping.tla`, `.cfg` and `.view.mjs` are a working set. Copy their shape.

1. **`NAME.tla`**, the model. Write `Next` as a list of named steps joined by `\/`. Give each valid end state a step that changes nothing, such as `Finished == order = "shipped" /\ UNCHANGED vars`, or it is reported as stuck.
2. **`NAME.cfg`**, what to check. `INVARIANT` for "never", `PROPERTY` for "in the end".
3. **`NAME.view.mjs`**, the reader's words:

| Export | Gives |
|---|---|
| `rules` | One sentence for each rule name in the config. Always write it: without it the page shows code names |
| `state(vars)` | The parts, and the box each one is in: `{ Order: "Paid", "Packing job": "Waiting for a worker" }`. Always name the parts, by the rules for `screen()` in `SKILL.md` |
| `step(action, from, to)` | The words on an arrow. `null` hides it, but never on the path to a problem |
| `title` | The page heading |

## Rules about "in the end"

| Sentence | TLA+ |
|---|---|
| Every paid order ships in the end | `(order = "paid") ~> (order = "shipped")` |
| The sync finishes at some point | `<>(phase = "done")` |
| Once locked, it stays locked | `[](locked => []locked)` |

These need a promise that steps really run, or the checker rightly says "it can stop here forever":

- `WF_vars(Step)`: if the step stays possible, it happens in the end. Use it for a worker or a timer that keeps running.
- `SF_vars(Step)`: if the step becomes possible again and again, it happens in the end. This says the bad luck stops. It is a strong promise.

**Each promise is a claim about the real system.** Add one only when the code or the platform keeps it, and list each one to the reader. Never add one to make a rule hold.

## Run

```bash
python3 <this skill>/scripts/check_tla.py NAME.tla --out <new or empty folder>
```

It writes `report.md`, `chart.json`, `chart.html` and the checker's own output. It exits 0 if every rule holds, 1 if one breaks, and 2 if the check is not complete.

- "Repeats forever" is a loop that never gets to the good result. "Can stop here forever" means nothing makes the next step happen.
- "Actions that made no step" names steps that can never run. A rule can hold only because of that. Fix the model, or tell the reader why it is right.
- The page draws up to 50,000 states. Above that it draws only the paths to problems, and says so; every rule is still checked, unless the report lists it under "Rules not checked".
- A model with no upper limit never finishes. Keep counts small, or add a `CONSTRAINT`.

Then go on with step 4 of `SKILL.md`: replay each problem on the real code.

## Lean proofs

The same engine can also draw a Lean 4 proof and find its gaps: `sh <this skill>/poteto/statechart FILE.lean THEOREM --out <folder>`. It is for a maths proof, not for a flow. It downloads Lean v4.34.1 (over 2 GB), and writes Mermaid files, not our page.
