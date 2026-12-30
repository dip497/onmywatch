---
name: statechart
description: "Try every path through a system that moves between states, and show the shortest path to each state that breaks a rule. Use for /statechart, for a checkout, sign-up, approval, retry, sync, lock or any flow where the order of steps matters, when asked what if, can this ever happen, are all the cases covered, or to find a bug by its path. Works before any code exists. Needs only Python; the tla way, for rules about what must happen in the end, also needs Node."
argument-hint: '[tla] [flow or system to check]'
---

# statechart

Testing tries the cases you thought of. This tries every path. The reader decides what must always be true; the checker shows whether the design can break it.

Topic: $ARGUMENTS. If that is empty, the flow in the conversation.

Do not use it for one function with no states over time. Use a test for that.

## Pick the way to check

| The rule says | Way | Needs |
|---|---|---|
| "This must **never** happen", "it can still finish" | Python model, below | Python |
| "This **really does happen in the end**": every paid order ships, every job finishes | TLA+ model: read `references/tla.md` | Node, an 80 MB download the first time |

If the topic starts with `tla`, use the TLA+ way. Otherwise start with Python. When a rule says something must happen in the end, Python can only show that it still *could*: say so, and offer `/statechart tla <topic>`. Do not download anything the reader did not ask for. The other steps are the same for both.

## 1. Write the rules first

Write each rule as one sentence the reader would agree to, such as "A customer is never charged twice". Show the rules to the reader before you trust the result. Never weaken a rule to make it hold.

## 2. Write the model

A model is one small Python file. Put it in `.show-me/<YYYY-MM-DD>-<topic>/model.py`. Read the real code or docs first; a model of a guess proves nothing. Always write the file, even when the flow looks small enough to trace by hand and even when you cannot run it: a path worked out by hand is a guess, and the file lets the reader check it.

```python
TITLE = "Checkout With a Retry"
START = {"phase": "cart", "charged": 0}          # or a list of start states

def you_press_pay(s):
    if s["phase"] == "cart":
        return {**s, "phase": "paying"}          # None or no return: the step cannot happen

def the_charge_times_out(s):
    if s["phase"] == "paying":                   # a list: any of these can happen
        return [{**s, "phase": "retrying"}, {**s, "phase": "retrying", "charged": s["charged"] + 1}]

STEPS = {"you press pay": you_press_pay, "the charge times out": the_charge_times_out}
RULES = {"A customer is never charged twice": lambda s: s["charged"] <= 1}

def screen(s):                                   # the parts, and the box each one is in
    return {"Order": s["phase"].capitalize(), "Money taken": ["Nothing", "Once", "Twice"][s["charged"]]}

def is_end(s):                                   # optional: states where stopping is correct
    return s["phase"] == "paid"
```

- Name each step as the person sees it: "you press pay", "the charge times out". Do not name the code.
- Add the things that go wrong: timeouts, retries, a second click, a crash between two writes. A model with only the happy path finds nothing.
- For things that happen at the same time, make each read and each write its own step. Every order gets tried.
- A state must hold only plain values. Keep counts small: 2 workers and 1 retry find most bugs. A model above `MAX_STATES` (100,000 by default) stops and says the check is not complete.
- `examples/checkout.py` is a small working model. `examples/hospital.py` has 9 parts and 2,073 situations.

**Always write `screen()`, and name every part.** The page draws one small map for each part, so a big system stays readable: a hospital is a patient, a bed, a test, a medicine and a bill, not one map of 2,073 boxes.

- A part is one thing that moves on its own: a person, a room, an order, a payment, a job. Two people who can each pay are two parts.
- Give each part 2 to 8 boxes, in words the reader uses: "In bed", "Held for Ana". No code names, no raw values, and no two facts in one box.
- Every step on the path to a problem must change a box. The value that breaks a rule needs its own box, such as "Given, not on the bill".

## 3. Run it

```bash
python3 <this skill>/scripts/check_model.py model.py --out <folder>
```

It writes `report.md`, `chart.json` and `chart.html` to the folder. It exits 0 if every rule holds, 1 if there is a problem, and 2 if the check is not complete.

| It reports | Means |
|---|---|
| Rule broken | The shortest path to a state that breaks the rule |
| Stops with no step out | A dead end that `is_end` does not allow |
| Can no longer reach an end | A loop or a branch the flow cannot leave |
| Steps that never happened | A step that can never run, so the model is probably wrong |

If a step never happened, fix the model before you trust any "holds".

The page is one view. On the left are the rules, and under a broken rule the steps that break it, with what each step changes. On the right is a map of each part, which moves as the reader steps through. Fix each `WARN` line before you hand it over: it names a part with too many boxes, or a step that changes nothing the reader can see.

Then run the page check, and read the screenshots:

```bash
python3 <show-me skill>/scripts/render.py <folder>/chart.html <folder>/shots
```

If a part has too many boxes, give one word to states that the reader sees as the same, or split it into two parts.

## 4. Replay each bug against the real thing

When the model describes code that exists, run each bug path on the real code, as a test or a live repro, one step at a time. If the bug does not happen, treat the model as wrong until you show that it is not. Then fix the real bug with `/fix-it-properly`, and run the checker again on the fixed model.

## 5. Hand over

Open `chart.html`, and give its full path. **Never put a Mermaid chart in the chat.** The terminal shows it as source code. In your reply:

- One line for each problem: the rule, and the path as numbered steps.
- Which rules hold, and the number of states checked.
- What the model leaves out. "Holds" means it holds in this model, on these counts, and nothing more.
- Whether you replayed each bug on real code, and the result.

This checks what can happen, and whether an end can still be reached. It does not check timing or speed. The Python way does not check that a step will ever run; the TLA+ way does, under the promises you list.
