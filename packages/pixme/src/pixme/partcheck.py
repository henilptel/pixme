"""Checks that a frame's parts map tells the truth, so outfits built on it are right without anyone looking.

- complete: every opaque pixel has a part.
- honest copies: a pixel that says it shows rest pixel r has r's colour (or r's colour under a light, within
  LIGHT per channel: a screen's glow) and r's part. A wrong source shows up as the wrong colour or part.
- rigid moves: two neighbouring pixels of one part (the crown of the hair counts as its own) that both have sources
  moved the same way, unless one shows a rest pixel shown elsewhere too (a repeat: a neck filled up, a stretched
  row) or they show neighbouring rest pixels. A region shifted by mistake breaks this.
- attached limbs: every hand touches a sleeve or the canvas edge; every sleeve touches the body or the canvas edge.
"""

from __future__ import annotations

from .parts import BODY
from .sdk import Frame

LIGHT = 60  # how far a lit copy may be from its rest colour, per channel


def check_frame(f: Frame, base: Frame, crown: int = 0) -> list[str]:
    """Problems with one tagged frame, each a short sentence with a place. ``crown``: the rows of hair above it move
    on their own (they land a frame late), so they are a layer of their own here."""
    W, H = f.width, f.height
    problems = []
    untagged, wrong_colour, wrong_part, torn = [], [], [], []

    def layer(part, r):
        return "crown" if part == "hair" and r[1] < crown else part

    uses: dict = {}  # a rest pixel shown more than once is a repeat (a neck filled up, a stretched row)
    for y in range(H):
        for x in range(W):
            r = f.tag(x, y)[1]
            if r is not None and f[x, y][3]:
                uses[r] = uses.get(r, 0) + 1

    for y in range(H):
        for x in range(W):
            c = f[x, y]
            if not c[3]:
                continue
            part, r, _ = f.tag(x, y)
            if part == "none":
                untagged.append((x, y))
                continue
            if r is None:
                continue
            b = base[r]
            if not b[3] or max(abs(c[i] - b[i]) for i in range(3)) > LIGHT:
                wrong_colour.append((x, y))
            if base.tag(*r)[0] != part:
                wrong_part.append((x, y))
            for nx, ny in ((x + 1, y), (x, y + 1)):
                p2, r2, _ = f.tag(nx, ny)
                if r2 is None or layer(p2, r2) != layer(part, r):
                    continue
                moved, moved2 = (x - r[0], y - r[1]), (nx - r2[0], ny - r2[1])
                if moved != moved2 and uses[r] == 1 and uses[r2] == 1 and not _stretch(r, r2):
                    torn.append((x, y))
    if untagged:
        problems.append(f"{len(untagged)} px have no part, e.g. at {_at(untagged)}")
    if wrong_colour:
        problems.append(f"{len(wrong_colour)} px say they copy a rest pixel of another colour, e.g. at {_at(wrong_colour)}")
    if wrong_part:
        problems.append(f"{len(wrong_part)} px copy a rest pixel but call it another part, e.g. at {_at(wrong_part)}")
    if torn:
        problems.append(f"{len(torn)} px of one part moved apart from their neighbours, e.g. at {_at(torn)}")
    problems += _attached(f)
    return problems


def _stretch(r, r2) -> bool:
    """Neighbours showing neighbouring rest pixels in a row or column that was repeated (a stretch or a squash)."""
    return abs(r[0] - r2[0]) + abs(r[1] - r2[1]) <= 1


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
                if q[0] in (0, W - 1) or q[1] in (0, H - 1):
                    ok = True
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
    return out


def _at(qs) -> str:
    return " ".join(f"{x},{y}" for x, y in sorted(qs, key=lambda q: (q[1], q[0]))[:4])
