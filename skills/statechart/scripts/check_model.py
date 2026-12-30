"""Try every path through a model of a system, and report each rule it can break.

Usage: python3 check_model.py model.py [--out DIR] [--no-page]

The model is a small Python file: START, STEPS, RULES, and optionally TITLE, screen, is_end and
MAX_STATES (see ../SKILL.md). This visits every state breadth first, so the path it reports for
each broken rule is a shortest one. It writes report.md, chart.json and chart.html to DIR.

Exits 0 if every rule holds and every state can finish, 1 if not, and 2 if the check could not
be completed: a bad model, or more states than MAX_STATES. Uses only the Python standard library.
"""
import copy
import importlib.util
import json
import sys
from collections import deque
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import page  # noqa: E402
from parts import words  # noqa: E402

DEFAULT_MAX_STATES = 100_000
NEVER_STUCK = "It never stops half way, with no next step"
CAN_FINISH = "It can always still finish"


class BadModel(Exception):
    pass


def load_model(path):
    spec = importlib.util.spec_from_file_location("model", path)
    model = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model)
    for name in ("START", "STEPS", "RULES"):
        if not hasattr(model, name):
            raise BadModel(f"{path} has no {name}")
    if not model.RULES:
        raise BadModel(f"{path} has no rules, so there is nothing to check")
    return model


def key_of(state):
    return json.dumps(state, sort_keys=True)


def next_states(label, step, state):
    """A step returns None when it cannot happen, one new state, or a list of possible new states."""
    before = copy.deepcopy(state)
    result = step(state)
    if state != before:
        raise BadModel(f"step '{label}' changed the state it was given; it must return a new one")
    if result is None:
        return []
    return result if isinstance(result, list) else [result]


def explore(model):
    """Every state reachable from START, each with the step that first reached it."""
    limit = getattr(model, "MAX_STATES", DEFAULT_MAX_STATES)
    starts = model.START if isinstance(model.START, list) else [model.START]
    states, came_from, edges, used = {}, {}, [], set()
    queue = deque()
    for s in starts:
        k = key_of(s)
        if k not in states:
            states[k], came_from[k] = s, None
            queue.append(k)
    while queue:
        k = queue.popleft()
        for label, step in model.STEPS.items():
            for new in next_states(label, step, states[k]):
                used.add(label)
                n = key_of(new)
                edges.append((k, label, n))
                if n not in states:
                    if len(states) >= limit:
                        raise BadModel(f"more than {limit} states, so the check is not complete. "
                                       "Make the model smaller, or raise MAX_STATES")
                    states[n], came_from[n] = new, (k, label)
                    queue.append(n)
    return states, came_from, edges, used, [key_of(s) for s in starts]


def path_to(key, came_from):
    """The steps from a start state to this state, as [(label or None, state key)]."""
    path = []
    while True:
        prev = came_from[key]
        path.append((prev[1] if prev else None, key))
        if not prev:
            return path[::-1]
        key = prev[0]


def check(model):
    states, came_from, edges, used, starts = explore(model)
    is_end = getattr(model, "is_end", lambda s: False)
    broken = {}
    for k, s in states.items():  # states is in breadth-first order, so the first hit is a shortest path
        for rule, holds in model.RULES.items():
            if rule not in broken and not holds(s):
                broken[rule] = path_to(k, came_from)
    reverse = {}
    for a, _, b in edges:
        reverse.setdefault(b, []).append(a)
    can_finish = {k for k, s in states.items() if is_end(s)}
    queue = deque(can_finish)
    while queue:
        for a in reverse.get(queue.popleft(), []):
            if a not in can_finish:
                can_finish.add(a)
                queue.append(a)
    stuck = next((k for k in states if k not in can_finish), None) if hasattr(model, "is_end") else None
    has_step_out = {a for a, _, _ in edges}
    no_way_out = next((k for k, s in states.items() if k not in has_step_out and not is_end(s)), None)
    return {"states": states, "edges": edges, "starts": starts, "broken": broken,
            "stuck": path_to(stuck, came_from) if stuck else None,
            "no_way_out": path_to(no_way_out, came_from) if no_way_out else None,
            "never_used": [s for s in model.STEPS if s not in used]}


def boxes_for(model, states):
    """The name of each part, and for each state the box that each part is in."""
    screen = getattr(model, "screen", None) or (lambda s: {k[:1].upper() + k[1:].replace("_", " "): v for k, v in s.items()})
    names, boxes = None, {}
    for k, s in states.items():
        shown = screen(s)
        shown = shown if isinstance(shown, dict) else {"": shown}
        names = names or list(shown)
        if list(shown) != names:
            raise BadModel(f"screen() gave the parts {', '.join(names)} for one state and {', '.join(shown)} for {k}. "
                           "Give the same parts in the same order for every state")
        boxes[k] = [words(v) for v in shown.values()]
    return names, boxes


def problems(result):
    """Each problem as (rule, heading for the report, last line of the story, path)."""
    out = [(rule, f"Rule broken: {rule}", "The rule is broken here.", path) for rule, path in result["broken"].items()]
    if result["no_way_out"]:
        out.append((NEVER_STUCK, "Stops with no step out, and is not an end state",
                    "It stops here: no step can happen, and this is not an end.", result["no_way_out"]))
    if result["stuck"] and result["stuck"] != result["no_way_out"]:
        out.append((CAN_FINISH, "Can no longer reach an end state", "From here, no path leads to an end.", result["stuck"]))
    return out


def report_text(model, result, names, boxes):
    title = getattr(model, "TITLE", "Model")
    lines = [f"# {title}", "", f"Checked {len(result['states'])} states and {len(result['edges'])} steps: every path.", ""]
    held = [r for r in model.RULES if r not in result["broken"]]
    lines += ["## Rules", ""] + [f"- HOLDS: {r}" for r in held] + [f"- BROKEN: {r}" for r in result["broken"]] + [""]
    for _, heading, _, path in problems(result):
        lines += [f"## {heading}", ""]
        before, seen = [None] * len(names), {}
        for i, (label, key) in enumerate(path):
            state = result["states"][key]
            at = "; ".join(f"{n}: {b}" if n else b for n, b, was in zip(names, boxes[key], before) if b != was)
            values = {k: v for k, v in state.items() if i == 0 or v != seen.get(k)}
            lines.append(f"{i}. {'Start' if label is None else label} -> {at or 'no box changes'}  {json.dumps(values, sort_keys=True)}")
            before, seen = boxes[key], state
        lines.append("")
    if result["never_used"]:
        lines += ["## Steps that never happened", "", "These steps can never run, so the model may be wrong:", ""]
        lines += [f"- {s}" for s in result["never_used"]] + [""]
    return "\n".join(lines)


def chart_spec(model, result, names, boxes):
    found = problems(result)
    checked = [*model.RULES, NEVER_STUCK]
    if hasattr(model, "is_end") and not (result["stuck"] and result["stuck"] == result["no_way_out"]):
        checked.append(CAN_FINISH)
    story_of = {rule: i for i, (rule, *_) in enumerate(found)}
    rules = [{"text": r, "result": "broken" if r in story_of else "holds", "story": story_of.get(r)} for r in checked]
    place, situations = {}, []
    for k in result["states"]:
        b = tuple(boxes[k])
        if b not in place:
            place[b] = len(situations)
            situations.append(boxes[k])
    at = {k: place[tuple(b)] for k, b in boxes.items()}
    notes = [f"Never happened: {', '.join(result['never_used'])}. The model may be wrong, so do not trust a rule that "
             "holds yet."] if result["never_used"] else []
    return {"title": getattr(model, "TITLE", "State Chart"), "checked": f"Every path was tried: {len(result['states']):,} situations.",
            "notes": notes, "rules": rules,
            "stories": [{"boxes": boxes[path[0][1]], "steps": [{"text": label, "boxes": boxes[k]} for label, k in path[1:]],
                         "loop": None, "ending": ending} for _, _, ending, path in found],
            "names": names, "situations": situations, "whole": True, "starts": sorted({at[k] for k in result["starts"]}),
            "moves": list(dict.fromkeys((at[a], at[b], label) for a, label, b in result["edges"] if at[a] != at[b]))}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    model_path = Path(args[0]).resolve()
    out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else model_path.parent / (model_path.stem + "-chart")
    try:
        model = load_model(model_path)
        result = check(model)
        names, boxes = boxes_for(model, result["states"])
    except BadModel as err:
        print(f"NOT CHECKED: {err}")
        return 2
    out.mkdir(parents=True, exist_ok=True)
    report, spec = report_text(model, result, names, boxes), chart_spec(model, result, names, boxes)
    (out / "report.md").write_text(report, encoding="utf-8")
    (out / "chart.json").write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    print(report)
    if "--no-page" not in sys.argv:
        print("\n".join(page.build(spec, out / "chart.html")))
    return 1 if problems(result) else 0


if __name__ == "__main__":
    sys.exit(main())
