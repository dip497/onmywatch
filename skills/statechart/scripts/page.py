"""Build chart.html from chart.json: the rules, the steps to each problem, and a map of each part.

Usage: python3 page.py chart.json chart.html

chart.json has: title, checked (one sentence), notes, rules [{text, result: "broken" | "holds" |
"not checked", story}], stories [{boxes, steps: [{text, boxes}], loop, ending}], and what parts.py
reads: names, situations, moves, starts and whole. `boxes` is one box for each part. `loop` is the
place in the story that its last step goes back to.
"""
import html
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from parts import split  # noqa: E402

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
COLOURS = HERE.parent.parent / "show-me" / "assets" / "base.css"
FEW_MOVES = 10  # up to this many, the page opens with the cause of every move showing
MANY_BOXES = 10
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&'
         'family=IBM+Plex+Sans:wght@400;500;600&display=swap">')
WORD = {"broken": "Can break", "not checked": "Not checked", "holds": "Holds"}


def e(text):
    return html.escape(str(text), quote=True)


def sentence(text):
    return e(text[:1].upper() + text[1:])


def in_order(rule):
    """Broken rules first, the one with the shortest path at the top."""
    story = rule.get("story")
    return list(WORD).index(rule["result"]), float("inf") if story is None else story


def verdict(rules):
    broken = sum(r["result"] == "broken" for r in rules)
    unchecked = sum(r["result"] == "not checked" for r in rules)
    n = f"{len(rules)} rule" + ("" if len(rules) == 1 else "s")
    if broken:
        text = f"{broken} of {n} can break"
    elif unchecked:
        text = "No rule broke, but the check is not complete"
    else:
        text = f"All {n} hold" if len(rules) != 1 else "The rule holds"
    return text


def changes(names, before, after):
    out = []
    for name, a, b in zip(names, before, after):
        if a != b:
            label = f'<b>{e(name)}</b> ' if name else ""
            out.append(f'<span class="change">{label}{e(a)} <span aria-label="to">→</span> {e(b)}</span>')
    return "".join(out) or '<span class="change none">Nothing changes on the map</span>'


def story_html(names, story):
    rows, before = ['<li><button type="button" data-step="0">Start</button></li>'], story["boxes"]
    steps, loop = story["steps"], story.get("loop")
    for i, step in enumerate(steps, 1):
        classes = (["again"] if loop is not None and i > loop else []) + (["last"] if i == len(steps) else [])
        rows.append(f'<li class="{" ".join(classes)}"><button type="button" data-step="{i}">{sentence(step["text"])}</button>'
                    f'{changes(names, before, step["boxes"])}</li>')
        before = step["boxes"]
    return f'<ol class="steps" start="0">{"".join(rows)}</ol><p class="ending">{e(story["ending"])}</p>'


def rule_html(names, stories, rule):
    result = rule["result"]
    head = (f'<span class="mark icon {result.replace(" ", "-")}"><span class="unseen">{WORD[result]}:</span></span>'
            f'<span class="text">{e(rule["text"])}</span>')
    if rule.get("story") is None:
        return f'<li class="rule"><div class="head">{head}</div></li>'
    s = rule["story"]
    return (f'<li class="rule"><details name="problem" data-story="{s}"><summary class="head">{head}</summary>'
            f'{story_html(names, stories[s])}</details></li>')


def only_while(reasons):
    text = " and ".join(f'<b>{e(r["part"])}</b> {"not " if r["not"] else ""}{e(" or ".join(r["boxes"]))}' for r in reasons)
    return f'<span class="while">Only while {text}</span>' if reasons else ""


def part_html(p, part):
    boxes = []
    for i, box in enumerate(part["boxes"]):
        out = [m for m in part["moves"] if m["from"] == i]
        rows = "".join(
            f'<li>{sentence(s["text"])} <span class="to">→ {e(part["boxes"][m["to"]])}</span>'
            + only_while(s["while"]) + "</li>"
            for m in out for s in m["steps"])
        start = '<span class="starts">Start</span>' if i in part["starts"] else ""
        causes = f'<ul class="causes">{rows}</ul>' if rows else '<p class="causes">No step leaves this box.</p>'
        boxes.append(f'<li data-box="{i}"><button type="button" class="box">{e(box)}{start}</button>{causes}</li>')
    more = part["total"] - len(part["boxes"])
    note = f'<p class="cut">{more:,} more boxes are not drawn. This part needs coarser words.</p>' if more else ""
    name = part["name"] or "The whole flow"
    return (f'<section class="part" data-part="{p}"><h3><button type="button" class="fold" aria-expanded="true"><span class="name">{e(name)}</span>'
            f'<span class="now"></span></button></h3><div class="map"><svg aria-hidden="true"></svg>'
            f'<ol class="boxes">{"".join(boxes)}</ol><button type="button" class="others"></button></div>{note}</section>')


def page_data(spec, drawn):
    """What the script needs: for each story, the box each part is in at each step."""
    at = [{b: i for i, b in enumerate(p["boxes"])} for p in drawn]

    def places(boxes):
        return [where[b] for where, b in zip(at, boxes)]
    moves = sum(len(m["steps"]) for p in drawn for m in p["moves"])
    return {"moves": [[[m["from"], m["to"]] for m in p["moves"]] for p in drawn],
            "stories": [{"at": [places(s["boxes"])] + [places(x["boxes"]) for x in s["steps"]],
                         "text": ["Start"] + [x["text"][:1].upper() + x["text"][1:] for x in s["steps"]], "ending": s["ending"]} for s in spec["stories"]],
            "causes": moves <= FEW_MOVES}


def page(spec, drawn):
    rules = "".join(rule_html(spec["names"], spec["stories"], r) for r in sorted(spec["rules"], key=in_order))
    notes = "".join(f"<li>{e(n)}</li>" for n in spec["notes"])
    parts = "".join(part_html(i, p) for i, p in enumerate(drawn))
    data = json.dumps(page_data(spec, drawn), ensure_ascii=False).replace("<", "\\u003c")
    bad = any(r["result"] == "broken" for r in spec["rules"])
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(spec["title"])}</title>
{FONTS}
<style>
{COLOURS.read_text(encoding="utf-8")}
{(ASSETS / "chart.css").read_text(encoding="utf-8")}
</style>
</head>
<body class="chartpage">
<header class="top"><h1>{e(spec["title"])}</h1><p>{e(spec["checked"])}</p><button type="button" class="theme icon" hidden></button></header>
<main>
<section class="rules" aria-labelledby="verdict">
<h2 id="verdict" class="{"bad" if bad else "ok"}">{e(verdict(spec["rules"]))}</h2>
<ul class="list">{rules}</ul>
{f'<ul class="notes">{notes}</ul>' if notes else ""}
</section>
<section class="stage" aria-labelledby="where">
<div class="bar">
<div class="walk" hidden><button type="button" class="back icon" aria-label="Previous step" title="Previous step (left arrow key)"></button><span class="count"></span><button type="button" class="next icon" aria-label="Next step" title="Next step (right arrow key)"></button></div>
<h2 id="where" aria-live="polite">All parts</h2>
<button type="button" class="all" hidden>All parts</button>
<label class="why" hidden><input type="checkbox" checked>Show causes</label>
</div>
<div class="parts">{parts}</div>
<div class="still" hidden><h3 class="label">Does not change in this problem</h3><div class="parts"></div></div>
</section>
</main>
<script type="application/json" id="data">{data}</script>
<script>
{(ASSETS / "chart.js").read_text(encoding="utf-8")}
</script>
</body>
</html>
"""


def warnings(spec, drawn):
    for p in drawn:
        if p["total"] > MANY_BOXES:
            name = p["name"] or "The whole flow"
            yield (f"{name} has {p['total']} boxes. Give it coarser words, or split it into parts, "
                   "so a person can read it")
    for story in spec["stories"]:
        before = story["boxes"]
        for step in story["steps"]:
            if step["boxes"] == before:
                yield f'"{step["text"]}" is on the path to a problem but changes no box. Give the part it changes its own words'
            before = step["boxes"]


def build(spec, out):
    """Write the page. Returns the lines for the terminal."""
    drawn = split(spec)
    out.write_text(page(spec, drawn), encoding="utf-8")
    return [f"WARN {w}" for w in dict.fromkeys(warnings(spec, drawn))] + [f"wrote {out}"]


if __name__ == "__main__":
    print("\n".join(build(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), Path(sys.argv[2]))))
