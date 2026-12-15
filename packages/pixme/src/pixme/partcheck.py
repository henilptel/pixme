"""Checks that a frame's parts map tells the truth, so outfits built on it are right without anyone looking.

Failures (the map is wrong):
- complete: every opaque pixel has a part.
- honest copies: a pixel that says it shows rest pixel r has exactly r's colour (unless it is marked lit: a screen's
  glow, Frame.light) and r's part. A wrong source, or a relabelled region, shows up here.

Notes (about the drawing, for a person to look at):
- seams: neighbouring pixels of one part (not hair: strands slide and part) that moved apart, though neither is a
  repeated rest pixel (a neck filled up, a stretched row) nor do they show neighbouring rest pixels. A tilt or a
  turned nose makes a seam on purpose; a region shifted by mistake makes one too.
- attached limbs: every hand touches a sleeve or the canvas edge; every sleeve the body or the canvas edge. A hand
  from nowhere shows up here. And no body pixels walled in by an arm alone: those are holes in a sleeve, which any
  other garment would show.
"""

from __future__ import annotations

from .parts import BODY, LIT
from .sdk import Frame


def check_frame(f: Frame, base: Frame) -> tuple[list[str], list[str]]:
    """(problems, notes) of one tagged frame, each a short sentence with a place."""
    W, H = f.width, f.height
    uses: dict = {}  # a rest pixel shown more than once is a repeat (a neck filled up, a stretched row)
    for y in range(H):
        for x in range(W):
            r = f.tag(x, y)[1]
            if r is not None and f[x, y][3]:
                uses[r] = uses.get(r, 0) + 1
    untagged, wrong_colour, wrong_part, torn = [], [], [], []
    for y in range(H):
        for x in range(W):
            c = f[x, y]
            if not c[3]:
                continue
            part, r, extra = f.tag(x, y)
            if part == "none":
                untagged.append((x, y))
                continue
            if r is None:
                continue
            b = base[r]
            if not b[3] or (extra != LIT and c != b):
                wrong_colour.append((x, y))
            if base.tag(*r)[0] != part:
                wrong_part.append((x, y))
            if part == "hair":
                continue
            for nx, ny in ((x + 1, y), (x, y + 1)):
                p2, r2, _ = f.tag(nx, ny)
                if r2 is None or p2 != part or uses[r] > 1 or uses[r2] > 1:
                    continue
                if (x - r[0], y - r[1]) != (nx - r2[0], ny - r2[1]) and abs(r[0] - r2[0]) + abs(r[1] - r2[1]) > 1:
                    torn.append((x, y))
    problems = []
    if untagged:
        problems.append(f"{len(untagged)} px have no part, e.g. at {_at(untagged)}")
    if wrong_colour:
        problems.append(f"{len(wrong_colour)} px say they copy a rest pixel of another colour, e.g. at {_at(wrong_colour)}")
    if wrong_part:
        problems.append(f"{len(wrong_part)} px copy a rest pixel but call it another part, e.g. at {_at(wrong_part)}")
    notes = [f"a seam: {len(torn)} px moved apart from their neighbours, at {_at(torn)}"] if torn else []
    return problems, notes + _attached(f)


def _attached(f: Frame) -> list[str]:
    W, H = f.width, f.height
    tags = {(x, y): f.tag(x, y)[0] for y in range(H) for x in range(W) if f[x, y][3]}
    out = []
    for part, anchors in (("hand", {"sleeve"}), ("sleeve", BODY | {"hand"})):
        seen = set()
        for q0 in sorted(q for q, p in tags.items() if p == part):
            if q0 in seen:
                continue
            comp, stack, ok = [], [q0], False
            seen.add(q0)
            while stack:
                q = stack.pop()
                comp.append(q)
                ok = ok or q[0] in (0, W - 1) or q[1] in (0, H - 1)
                for i in (-1, 0, 1):
                    for j in (-1, 0, 1):
                        r = (q[0] + i, q[1] + j)
                        p = tags.get(r)
                        if p in anchors:
                            ok = True
                        elif p == part and r not in seen:
                            seen.add(r)
                            stack.append(r)
            if not ok:
                out.append(f"a {part} of {len(comp)} px floats, attached to nothing, at {_at(comp)}")
    seen = set()
    for q0 in sorted(q for q, p in tags.items() if p in BODY):  # body pixels walled in by an arm: holes in a sleeve
        if q0 in seen:
            continue
        comp, stack, walls = [], [q0], set()
        seen.add(q0)
        while stack:
            q = stack.pop()
            comp.append(q)
            for r in ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)):
                p = tags.get(r)
                if p in BODY and r not in seen:
                    seen.add(r)
                    stack.append(r)
                elif p not in BODY:
                    walls.add(p)
        if walls and walls <= {"sleeve", "hand"}:
            out.append(f"{len(comp)} px of the body walled in by an arm: holes in a sleeve (tag them sleeve), at {_at(comp)}")
    return out


def _at(qs) -> str:
    return " ".join(f"{x},{y}" for x, y in sorted(qs, key=lambda q: (q[1], q[0]))[:4])
