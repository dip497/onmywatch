"""The exhibits drawn as plain HTML: tree, table, limits and the rest.

Each takes the data under its key in the spec and returns HTML. The exhibits drawn as SVG are in
diagrams.py.
"""
import sys
from html import escape as e

CONFIDENCE = ("direct", "supported", "inferred", "unknown")


def code(text):
    """`x` in spec text becomes <code>x</code>."""
    parts = e(text).split("`")
    return "".join(f"<code>{p}</code>" if i % 2 else p for i, p in enumerate(parts))


def tree(t):
    items = "".join(f"<li>{code(i[0])}<small>{code(i[1])}</small></li>" if len(i) > 1 else f"<li>{code(i[0])}</li>"
                    for i in t["items"])
    sub = f"<small>{code(t['sub'])}</small>" if t.get("sub") else ""
    return f'<div class="tree"><div class="root"><b>{code(t["root"])}</b>{sub}</div><ul>{items}</ul></div>'


def anno(parts):
    out = []
    for p in parts:
        kind = {"note": " n", "wrong": " x"}.get(p.get("kind", "note" if p.get("why") else ""), "")
        why = f'<span class="why">{e(p["why"])}</span>' if p.get("why") else ""
        out.append(f'<span class="seg{kind}"><span class="t">{e(p["text"])}</span>{why}</span>')
    return f'<div class="anno">{"".join(out)}</div>'


def cell(c):
    for mark in ("ok", "bad"):
        if c.startswith(mark + ":"):
            return f'<td class="{mark}">{code(c[len(mark) + 1:].strip())}</td>'
    return f"<td>{code(c)}</td>"


def table(t):
    head = "".join(f"<th>{code(h)}</th>" for h in t["head"])
    rows = "".join("<tr>" + "".join(cell(c) for c in r) + "</tr>" for r in t["rows"])
    return f'<div class="scroll"><table><tr>{head}</tr>{rows}</table></div>'


def limits(ls):
    return "".join(f'<div class="limit"><div class="lab">{code(l["label"])}<b>{e(l["value"])}</b></div>'
                   f'<div class="track"><i style="width:{max(0, min(100, l["pct"]))}%"></i></div></div>' for l in ls)


def flow(steps):
    boxes = [f'<span class="box{" new" if s.get("new") else ""}">{code(s["text"])}</span>' for s in steps]
    return '<div class="flow">' + '<span class="arrow">→</span>'.join(boxes) + "</div>"


def timeline(ts):
    return '<div class="timeline">' + "".join(f"<div><b>{e(a)}</b>{e(b)}</div>" for a, b in ts) + "</div>"


def path(ps):
    """An ordered trace through a thing: where each step happens, what it does, what it passes on."""
    rows = []
    for i, p in enumerate(ps, 1):
        if not p.get("where"):
            sys.exit(f"path step {i} has no 'where'")
        passes = f'<span class="passes">passes {code(p["passes"])}</span>' if p.get("passes") else ""
        rows.append(f'<li><span class="where">{code(p["where"])}</span><span class="what">{code(p["what"])}</span>{passes}</li>')
    return f'<ol class="path">{"".join(rows)}</ol>'


def decisions(ds):
    rows = []
    for d in ds:
        conf = d.get("confidence", "").lower()
        if conf not in CONFIDENCE:
            sys.exit(f"decision '{d.get('choice')}' needs confidence: one of {', '.join(CONFIDENCE)}")
        if conf != "unknown" and not d.get("source"):
            sys.exit(f"decision '{d.get('choice')}' needs a source, or confidence 'unknown'")
        over = "".join(f"<li>{code(o)}</li>" for o in d.get("over", []))
        over = f'<div class="over"><span>Not chosen</span><ul>{over}</ul></div>' if over else ""
        src = f'<div class="src">Source: {code(d["source"])}</div>' if d.get("source") else ""
        rows.append(f'<div class="decision"><div class="dhead"><b>{code(d["choice"])}</b>'
                    f'<span class="conf {conf}">{conf}</span></div>{over}'
                    f'<p>{code(d.get("why", "No reason found."))}</p>{src}</div>')
    return f'<div class="decisions">{"".join(rows)}</div>'


def gaps(gs):
    """What could not be found or traced, and who could answer it."""
    rows = "".join(f'<li><b>{code(g["question"])}</b>'
                   + (f'<span class="looked">Looked in: {code(g["looked"])}</span>' if g.get("looked") else "")
                   + (f'<span class="ask">Ask: {code(g["ask"])}</span>' if g.get("ask") else "") + "</li>" for g in gs)
    return f'<ul class="gaps">{rows}</ul>'


def snippet(c):
    text = c["text"].rstrip("\n")
    where = f'<div class="where">{code(c["where"])}</div>' if c.get("where") else ""
    block = f'<pre class="code"><code>{e(text)}</code></pre>'
    if text.count("\n") >= 12:
        block = f"<details><summary>Show {text.count(chr(10)) + 1} lines</summary>{block}</details>"
    return where + block


def custom_html(html):
    return f'<div class="custom">{html}</div>'


PLAIN = {"tree": tree, "anno": anno, "table": table, "limits": limits, "flow": flow, "timeline": timeline,
         "path": path, "decisions": decisions, "gaps": gaps, "code": snippet, "html": custom_html}
