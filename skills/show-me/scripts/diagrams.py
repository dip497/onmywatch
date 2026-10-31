"""The exhibits drawn as SVG: diagram, sequence, schema and schedule.

Each takes the data under its key in the spec, the claim it proves and the list of warnings, and
returns inline SVG that uses the sheet's colour variables, so both themes work. Colour keeps its
one meaning: ink is normal, dashed is new, green is done, red is late or wrong.
"""
import sys
from datetime import date, timedelta
from html import escape as e

from graph_layout import columns, find_returns

CHAR = 7.6
# Diagram text is 13px. A diagram is never drawn below 12/13 of its width, so text stays at 12px
# or more; a wider one scrolls in its panel instead of shrinking.
MIN_SCALE = 12 / 13


def fail(msg):
    sys.exit(msg)


def svg(w, h, claim, body, cls):
    return (f'<figure class="diagram {cls}"><div class="scroll"><svg viewBox="0 0 {w:.0f} {h:.0f}" role="img" '
            f'aria-label="{e(claim)}" style="min-width:{w * MIN_SCALE:.0f}px;max-width:{w * 1.1:.0f}px">'
            '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
            'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>'
            f'{body}</svg></div></figure>')


def label(x, y, text, cls="elbl", anchor="middle"):
    w = len(text) * CHAR + 12
    lx = x - w / 2 if anchor == "middle" else x
    return (f'<rect class="mask" x="{lx:.0f}" y="{y - 14:.0f}" width="{w:.0f}" height="19"/>'
            f'<text class="{cls}" x="{lx + w / 2:.0f}" y="{y:.0f}" text-anchor="middle">{e(text)}</text>')


# ---------- sequence: who sends what to whom, in time order ----------

def sequence(d, claim, warnings):
    actors = d["actors"]
    msgs = d["messages"]
    for m in msgs:
        for end in ("from", "to"):
            if m.get(end) not in actors:
                fail(f"sequence '{claim[:40]}': '{m.get(end)}' is not in actors")
    if len(actors) > 6:
        warnings.append(f"sequence '{claim[:40]}': {len(actors)} actors; more than 6 is hard to read, split it")
    if len(msgs) > 14:
        warnings.append(f"sequence '{claim[:40]}': {len(msgs)} messages; more than 14 is hard to read, split it")
    widest = max([len(m["text"]) for m in msgs] + [10]) * CHAR + 40
    gap = max(170, min(widest, 320))
    xs = {a: 90 + i * gap for i, a in enumerate(actors)}
    top, step = 70, 46
    H = top + len(msgs) * step + 60
    W = xs[actors[-1]] + 110
    body = []
    for a in actors:
        x = xs[a]
        body.append(f'<line class="life" x1="{x}" y1="{top - 14}" x2="{x}" y2="{H - 20}"/>')
        w = max(110, len(a) * 9 + 28)
        body.append(f'<rect class="node" x="{x - w / 2:.0f}" y="12" width="{w}" height="40"/>'
                    f'<text class="lbl" x="{x}" y="37" text-anchor="middle">{e(a)}</text>')
    for i, m in enumerate(msgs):
        y = top + 18 + i * step
        a, b = xs[m["from"]], xs[m["to"]]
        kind = " ".join(k for k, on in (("new", m.get("new")), ("reply", m.get("reply")), ("bad", m.get("error"))) if on)
        lcls = "elbl" + (" new" if m.get("new") else "") + (" bad" if m.get("error") else "")
        if a == b:
            body.append(f'<path class="edge {kind}" d="M{a},{y - 8} H{a + 44} V{y + 10} H{a + 4}" marker-end="url(#arrow)"/>')
            body.append(label(a + 52, y + 5, m["text"], lcls, "left"))
        else:
            end = b - 4 if b > a else b + 4
            body.append(f'<path class="edge {kind}" d="M{a},{y} H{end}" marker-end="url(#arrow)"/>')
            body.append(label((a + b) / 2, y - 7, m["text"], lcls))
    return svg(W, H, claim, "".join(body), "seq")


# ---------- schema: tables, columns, and the foreign keys between them ----------

def schema(d, claim, warnings):
    """Links come from the columns: a column marked `fk table.column` draws an arrow to that table."""
    tables = {t["name"]: t for t in d["tables"]}
    links = []
    for t in d["tables"]:
        for r, col in enumerate(t["columns"]):
            note = col[2] if len(col) > 2 else ""
            if note.startswith("fk "):
                target = note[3:].split(".")[0]
                if target not in tables:
                    fail(f"schema '{claim[:40]}': {t['name']}.{col[0]} points at '{target}', which is not a table")
                links.append({"from": t["name"], "to": target, "row": r})
    if len(tables) > 8:
        warnings.append(f"schema '{claim[:40]}': {len(tables)} tables; show the 8 that matter and name the rest in the caption")
    names = list(tables)
    back, visit = find_returns(names, links, [])
    col, cols, _ = columns(visit, links, back, {})
    head, row_h, gap_x, gap_y = 34, 26, 130, 30
    width = {n: max([len(n) * 9 + 30] + [(len(c[0]) + len(c[1]) + (5 if len(c) > 2 else 0)) * CHAR + 72 for c in tables[n]["columns"]]) for n in names}
    col_w = {c: max(width[n] for n in members) for c, members in cols.items()}
    box, x = {}, 20
    for c, members in cols.items():
        y = 20
        for n in members:
            h = head + row_h * len(tables[n]["columns"])
            box[n] = (x, y, col_w[c], h)
            y += h + gap_y
        x += col_w[c] + gap_x
    W, H = x - gap_x + 20, max(b[1] + b[3] for b in box.values()) + 20
    edges, used = [], {}
    for ln in links:
        sx, sy, sw, sh = box[ln["from"]]
        tx, ty, tw, th = box[ln["to"]]
        y1 = sy + head + row_h * ln["row"] + row_h / 2
        y2 = ty + head / 2
        k = used.setdefault(ln["to"], 0)
        used[ln["to"]] += 1
        if ln["from"] == ln["to"]:
            d_ = f"M{sx + sw},{y1} H{sx + sw + 24} V{y2} H{sx + sw}"
        elif tx > sx:
            cx = tx - 24 - 12 * k
            d_ = f"M{sx + sw},{y1} H{cx} V{y2} H{tx}"
        else:
            cx = sx + sw + 24 + 12 * k
            lane = max(b[1] + b[3] for b in box.values()) + 14 + 12 * k
            H = max(H, lane + 20)
            d_ = f"M{sx + sw},{y1} H{cx} V{lane} H{tx - 24 - 12 * k} V{y2} H{tx}"
        edges.append(f'<path class="edge fk" d="{d_}" marker-end="url(#arrow)"/>')
    shapes = []
    for n, (x, y, w, h) in box.items():
        t = tables[n]
        kind = " new" if t.get("new") else ""
        shapes.append(f'<rect class="node{kind}" x="{x}" y="{y}" width="{w}" height="{h}"/>'
                      f'<rect class="thead" x="{x}" y="{y}" width="{w}" height="{head}"/>'
                      f'<text class="lbl" x="{x + 12}" y="{y + 22}">{e(n)}</text>')
        for r, c in enumerate(t["columns"]):
            cy = y + head + row_h * r
            note = c[2] if len(c) > 2 else ""
            mark = "PK" if note == "pk" else "FK" if note.startswith("fk ") else ""
            shapes.append(f'<line class="trow" x1="{x}" y1="{cy}" x2="{x + w}" y2="{cy}"/>'
                          f'<text class="cname{" key" if mark else ""}" x="{x + 12}" y="{cy + 18}">{e(c[0])}</text>'
                          f'<text class="ctype" x="{x + w - 12}" y="{cy + 18}" text-anchor="end">{e(c[1])}{" · " + mark if mark else ""}</text>')
    return svg(W, H, claim, "".join(edges) + "".join(shapes), "schema")


# ---------- schedule: work over time ----------

def schedule(d, claim, warnings):
    rows = d["rows"]
    day = date.fromisoformat
    start = day(d.get("start") or min(r["from"] for r in rows))
    end = day(d.get("end") or max(r["to"] for r in rows))
    if end <= start:
        fail(f"schedule '{claim[:40]}': end must come after start")
    if len(rows) > 12:
        warnings.append(f"schedule '{claim[:40]}': {len(rows)} rows; more than 12 is hard to read, group them")
    label_w = max(len(r["label"]) for r in rows) * CHAR + 30
    plot_w, row_h, top = 640, 34, 40
    span = (end - start).days
    x_of = lambda dd: label_w + (dd - start).days / span * plot_w
    H = top + len(rows) * row_h + 16
    W = label_w + plot_w + 20
    body = []
    m = date(start.year, start.month, 1)
    while m <= end:
        if m >= start:
            x = x_of(m)
            body.append(f'<line class="grid" x1="{x:.0f}" y1="{top - 6}" x2="{x:.0f}" y2="{H - 10}"/>'
                        f'<text class="elbl" x="{x + 4:.0f}" y="{top - 14}">{m.strftime("%b %Y" if m.month == 1 or m == date(start.year, start.month, 1) else "%b")}</text>')
        m = (m.replace(day=28) + timedelta(days=4)).replace(day=1)
    for i, r in enumerate(rows):
        y = top + i * row_h
        a, b = day(r["from"]), day(r["to"])
        status = r.get("status", "")
        if status not in ("", "done", "late", "new"):
            fail(f"schedule '{claim[:40]}': status '{status}' must be done, late or new")
        x1, x2 = x_of(max(a, start)), x_of(min(b, end))
        body.append(f'<text class="rlbl" x="10" y="{y + 22}">{e(r["label"])}</text>'
                    f'<rect class="bar {status}" x="{x1:.0f}" y="{y + 8}" width="{max(4, x2 - x1):.0f}" height="{row_h - 14}" rx="3"/>')
    if d.get("today"):
        t = day(d["today"])
        if start <= t <= end:
            x = x_of(t)
            body.append(f'<line class="today" x1="{x:.0f}" y1="{top - 6}" x2="{x:.0f}" y2="{H - 10}"/>'
                        f'{label(x, H - 2, "today", "elbl new")}')
            H += 10
    return svg(W, H + 6, claim, "".join(body), "sched")


# ---------- diagram: grid layout, routes that avoid boxes ----------

def _hits(seg, r, pad=4):
    (x1, y1), (x2, y2) = seg
    rx, ry, rw, rh = r[0] - pad, r[1] - pad, r[2] + 2 * pad, r[3] + 2 * pad
    if x1 == x2:
        lo, hi = sorted((y1, y2))
        return rx < x1 < rx + rw and lo < ry + rh and hi > ry
    lo, hi = sorted((x1, x2))
    return ry < y1 < ry + rh and lo < rx + rw and hi > rx


def _clear(points, others):
    segs = list(zip(points, points[1:]))
    return not any(_hits(s, r) for s in segs for r in others)


# More columns than this do not fit a panel at full size, so the layout runs top to bottom instead.
MAX_DIAGRAM_COLS = 4


def place_nodes(d, claim, warnings):
    """Nodes without `col` and `row` get them from the layered layout; a node may pin either one."""
    ids = [n["id"] for n in d["nodes"]]
    for ed in d["edges"]:
        for end in ("from", "to"):
            if ed[end] not in ids:
                sys.exit(f"diagram '{claim[:40]}': edge end '{ed[end]}' is not a node")
    if len(ids) > 9:
        warnings.append(f"diagram '{claim[:40]}': {len(ids)} boxes; above 9 it is probably two diagrams")
    if len(d["edges"]) > 12:
        warnings.append(f"diagram '{claim[:40]}': {len(d['edges'])} arrows; above 12, split it or drop the obvious ones")
    marked = sum(1 for x in d["nodes"] + d["edges"] if x.get("new"))
    if marked > 3:
        warnings.append(f"diagram '{claim[:40]}': {marked} parts marked new; marking only works on the one or two that matter")
    if all("col" in n and "row" in n for n in d["nodes"]):
        return d["nodes"]
    back, visit = find_returns(ids, d["edges"], [])
    pinned = {n["id"]: {k: n[k] for k in ("col", "row") if k in n} for n in d["nodes"]}
    col, cols, _ = columns(visit, d["edges"], back, pinned)
    placed = [{**n, "col": col[n["id"]], "row": cols[col[n["id"]]].index(n["id"])} for n in d["nodes"]]
    widest = max(len(c) for c in cols.values())
    if len(cols) > MAX_DIAGRAM_COLS and len(cols) > widest and not any(pinned.values()):
        placed = [{**n, "col": n["row"], "row": n["col"]} for n in placed]
    return placed


def diagram(d, claim, warnings):
    """Nodes sit on a grid (col, row). Each edge takes the first route that crosses no other box."""
    nodes = {n["id"]: n for n in place_nodes(d, claim, warnings)}
    char, pad, row_h, gap_x, gap_y = 9, 28, 64, 120, 80
    cols = max(n["col"] for n in nodes.values()) + 1
    rows = max(n["row"] for n in nodes.values()) + 1
    col_w = [110] * cols
    for n in nodes.values():
        col_w[n["col"]] = max(col_w[n["col"]], len(n["label"]) * char + pad, len(n.get("sub", "")) * 7.5 + pad)
    for ed in d["edges"]:
        gap_x = max(gap_x, min(len(ed.get("label", "")) * 8 + 40, 260))
    xs = [20 + sum(col_w[:c]) + gap_x * c for c in range(cols)]
    W = xs[-1] + col_w[-1] + 20
    H = 20 + rows * row_h + rows * gap_y

    def box(n):
        return xs[n["col"]], 20 + n["row"] * (row_h + gap_y), col_w[n["col"]], row_h

    pair_count, edges, labels, shapes = {}, [], [], []
    used_bottom = max(box(n)[1] + row_h for n in nodes.values())
    used_right = W
    for ed in d["edges"]:
        a, b = nodes[ed["from"]], nodes[ed["to"]]
        ax, ay, aw, ah = box(a)
        bx, by, bw, bh = box(b)
        others = [box(n) for k, n in nodes.items() if k not in (ed["from"], ed["to"])]
        key = tuple(sorted((ed["from"], ed["to"])))
        k = pair_count.get(key, 0)
        pair_count[key] = k + 1
        off = 24 * k
        acx, acy, bcx, bcy = ax + aw / 2, ay + ah / 2, bx + bw / 2, by + bh / 2
        right = bx > ax
        down = by > ay
        cands = []
        if a["row"] == b["row"]:
            y = acy + off
            cands.append([(ax + aw if right else ax, y), (bx if right else bx + bw, y)])
        if a["col"] == b["col"]:
            x = acx + off
            cands.append([(x, ay + ah if down else ay), (x, by if down else by + bh)])
        if a["row"] != b["row"] and a["col"] != b["col"]:
            cands.append([(ax + aw if right else ax, acy + off), (bcx + off, acy + off), (bcx + off, by if down else by + bh)])
            cands.append([(acx + off, ay + ah if down else ay), (acx + off, bcy + off), (bx if right else bx + bw, bcy + off)])
            gx = (bx - gap_x / 2 if right else bx + bw + gap_x / 2) + off
            cands.append([(ax + aw if right else ax, acy + off), (gx, acy + off), (gx, bcy + off), (bx if right else bx + bw, bcy + off)])
        for lane_y in (max(ay, by) + row_h + gap_y / 2 + off, min(ay, by) - gap_y / 2 + off):
            if 4 < lane_y < H - 4:
                sy = ay + ah if lane_y > ay else ay
                ey = by + bh if lane_y > by else by
                cands.append([(acx + off, sy), (acx + off, lane_y), (bcx + off, lane_y), (bcx + off, ey)])
        pts = next((c for c in cands if _clear(c, others)), None)
        if pts is None:
            pts = cands[0]
            warnings.append(f"diagram '{claim[:40]}': edge {ed['from']}→{ed['to']} crosses a box; move the nodes")
        new = " new" if ed.get("new") else ""
        dpath = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts)
        edges.append(f'<path class="edge{new}" d="{dpath}" marker-end="url(#arrow)"/>')
        used_bottom = max([used_bottom] + [y for _, y in pts])
        if ed.get("label"):
            segs = list(zip(pts, pts[1:]))
            (x1, y1), (x2, y2) = max(segs, key=lambda s: abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1]))
            t = ed["label"]
            w = len(t) * 8 + 12
            if y1 == y2:
                lx, ly = (x1 + x2) / 2 - w / 2, (y1 - 6 if k == 0 else y1 + 20)
            else:
                lx, ly = (x1 + 8 if k == 0 else x1 - w - 8), (y1 + y2) / 2 + 5
            if any(_hits(((lx, ly - 7), (lx + w, ly - 7)), r, 0) for r in [box(n) for n in nodes.values()]):
                warnings.append(f"diagram '{claim[:40]}': label '{t}' overlaps a box; shorten it or move the nodes")
            used_right = max(used_right, lx + w + 12)
            labels.append(f'<rect class="mask" x="{lx:.0f}" y="{ly - 14:.0f}" width="{w}" height="19"/>'
                          f'<text class="elbl{new}" x="{lx + 6:.0f}" y="{ly:.0f}">{e(t)}</text>')
    for n in nodes.values():
        x, y, w, h = box(n)
        kinds = " ".join(k for k in ("new", "store") if n.get(k))
        cy = y + (h / 2 + 5 if not n.get("sub") else h / 2 - 3)
        shapes.append(f'<rect class="node {kinds}" x="{x}" y="{y}" width="{w}" height="{h}"/>'
                      f'<text class="lbl" x="{x + w / 2}" y="{cy}" text-anchor="middle">{e(n["label"])}</text>')
        if n.get("sub"):
            shapes.append(f'<text class="sub" x="{x + w / 2}" y="{y + h / 2 + 16}" text-anchor="middle">{e(n["sub"])}</text>')
    H = used_bottom + 24
    W = used_right
    marker = ('<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
              'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>')
    svg = (f'<svg viewBox="0 0 {W:.0f} {H:.0f}" role="img" aria-label="{e(claim)}" style="min-width:{W * MIN_SCALE:.0f}px;max-width:{W * 1.1:.0f}px">'
           f'{marker}{"".join(edges)}{"".join(labels)}{"".join(shapes)}</svg>')
    return f'<figure class="diagram"><div class="scroll">{svg}</div></figure>'
