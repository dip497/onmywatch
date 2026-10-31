"""Try every path through a model of a system, and report each rule it can break.

Usage: python3 check_model.py model.py [--out DIR] [--no-page]

The model is a small Python file: START, STEPS, RULES, and optionally TITLE, screen, is_end and
MAX_STATES (see ../SKILL.md). This visits every state breadth first, so the path it reports for
each broken rule is a shortest one. It writes report.md and chart.json to DIR, then builds
chart.html with show-me's flow page.

Exits 0 if every rule holds and every state can finish, 1 if not, and 2 if the check could not
be completed: a bad model, or more states than MAX_STATES. Uses only the Python standard library.
"""
import copy
import importlib.util
import json
import subprocess
import sys
from collections import deque
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
DEFAULT_MAX_STATES = 100_000
CHART_BUDGET = 20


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


def word_for(model):
    screen = getattr(model, "screen", None)
    return screen if screen else (lambda s: ", ".join(f"{k} {v}" for k, v in s.items()))


def values_table(group):
    rows = []
    for var in group[0]:
        seen = list(dict.fromkeys(json.dumps(s.get(var)) for s in group))
        rows.append([f"`{var}`", ", ".join(seen)])
    return {"head": ["Value", "Can be"], "rows": rows}


def whole_map(model, result, word):
    """One flow state per word from screen(), and one link per pair of them, joining the step names."""
    groups, ids = {}, {}
    for s in result["states"].values():
        groups.setdefault(word(s), []).append(s)
    for i, w in enumerate(groups):
        ids[w] = f"s{i}"
    breaks = {w: [r for r, holds in model.RULES.items() if any(not holds(s) for s in g)] for w, g in groups.items()}
    joined = {}
    for a, label, b in result["edges"]:
        wa, wb = word(result["states"][a]), word(result["states"][b])
        if wa != wb:
            names = joined.setdefault((wa, wb), [])
            if label not in names:
                names.append(label)
    states = []
    for w, g in groups.items():
        state = {"id": ids[w], "title": w, "table": values_table(g)}
        if breaks[w]:
            always = all(not holds(s) for s in g for r, holds in model.RULES.items() if r in breaks[w])
            state["sub"] = "Breaks a rule" if always else "Can break a rule"
            state["note"] = ("Breaks: " if always else "Can break: ") + "; ".join(breaks[w])
        states.append(state)
    links = [{"from": ids[a], "to": ids[b], "label": " or ".join(n), "error": bool(breaks[b])} for (a, b), n in joined.items()]
    starts = list(dict.fromkeys(word(result["states"][k]) for k in result["starts"]))
    start = ids[starts[0]]
    if len(starts) > 1:
        states.insert(0, {"id": "start", "title": "Start", "table": {"head": ["Starts in"], "rows": [[w] for w in starts]}})
        links += [{"from": "start", "to": ids[w], "label": "starts here"} for w in starts]
        start = "start"
    return {"id": "all-states", "label": "All states", "frame": "none", "width": 400, "start": start,
            "summary": f"{len(result['states'])} states and {len(result['edges'])} steps, drawn as {len(groups)} boxes.",
            "states": states, "links": links}


def path_flow(fid, title, path, result, word, last_note):
    states, links = [], []
    for i, (label, key) in enumerate(path):
        s = result["states"][key]
        state = {"id": f"p{i}", "title": word(s), "table": values_table([s])}
        if i == len(path) - 1:
            state["sub"], state["note"] = "Path ends here", last_note
        states.append(state)
        if label:
            links.append({"from": f"p{i - 1}", "to": f"p{i}", "label": label, "error": i == len(path) - 1})
    return {"id": fid, "label": title, "frame": "none", "width": 400, "start": "p0",
            "summary": f"The shortest path: {len(path) - 1} steps.", "states": states, "links": links}


def problems(result):
    out = [(f"Rule broken: {rule}", path) for rule, path in result["broken"].items()]
    if result["no_way_out"]:
        out.append(("Stops with no step out, and is not an end state", result["no_way_out"]))
    if result["stuck"] and result["stuck"] != result["no_way_out"]:
        out.append(("Can no longer reach an end state", result["stuck"]))
    return out


def report_text(model, result, word):
    found = problems(result)
    title = getattr(model, "TITLE", "Model")
    lines = [f"# {title}", "", f"Checked {len(result['states'])} states and {len(result['edges'])} steps: every path.", ""]
    held = [r for r in model.RULES if r not in result["broken"]]
    lines += ["## Rules", ""] + [f"- HOLDS: {r}" for r in held] + [f"- BROKEN: {r}" for r in result["broken"]] + [""]
    for name, path in found:
        lines += [f"## {name}", ""]
        for i, (label, key) in enumerate(path):
            s = result["states"][key]
            lines.append(f"{i}. {'Start' if label is None else label} -> {word(s)}  {json.dumps(s, sort_keys=True)}")
        lines.append("")
    if result["never_used"]:
        lines += ["## Steps that never happened", "", "These steps can never run, so the model may be wrong:", ""]
        lines += [f"- {s}" for s in result["never_used"]] + [""]
    return "\n".join(lines)


def chart_spec(model, result, word):
    found = problems(result)
    title = getattr(model, "TITLE", "State Chart")
    n = len(model.RULES)
    answer = (f"{len(result['broken'])} of {n} rules can break." if result["broken"]
              else f"All {n} rules hold on every path." + (" Some states have a problem." if found else ""))
    points = [f"Checked every path: {len(result['states'])} states and {len(result['edges'])} steps."]
    points += [name for name, _ in found]
    if result["never_used"]:
        points.append("Steps that never happened: " + ", ".join(result["never_used"]))
    flows = [whole_map(model, result, word)]
    for i, (name, path) in enumerate(found):
        flows.append(path_flow(f"problem-{i + 1}", name, path, result, word, name))
    return {"title": title, "meta": "every path checked by statechart", "lead": {"answer": answer, "points": points}, "flows": flows}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    model_path = Path(args[0]).resolve()
    out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else model_path.parent / (model_path.stem + "-chart")
    try:
        model = load_model(model_path)
        result = check(model)
    except BadModel as err:
        print(f"NOT CHECKED: {err}")
        return 2
    word = word_for(model)
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.md").write_text(report_text(model, result, word))
    (out / "chart.json").write_text(json.dumps(chart_spec(model, result, word), indent=1, ensure_ascii=False))
    print((out / "report.md").read_text())
    boxes = len({word(s) for s in result["states"].values()})
    if boxes > CHART_BUDGET:
        print(f"WARN {boxes} boxes on the chart. Give screen() coarser words so a person can read it")
    if "--no-page" not in sys.argv:
        builder = HERE.parent.parent / "show-me" / "scripts" / "build.py"
        built = subprocess.run([sys.executable, str(builder), str(out / "chart.json"), str(out / "chart.html"), "--no-render"], capture_output=True, text=True)
        print(built.stdout.strip() or built.stderr.strip())
        if built.returncode:
            return 2
    return 1 if problems(result) else 0


if __name__ == "__main__":
    sys.exit(main())
