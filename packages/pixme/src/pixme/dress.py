"""Dressing one frame in an outfit, from the frame's parts (pixme.parts): exact lookups, no guessing.

Every pixel of a rendered frame says what it is and which pixel of the rest pose it shows. So:
- a pixel of the body (garment, garment_back, neck) that shows rest pixel r takes the outfit's garment at r, or, where
  the garment is clear, the sprite's under-layer at r (base.under.png: the neck and shoulders without clothes), with
  any light the frame put on it (its colour minus the base's at r: a screen's glow) carried over;
- a sleeve pixel takes the outfit's sleeve colour for its old colour (and position, for patterns);
- the hat moves with the head and goes over everything except what is in front (hands, props, effects, face wear)
  and, if the outfit says so, things worn on the head; hair that the hat covers at rest stays under it in every
  frame, however the hair moves;
- garment pixels where the base has no body (beyond it, or over the hair's ends, as a high collar) move with the
  body: behind everything, and over the hair's ends where they sit as at rest (hair that moved hangs in front).
"""

from __future__ import annotations

from collections import Counter

from .parts import BODY, FRONT, HEAD
from .sdk import CLEAR, Frame, Outfit

BAND = 4  # rows of hair under the hat's lower edge that place it


def offsets(f: Frame, crown: int) -> dict[str, tuple[int, int] | None]:
    """{"head", "crown", "body"}: how far each part group moved from the rest pose in this frame (the commonest
    move of its pixels), or None when none of its pixels show."""
    moves = {"head": Counter(), "crown": Counter(), "body": Counter()}
    for y in range(f.height):
        for x in range(f.width):
            part, src, _ = f.tag(x, y)
            if src is None:
                continue
            group = "body" if part in BODY else "crown" if part == "hair" and src[1] < crown else "head" if part in HEAD else None
            if group:
                moves[group][(x - src[0], y - src[1])] += 1
    out = {k: (min(c.items(), key=lambda t: (-t[1], t[0]))[0] if c else None) for k, c in moves.items()}
    out["head"] = out["head"] or out["crown"]
    return out


def hat_place(f: Frame, o: Outfit, crown: int) -> tuple[int, int] | None:
    """Where the hat goes: the commonest move of the hair it sits on (the BAND rows of hair just above the hat's
    lower edge at rest, where it grips the head). It follows the head through a tilt, and not hair on top that lags
    or stretches."""
    if o.hat is None:
        return None
    rows = [y for y in range(o.hat.height) for x in range(o.hat.width) if o.hat[x, y][3]]
    if not rows:
        return None
    band = max(crown, max(rows) - BAND + 1)  # the rows of hair just under the hat's lower edge
    moves = Counter()
    for y in range(f.height):
        for x in range(f.width):
            part, r, _ = f.tag(x, y)
            if part == "hair" and r is not None and r[1] >= band and o.hat[r][3]:
                moves[(x - r[0], y - r[1])] += 1
    return min(moves.items(), key=lambda t: (-t[1], t[0]))[0] if moves else None


def _lit(new, frame_c, base_c):
    return tuple(max(0, min(255, new[i] + frame_c[i] - base_c[i])) for i in range(3)) + (255,)


def dress(f: Frame, base: Frame, under: Frame | None, o: Outfit, crown: int, sway: int = 0) -> Frame:
    """``f`` (a tagged frame) in outfit ``o``. ``sway``: the hat's swing (-2..2) after the head moved."""
    out = f.copy()
    W, H = f.width, f.height
    moved = offsets(f, crown)
    g = o.garment
    for y in range(H):
        for x in range(W):
            part, r, extra = f.tag(x, y)
            if part in BODY and r is not None and g is not None:  # a hat-only outfit leaves the body as it is
                gc = g[r] if g is not None else CLEAR
                if gc[3]:
                    out.put(x, y, _lit(gc, f[x, y], base[r]), "garment", src=r)
                elif under is not None and under[r][3]:
                    out.put(x, y, _lit(under[r], f[x, y], base[r]), "neck", src=r)
                else:
                    out.put(x, y, CLEAR)
            elif part == "sleeve" and o.dresses_sleeves:
                new = o.sleeve(f[x, y], x, y, extra)
                if new is not None:
                    out.put(x, y, new, "sleeve", extra=extra)
    body = moved["body"]
    if g is not None and body is not None:  # the garment where the base has no body, moved with the body
        for y in range(H):
            for x in range(W):
                if not g[x, y][3] or base.tag(x, y)[0] in BODY:
                    continue
                q = (x + body[0], y + body[1])
                if not (0 <= q[0] < W and 0 <= q[1] < H):
                    continue
                under_it, hr, _ = f.tag(*q)
                # behind the sprite; over the hair's ends where they sit as at rest (relative to the body); hair that
                # moved, as when the head bows, hangs in front
                still_hair = under_it == "hair" and hr is not None and (q[0] - hr[0], q[1] - hr[1]) == body
                if not f[q][3] or under_it == "behind" or still_hair:
                    out.put(q[0], q[1], g[x, y], "garment", src=(x, y))
    head = hat_place(f, o, crown) or moved["head"]
    if o.hat is not None and head is not None:
        hat = o.hat_for(sway).shift(*head)
        rest = o.hat
        bottom = {x: max(y for y in range(H) if hat[x, y][3]) for x in range(W) if any(hat[x, y][3] for y in range(H))}
        for y in range(H):
            for x in range(W):
                part, r, _ = f.tag(x, y)
                if part != "hair" or r is None or hat[x, y][3]:
                    continue
                # hair the hat covers at rest stays under it when it pokes out above the hat's lower edge (a lagging
                # crown); below the edge it is hair that hangs there now (a tilt), and shows
                if (rest[r][3] and y < bottom.get(x, -1)) or (o.hide_hair is not None and r[1] < o.hide_hair):
                    out.put(x, y, CLEAR)
        for y in range(H):
            for x in range(W):
                if hat[x, y][3]:
                    part = f.tag(x, y)[0]
                    if part in FRONT or (part == "worn" and o.worn == "over"):
                        continue
                    out.put(x, y, hat[x, y], "worn")
    return out
