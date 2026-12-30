"""Split a checked model into its parts: one small map for each thing that moves.

A model of a hospital has thousands of situations, and one map of them all cannot be read. Each part
(a patient, a bed, a bill) has only a few boxes, so this draws the parts instead. A situation is one
box for each part. An arrow on a part's map is there only if a real step makes that move.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "show-me" / "scripts"))
from graph_layout import columns, find_returns  # noqa: E402

MOST_BOXES = 60  # above this a part is a counter, not something to draw
MOST_REASONS = 3


def words(value):
    """A model value as a reader would write it."""
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if value is None:
        return "None"
    if isinstance(value, dict):
        return ", ".join(f"{k}: {words(v)}" for k, v in value.items()) or "None"
    if isinstance(value, (list, tuple, set)):
        return ", ".join(words(v) for v in value) or "None"
    return str(value)


def reading_order(boxes, moves, starts):
    """Boxes from the start of the part's life to its end, so most arrows point down."""
    links = [{"from": a, "to": b} for a, b in moves]
    back, visit = find_returns(boxes, links, [b for b in boxes if b in starts])
    col, _, _ = columns(visit, links, back, {})
    return sorted(boxes, key=lambda b: (col[b], visit.index(b)))


def split(spec):
    """One map for each name in the spec.

    `situations` holds one box for each part, in the order of `names`. `moves` holds [from, to, step]
    with the positions of two situations, and `starts` holds positions. `whole` is false when these
    are only the paths to the problems, and then nothing is said about when a step can happen.
    """
    names = spec["names"]
    paths = [[tuple(story["boxes"]), *(tuple(s["boxes"]) for s in story["steps"])] for story in spec["stories"]]
    situations = list(dict.fromkeys([*map(tuple, spec["situations"]), *(b for path in paths for b in path)]))
    place = {b: i for i, b in enumerate(situations)}
    given = [place[tuple(b)] for b in spec["situations"]]
    moves = {(given[a], given[b], step) for a, b, step in spec["moves"]}
    for story, path in zip(spec["stories"], paths):
        moves |= {(place[a], place[b], s["text"]) for a, b, s in zip(path, path[1:], story["steps"])}
    # A set of situations is one whole number with a bit for each, so the sets below stay fast.
    where = [{} for _ in names]  # part -> box -> the situations with the part in that box
    for i, boxes in enumerate(situations):
        for p, box in enumerate(boxes):
            where[p].setdefault(box, []).append(i)
    where = [{box: bits(ids, len(situations)) for box, ids in part.items()} for part in where]
    found = [{} for _ in names]  # part -> (from, to) -> step -> the situations it can happen in
    for i, j, step in sorted(moves):
        for p, (a, b) in enumerate(zip(situations[i], situations[j])):
            if a != b:
                found[p].setdefault((a, b), {}).setdefault(step, []).append(i)
    parts = []
    for p, name in enumerate(names):
        boxes, links = list(where[p]), found[p]
        total = len(boxes)
        if total > MOST_BOXES:
            keep = {b[p] for path in paths for b in path}
            boxes = [b for b in boxes if b in keep]
            links = {k: v for k, v in links.items() if k[0] in keep and k[1] in keep}
        first = {situations[given[i]][p] for i in spec["starts"]}
        boxes = reading_order(boxes, links, first)
        at = {b: i for i, b in enumerate(boxes)}
        parts.append({
            "name": name, "boxes": boxes, "total": total,
            "starts": sorted(at[b] for b in first if b in at),
            "moves": [{"from": at[a], "to": at[b],
                       "steps": [{"text": step, "while": reasons(names, p, where, a, bits(ids, len(situations))) if spec["whole"] else []}
                                 for step, ids in steps.items()]}
                      for (a, b), steps in sorted(links.items(), key=lambda kv: (at[kv[0][0]], at[kv[0][1]]))]})
    return parts


def bits(ids, size):
    held = bytearray(size // 8 + 1)
    for i in ids:
        held[i >> 3] |= 1 << (i & 7)
    return int.from_bytes(held, "little")


def reasons(names, p, where, box, happens):
    """What the other parts must be for a step to leave this box: the fewest parts that tell apart
    the situations where it happens from the ones where it does not."""
    here = where[p][box]
    cannot, out = here & ~happens, []
    while cannot and len(out) < MOST_REASONS:
        best = None
        for q, name in enumerate(names):
            if q == p:
                continue
            seen = [b for b, ids in where[q].items() if ids & here]
            needed = [b for b in seen if where[q][b] & happens]
            left = cannot
            for b in seen:
                if b not in needed:
                    left &= ~where[q][b]
            rank = (bin(left).count("1"), len(needed))
            if left != cannot and (best is None or rank < best[0]):
                others = [b for b in seen if b not in needed]
                short = {"part": name, "not": True, "boxes": others} if len(others) < len(needed) else {"part": name, "not": False, "boxes": needed}
                best = (rank, left, short)
        if best is None:
            break
        cannot = best[1]
        out.append(best[2])
    return out
