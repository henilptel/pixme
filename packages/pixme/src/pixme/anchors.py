"""Anchors: where the head, the top of the hair and the body sit in a frame, as offsets from the base.

Every rendered frame gets one: (head dx, dy, crown dx, dy, body dx, dy), or None for a part that is out of the frame.
Outfits use them to put a hat on the head and clothes on the body of every frame, without redrawing anything.

An action can say them (``a.hold(frame, ms, head=(0, 1), crown=(0, 0))``, or build the frame with ``s.move``); for a
frame it does not, pixme render finds them by matching the base's parts against the frame, exact pixel by pixel,
and stores them in sprite.json, so the same frame always gets the same anchor.

The parts come from the sprite's hints:
- crown: the head boxes' rows above ``hints.crown`` (the hair that lands a frame late); without it, the head's.
- head:  the head boxes' rows from ``hints.crown`` down to just above the eyes (``hints.eyes``): hair and brow, the
         part of the head an expression never changes. Without eyes, the top 40% of the head.
- body:  ``hints.body`` if given, else the rows below the neck (``hints.neck``) from one neck-height down.
"""

from __future__ import annotations

import io

from PIL import Image, ImageChops

GOOD = 0.85  # a match at least this good ends the search
TRUST = 0.5  # below this the part is not anywhere an offset puts it (covered, out of the frame): no anchor
NEAR_COLOUR = 40  # "close": every channel within this, as when a screen's glow tints the clothes
MIN_VISIBLE = 40  # fewer base pixels than this on the canvas: the part is out of the frame
NEAR = [(dx, dy) for dy in range(-4, 7) for dx in range(-4, 5)]  # tried first: the moves an expression makes
PARTS = ("head", "crown", "body")


def _boxes(v):
    return v if v and isinstance(v[0], list | tuple) else [v]


def part_rows(hints: dict, height: int) -> dict[str, tuple[int, int] | None]:
    """{part: (first row, row after the last)} for the parts the hints allow; None when they do not."""
    if "head" not in hints or "neck" not in hints:
        return {p: None for p in PARTS}
    heads = _boxes(hints["head"])
    top = min(b[1] for b in heads)
    bottom = max(b[1] + b[3] for b in heads)
    crown = int(hints.get("crown", 0))
    eyes = [b[1] for b in _boxes(hints["eyes"])] if hints.get("eyes") else []
    head_end = min(eyes) - 1 if eyes else crown + max(1, round((bottom - crown) * 0.4))
    nx, ny, nw, nh = hints["neck"]
    if hints.get("body"):
        bx, by, bw, bh = hints["body"]
        body = (by, by + bh)
    else:
        body = (min(height - 1, ny + 2 * nh), height)
    return {
        "crown": (top, crown) if crown > top else None,
        "head": (max(top, crown), head_end),
        "body": body,
    }


class Matcher:
    """Finds anchors in frames of one sprite. Deterministic: the same frame always gives the same anchors."""

    def __init__(self, base: Image.Image, hints: dict):
        self.base = base.convert("RGBA")
        self.w, self.h = self.base.size
        self.rows = part_rows(hints, self.h)
        heads = _boxes(hints["head"]) if "head" in hints else []
        self.parts = {}
        for p, r in self.rows.items():
            if r is None:
                continue
            y0, y1 = r
            img = Image.new("RGBA", self.base.size, (0, 0, 0, 0))
            if p == "body":
                img.paste(self.base.crop((0, y0, self.w, y1)), (0, y0))
            else:  # only what is inside the head boxes
                src = self.base.load()
                q = img.load()
                for y in range(y0, y1):
                    for x in range(self.w):
                        if any(bx <= x < bx + bw and by <= y < by + bh for bx, by, bw, bh in heads):
                            q[x, y] = src[x, y]
            self.parts[p] = img
        if self.rows.get("body") and "neck" in hints:  # the body from the neck down: still on the canvas when the
            nx, ny, nw, nh = hints["neck"]  # body has sunk so low that the usual rows are below it
            self.low = Image.new("RGBA", self.base.size, (0, 0, 0, 0))
            self.low.paste(self.base.crop((0, ny + nh, self.w, self.h)), (0, ny + nh))
        else:
            self.low = None
        self.far = [(dx, dy) for dy in range(-6, self.h + 1) for dx in range(-4, 5)]  # a sprite moved a long way
        neck = hints.get("neck")
        self.out_after = 2 * neck[3] if neck else self.h // 8  # the head moved this far down: the body has left

    def _shift(self, img, dx, dy):
        out = Image.new("RGBA", img.size, (0, 0, 0, 0))
        w, h = img.size
        out.alpha_composite(img.crop((max(0, -dx), max(0, -dy), w - max(0, dx), h - max(0, dy))), (max(0, dx), max(0, dy)))
        return out

    def _score(self, frame, part, dx, dy):
        moved = self._shift(part, dx, dy)
        mask = moved.getchannel("A").point(lambda a: 255 if a else 0)
        visible = mask.histogram()[255]
        if visible < MIN_VISIBLE:
            return 0.0, visible
        r, g, b, a = ImageChops.difference(frame, moved).split()
        most = ImageChops.lighter(ImageChops.lighter(r, g), ImageChops.lighter(b, a))
        wrong = ImageChops.multiply(most.point(lambda v: 255 if v else 0), mask).histogram()[255]
        far = ImageChops.multiply(most.point(lambda v: 255 if v > NEAR_COLOUR else 0), mask).histogram()[255]
        return 1 - (wrong + far) / (2 * visible), visible

    def find(self, frame: Image.Image, part: str) -> tuple[int, int] | None:
        """The offset of one part: the best match (exact pixels count most, close ones half), ties to the smallest
        move; near offsets first, all of them only if nothing near is good. None if it is out of the frame."""
        img = self.parts.get(part)
        if img is None:
            return None
        best = None
        for cands in (NEAR, self.far):
            for dx, dy in cands:
                s, vis = self._score(frame, img, dx, dy)
                if vis < MIN_VISIBLE and part == "body" and self.low is not None:
                    s, vis = self._score(frame, self.low, dx, dy)
                if vis < MIN_VISIBLE:
                    continue
                key = (round(s, 4), -(abs(dx) + abs(dy)))
                if best is None or key > best[0]:
                    best = (key, dx, dy, s)
            if best and best[3] >= GOOD:
                break
        if best is None or best[3] < TRUST:
            return None
        return (best[1], best[2])

    def frame(self, png: bytes) -> dict:
        im = Image.open(io.BytesIO(png)).convert("RGBA")
        found = {p: self.find(im, p) for p in PARTS}
        if found["crown"] is None and "crown" not in self.parts:
            found["crown"] = found["head"]
        return found

    def settle(self, found: list[dict]) -> list[dict]:
        """One action's anchors: a part missing in a frame (covered by a prop, say) takes the nearest frame's, earlier
        first; a body covered in every frame (behind a laptop) is taken as unmoved; a part is left out (None) when the
        whole sprite has moved out of the frame. A head the hair covers takes the crown's, and the other way round."""
        out = [dict(f) for f in found]
        for f in out:
            f["head"] = f["head"] or f["crown"]
            f["crown"] = f["crown"] or f["head"]
        for p in PARTS:
            have = [i for i, f in enumerate(found) if f[p]]
            for i, f in enumerate(out):
                if f[p] or self._gone(out[i]):
                    continue
                if have:
                    j = min(have, key=lambda k: (abs(k - i), k > i))
                    f[p] = found[j][p]
                elif p == "body":
                    f[p] = (0, 0)
        return out

    def _gone(self, a: dict) -> bool:
        h = a["head"] or a["crown"]
        return h is None or h[1] > self.out_after


def flat(a: dict) -> list:
    """[hx, hy, cx, cy, bx, by], None for a part out of the frame: how sprite.json stores one frame's anchors."""
    return [v for p in PARTS for v in (a[p] if a[p] else (None, None))]


def unflat(v: list) -> dict:
    return {p: (None if v[2 * i] is None else (v[2 * i], v[2 * i + 1])) for i, p in enumerate(PARTS)}
