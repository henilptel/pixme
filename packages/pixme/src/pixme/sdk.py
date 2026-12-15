"""The API that action generators use.

An action is a short Python file in ``actions/<name>.py`` with a ``build(s)`` function.
``s`` is a :class:`Sprite` (the base picture plus what the manifest says about it);
``build`` returns an :class:`Action` (a list of frames, each held for some ms).

    from pixme.sdk import Action

    def build(s):
        a = Action("blink", loop=False)
        a.hold(s.base, 120)
        f = s.base.copy().fill((19, 24, 10, 3), s.color(25, 29))
        a.hold(f, 90)
        a.hold(s.base, 200)
        return a

Rules the engine relies on:
- Pixels are exact RGBA tuples. Nothing here converts colours.
- Coordinates are whole pixels, x from the left, y from the top. A box is (x, y, w, h).
- Writing a pixel outside the canvas raises :class:`OutsideCanvas`. Moving a whole layer
  (:meth:`Frame.shift`) clips at the canvas edge instead, like a camera.
- Layers are composited without blending: a pixel with alpha > 0 replaces what is under it.
- Every pixel carries a tag: what part it is (skin, hair, a sleeve, a prop, ...) and which pixel of the rest pose
  it shows (see :mod:`pixme.parts`). Copying pixels (paste, shift, split, stack, backfill, copy) copies their tags;
  drawing (``f[x, y] = c``, fill, line, stamp) tags them with ``part=`` (default "prop"). Outfits use the tags.
"""

from __future__ import annotations

import io
import math
import random as _random

from .parts import NAMES, part_id

Color = tuple[int, int, int, int]
Box = tuple[int, int, int, int]

CLEAR: Color = (0, 0, 0, 0)

__all__ = [
    "CLEAR",
    "Action",
    "Frame",
    "Outfit",
    "OutsideCanvas",
    "Sprite",
    "ease_in",
    "ease_in_out",
    "ease_out",
    "hexstr",
    "lag",
    "linear",
    "rgba",
    "tween",
]


class OutsideCanvas(IndexError):
    """A pixel was written outside the canvas."""


def rgba(value: str | tuple) -> Color:
    """'#RRGGBB' or '#RRGGBBAA' (or a 3/4-tuple) -> an (r, g, b, a) tuple."""
    if isinstance(value, tuple):
        return value if len(value) == 4 else (*value, 255)
    h = value.lstrip("#")
    if len(h) not in (6, 8):
        raise ValueError(f"not a colour: {value!r}")
    c = tuple(int(h[i : i + 2], 16) for i in range(0, len(h), 2))
    return c if len(c) == 4 else (*c, 255)


def hexstr(c: Color) -> str:
    """(r, g, b, a) -> '#RRGGBB' (or '#RRGGBBAA' when not fully opaque)."""
    s = "#{:02X}{:02X}{:02X}".format(*c[:3])
    return s if c[3] == 255 else s + f"{c[3]:02X}"


class Frame:
    """A width x height RGBA picture. Mutating methods change it in place and return it."""

    def __init__(self, width: int, height: int, data: bytes | None = None, tags: bytes | None = None):
        self.width, self.height = width, height
        self._px = bytearray(data) if data is not None else bytearray(width * height * 4)
        if len(self._px) != width * height * 4:
            raise ValueError("data does not match the size")
        # per pixel: part id, src x + 1, src y + 1, extra (0 src: drawn, not copied from the rest pose)
        self._tag = bytearray(tags) if tags is not None else bytearray(width * height * 4)
        if len(self._tag) != width * height * 4:
            raise ValueError("tags do not match the size")

    # ---- files (used by the engine; actions get their base from the Sprite) ----
    @classmethod
    def open(cls, path) -> Frame:
        """Load a PNG as exact RGBA bytes (no colour management). Pixels with alpha 0 become CLEAR."""
        from PIL import Image

        with Image.open(path) as im:
            im = im.convert("RGBA")
            f = cls(im.width, im.height, im.tobytes())
        for i in range(3, len(f._px), 4):
            if f._px[i] == 0:
                f._px[i - 3 : i] = b"\0\0\0"
        return f

    def png(self) -> bytes:
        """The frame as PNG bytes (same pixels -> same bytes)."""
        from PIL import Image

        buf = io.BytesIO()
        Image.frombytes("RGBA", (self.width, self.height), bytes(self._px)).save(buf, "PNG")
        return buf.getvalue()

    def tobytes(self) -> bytes:
        return bytes(self._px)

    # ---- pixels ----
    def __getitem__(self, xy) -> Color:
        """f[x, y] -> colour. Outside the canvas reads CLEAR, so neighbour reads need no bounds checks."""
        x, y = xy
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 4
            return tuple(self._px[i : i + 4])
        return CLEAR

    def __setitem__(self, xy, color) -> None:
        """f[x, y] = colour, tagged as a "prop" (use :meth:`put` to say what it is). Raises OutsideCanvas outside
        the canvas."""
        self.put(xy[0], xy[1], color)

    def put(self, x: int, y: int, color, part: str = "prop", src: tuple[int, int] | None = None, extra: int = 0) -> Frame:
        """Set one pixel and its tag: what part it is, and the rest pose's pixel it shows (if it is a copy)."""
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise OutsideCanvas(f"pixel ({x}, {y}) is outside the {self.width}x{self.height} canvas")
        i = (y * self.width + x) * 4
        c = bytes(rgba(color))
        self._px[i : i + 4] = c
        if c[3]:
            sx, sy = (src[0] + 1, src[1] + 1) if src is not None else (0, 0)
            self._tag[i : i + 4] = bytes((part_id(part), sx, sy, extra))
        else:
            self._tag[i : i + 4] = b"\0\0\0\0"
        return self

    def tag(self, x: int, y: int) -> tuple[str, tuple[int, int] | None, int]:
        """(part, the rest pose's pixel it shows or None, extra) of a pixel; ("none", None, 0) when clear."""
        if not (0 <= x < self.width and 0 <= y < self.height):
            return ("none", None, 0)
        p, sx, sy, e = self._tag[(y * self.width + x) * 4 : (y * self.width + x) * 4 + 4]
        return (NAMES.get(p, "none"), (sx - 1, sy - 1) if sx else None, e)

    def retag(self, box: Box | None = None, part: str = "prop", only=None) -> Frame:
        """Tag the opaque pixels inside ``box`` (default: all) as ``part``, keeping their sources. ``only``: a
        function (x, y) -> bool choosing which of them."""
        x0, y0, w, h = box or (0, 0, self.width, self.height)
        pid = part_id(part)
        for y in range(max(y0, 0), min(y0 + h, self.height)):
            for x in range(max(x0, 0), min(x0 + w, self.width)):
                i = (y * self.width + x) * 4
                if self._px[i + 3] and (only is None or only(x, y)):
                    self._tag[i] = pid
        return self

    def _copy_px(self, i: int, src: Frame, j: int) -> None:
        self._px[i : i + 4] = src._px[j : j + 4]
        self._tag[i : i + 4] = src._tag[j : j + 4]

    def __eq__(self, other) -> bool:
        return isinstance(other, Frame) and (self.width, self.height, self._px) == (other.width, other.height, other._px)

    def __hash__(self) -> int:
        return hash((self.width, self.height, bytes(self._px)))

    def copy(self) -> Frame:
        out = Frame(self.width, self.height, self._px, self._tag)
        if hasattr(self, "anchors"):  # a frame from s.move keeps its anchors through copies and drawing on it
            out.anchors = self.anchors
        return out

    def colors(self) -> set[Color]:
        """Every colour with alpha > 0 in the frame."""
        return {c for c in self._iter_colors() if c[3]}

    def _iter_colors(self):
        p = self._px
        for i in range(0, len(p), 4):
            yield (p[i], p[i + 1], p[i + 2], p[i + 3])

    # ---- drawing ----
    def fill(self, box: Box, color, part: str = "prop") -> Frame:
        """Fill the box (x, y, w, h) with one colour."""
        x0, y0, w, h = box
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                self.put(x, y, color, part)
        return self

    def line(self, x0: int, y0: int, x1: int, y1: int, color, part: str = "prop") -> Frame:
        """A 1 px line from (x0, y0) to (x1, y1), both ends included (Bresenham)."""
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x1 > x0 else -1), (1 if y1 > y0 else -1)
        err = dx + dy
        while True:
            self.put(x0, y0, color, part)
            if (x0, y0) == (x1, y1):
                return self
            e2 = 2 * err
            if e2 >= dy:
                err, x0 = err + dy, x0 + sx
            if e2 <= dx:
                err, y0 = err + dx, y0 + sy

    def stamp(self, x: int, y: int, art: list[str], colors: dict, mirror: float | None = None, part: str = "prop", extra: int = 0) -> Frame:
        """Draw ASCII art with its top-left at (x, y). Characters not in ``colors`` (e.g. '.') are skipped.

        A ``colors`` value is a colour, or a function (x, y) -> colour of the pixel it lands on, for colours
        that vary per pixel: ``{"L": lambda x, y: s.base[x, 24]}`` keeps each column's own lash colour.
        ``mirror=30.5`` flips the art around that x (draw the left eye, mirror it for the right one).

        f.stamp(48, 4, ["###", "..#", "###"], {"#": s.color(20, 26)})
        """
        for j, row in enumerate(art):
            for i, ch in enumerate(row):
                if ch in colors:
                    px, py = x + i, y + j
                    if mirror is not None:
                        px = round(2 * mirror) - px
                    c = colors[ch]
                    self.put(px, py, c(px, py) if callable(c) else c, part, extra=extra)
        return self

    def paste(self, src: Frame, box: Box | None = None, dx: int = 0, dy: int = 0) -> Frame:
        """Copy the pixels of ``src`` inside ``box`` (default: all) here, moved by (dx, dy). Copies CLEAR too."""
        x0, y0, w, h = box or (0, 0, src.width, src.height)
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                tx, ty = x + dx, y + dy
                if not (0 <= tx < self.width and 0 <= ty < self.height):
                    raise OutsideCanvas(f"pixel ({tx}, {ty}) is outside the {self.width}x{self.height} canvas")
                if 0 <= x < src.width and 0 <= y < src.height:
                    self._copy_px((ty * self.width + tx) * 4, src, (y * src.width + x) * 4)
                else:
                    self.put(tx, ty, CLEAR)
        return self

    def backfill(self, box: Box, from_row: int) -> Frame:
        """Inside ``box``, every CLEAR pixel takes the colour at (x, from_row).

        Use it to put the neck behind the head, so a moved head never leaves a hole.
        """
        x0, y0, w, h = box
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                if self[x, y][3] == 0 and 0 <= x < self.width and 0 <= y < self.height and 0 <= from_row < self.height:
                    self._copy_px((y * self.width + x) * 4, self, (from_row * self.width + x) * 4)
        return self

    # ---- layers ----
    def split(self, *boxes: Box) -> tuple[Frame, Frame]:
        """(inside, outside): two layers, the pixels inside any of the boxes and the rest.

        head, body = s.base.split(s.rows(0, 40), (26, 40, 11, 1))
        """
        inside, outside = Frame(self.width, self.height), self.copy()
        for x0, y0, w, h in boxes:
            for y in range(max(y0, 0), min(y0 + h, self.height)):
                for x in range(max(x0, 0), min(x0 + w, self.width)):
                    i = (y * self.width + x) * 4
                    inside._copy_px(i, self, i)
                    outside.put(x, y, CLEAR)
        return inside, outside

    def shift(self, dx: int = 0, dy: int = 0, fill: bool | str = False) -> Frame:
        """A new frame with the content moved by (dx, dy); content moved past the canvas edge is cut.

        fill: rows or columns that the shift leaves empty inside the layer's own span repeat the layer's
        edge row or column (the body moves up 1 and its bottom row repeats; a hair layer moves up 1 and
        its last row stretches into the gap). fill="y" fills rows only, fill="x" columns only, True both.
        """
        if fill not in (False, True, "x", "y"):
            raise ValueError(f'fill must be False, True, "x" or "y", got {fill!r}')
        fill_x, fill_y = fill in (True, "x"), fill in (True, "y")
        out = Frame(self.width, self.height)
        if fill:
            top, bottom, left, right = self._span()
        for y in range(self.height):
            sy = y - dy
            if fill_y and top <= y <= bottom:
                sy = min(max(sy, top), bottom)
            for x in range(self.width):
                sx = x - dx
                if fill_x and left <= x <= right:
                    sx = min(max(sx, left), right)
                if 0 <= sx < self.width and 0 <= sy < self.height:
                    out._copy_px((y * self.width + x) * 4, self, (sy * self.width + sx) * 4)
        return out

    def _span(self) -> tuple[int, int, int, int]:
        """(top, bottom, left, right) of the opaque pixels; an empty frame gives an empty span."""
        ys, xs = [], []
        for y in range(self.height):
            for x in range(self.width):
                if self._px[(y * self.width + x) * 4 + 3]:
                    ys.append(y)
                    xs.append(x)
        if not ys:
            return (0, -1, 0, -1)
        return (min(ys), max(ys), min(xs), max(xs))

    @staticmethod
    def stack(*layers: Frame) -> Frame:
        """Composite layers bottom to top. A pixel with alpha > 0 replaces the one below (no blending)."""
        out = layers[0].copy()
        for layer in layers[1:]:
            q = layer._px
            for i in range(0, len(q), 4):
                if q[i + 3]:
                    out._copy_px(i, layer, i)
        return out


class Sprite:
    """What an action's ``build(s)`` gets: the base frame and facts from sprite.json.

    s.base      a fresh copy of base.png for this action (copy it before editing a frame you keep)
    s.width, s.height
    s.palette   the allowed colours (from the base when the manifest says "auto")
    s.accents   the extra colours the manifest declares
    s.hints     the manifest's hints dict (eye and mouth boxes, the visible box, ...), may be empty
    s.torso()   a plain top's silhouette (for outfits): shoulders sloping from the neck, not the old garment's shape
    """

    def __init__(self, base: Frame, palette: list[Color], accents: list[Color], hints: dict, action: str = "", poses=None):
        self.base = base
        self.width, self.height = base.width, base.height
        self.palette, self.accents, self.hints = palette, accents, hints
        self.action = action
        self._poses = poses  # name -> Action, set by the engine: another action of this sprite, built fresh

    def pose(self, action: str, i: int) -> Frame:
        """Frame ``i`` (in play order; -1 is the last) of another action of this sprite, as a new frame.

        Build new poses from finished ones: take a part with ``paste`` (``f.paste(s.pose("celebrate", 3), box)``)
        instead of drawing it again, so a smile or a closed eye is the same pixels everywhere. The other action is
        built fresh from its source, so it is always current; an action may not borrow from itself, directly or
        through others.
        """
        if self._poses is None:
            raise ValueError("s.pose() works inside pixme render and pixme check")
        frames = self._poses(action).frames
        if not -len(frames) <= i < len(frames):
            raise IndexError(f"{action} has {len(frames)} frames; there is no frame {i}")
        return frames[i][0].copy()

    def move(
        self,
        face: Frame | None = None,
        head: tuple[int, int] = (0, 0),
        crown: tuple[int, int] | None = None,
        body: tuple[int, int] = (0, 0),
    ) -> Frame:
        """A frame with the head of ``face`` (default the base) moved by ``head``, the top of the hair (rows above
        ``hints.crown``) by ``crown`` (default: with the head; give the head's previous offset for hair that lands a
        frame late, see ``lag``) and the body by ``body``. Needs hints.head and hints.neck.

        The frame remembers these offsets, so ``a.hold(frame, ms)`` records them as the frame's anchors, which
        outfits use to dress it. A frame built another way can name them: ``a.hold(frame, ms, head=(0, 1))``.
        """
        crown = head if crown is None else crown
        whole, body_l, _ = self.layers(face)
        face_l, _, top = self.layers(face, crown=int(self.hints.get("crown", 0)))
        b = body_l.shift(*body, fill="y") if body != (0, 0) else body_l
        out = Frame.stack(b, whole.shift(*crown), face_l.shift(*head), top.shift(*crown))
        out.anchors = (tuple(head), tuple(crown), tuple(body))
        return out

    def torso(self, top: int | None = None) -> set[tuple[int, int]]:
        """The pixels of a plain top's silhouette, from row ``top`` down: shoulders that slope out from the neck
        (``hints.neck``) to the arms, then as wide as the base. Not the base's own outline, which is the old
        garment's (a hood makes wide, bulky shoulders). ``top`` defaults to the neck's foot, one neck-height below
        the neck box. Paint a garment inside it and remove the base's body outside it."""
        if "neck" not in self.hints:
            raise ValueError("torso needs hints.neck in sprite.json")
        nx, ny, nw, nh = self.hints["neck"]
        top = ny + 2 * nh - 1 if top is None else top
        rows = {}
        for y in range(top, self.height):
            xs = [x for x in range(self.width) if self.base[x, y][3]]
            if xs:
                rows[y] = (min(xs), max(xs))
        widest = max(hi - lo for lo, hi in rows.values())
        arm = next((y for y in sorted(rows) if y >= top + 3 and rows[y][1] - rows[y][0] >= 0.85 * widest), top + 3)
        out = set()
        for y, (lo, hi) in rows.items():
            if y < arm:  # the shoulders: fast out from the neck, then rounding into the arm (ease out)
                t = (y - top) / (arm - top)
                e = 1 - (1 - t) ** 2
                lo = round(nx - e * (nx - rows.get(arm, (lo, hi))[0]))
                hi = round(nx + nw - 1 + e * (rows.get(arm, (lo, hi))[1] - (nx + nw - 1)))
            out |= {(x, y) for x in range(lo, hi + 1)}
        return out

    def color(self, x: int, y: int, expect: str | None = None) -> Color:
        """The base colour at (x, y). With ``expect='#F0E6DD'`` a changed base fails loudly instead of drifting."""
        c = self.base[x, y]
        if expect is not None and c != rgba(expect):
            raise ValueError(f"base colour at ({x}, {y}) is {hexstr(c)}, expected {expect}")
        return c

    def rows(self, y0: int, y1: int) -> Box:
        """The box covering rows y0 .. y1-1, full width."""
        return (0, y0, self.width, y1 - y0)

    def layers(self, frame: Frame | None = None, crown: int = 0) -> tuple[Frame, Frame, Frame]:
        """(head, body, crown): ``frame`` (default the base) cut by ``hints.head`` (a box or a list of boxes).

        The body has the neck backfilled (``hints.neck``, from the row below it), so a moved head leaves no
        hole. ``crown=9`` takes rows 0..8 of the head out into the third layer, for hair that moves late;
        with 0 the crown is empty. Stack them as ``Frame.stack(body, head, crown)``.
        """
        if "head" not in self.hints or "neck" not in self.hints:
            raise ValueError("s.layers() needs hints.head and hints.neck in sprite.json")
        boxes = self.hints["head"]
        boxes = boxes if isinstance(boxes[0], list | tuple) else [boxes]
        head, body = (frame or self.base).split(*boxes)
        nx, ny, nw, nh = self.hints["neck"]
        body.backfill((nx, ny, nw, nh), ny + nh)
        top, head = head.split(self.rows(0, crown))
        return head, body, top

    def random(self, seed: int = 0) -> _random.Random:
        """A seeded RNG: the same action and seed always give the same numbers."""
        return _random.Random(f"{self.action}:{seed}")


class Action:
    """An animation: frames in order, each held for some ms."""

    def __init__(self, name: str, loop: bool = False, notes: str = "", after: str = "", outfits: list[str] | None = None):
        """``after="sleep"``: a one-shot that starts from the sleep pose. Its first frame is that action's
        last frame instead of the base; it still ends on the base.
        ``outfits=["santa"]``: an action drawn already wearing those outfits; it is shown only with them."""
        self.name, self.loop, self.notes, self.after = name, loop, notes, after
        self.outfits = list(outfits or [])
        self.frames: list[tuple[Frame, int]] = []
        self.anchors: list[tuple | None] = []  # per frame: (head, crown, body) offsets, or None (pixme render finds them)

    def hold(
        self,
        frame: Frame,
        ms: int,
        head: tuple[int, int] | None = None,
        crown: tuple[int, int] | None = None,
        body: tuple[int, int] | None = None,
    ) -> Action:
        """Append a snapshot of ``frame``, shown for ``ms`` milliseconds.

        head, crown, body: where the head, the top of the hair and the body are in this frame, as offsets from the
        base (the frame's anchors). A frame from ``s.move`` knows them; give them for a frame you moved another way;
        leave them out and pixme render finds them. ``crown`` defaults to ``head``, ``body`` to (0, 0).
        """
        if head is None and crown is None and body is None:
            known = getattr(frame, "anchors", None)
        else:
            h = head if head is not None else (0, 0)
            known = (tuple(h), tuple(crown if crown is not None else h), tuple(body if body is not None else (0, 0)))
        self.frames.append((frame.copy(), ms))
        self.anchors.append(known)
        return self


class Outfit:
    """Clothes for every action of a sprite: what ``outfits/<name>.py``'s ``build(s)`` returns. pixme outfit puts
    it on every frame, using the frame's anchors, without redrawing the action.

    hat         a Frame: the head piece drawn on the base at rest (clear everywhere else); it moves with the head
    swing       {offset: Frame}: variants of the hat for a head that just moved (offset -2..2, + when the head moved
                left or up): a pompom or a tassel that swings behind the move. Missing offsets use ``hat``.
    clothes     a Frame: the new clothes drawn on the base at rest, over the whole body; they replace the base's body
                wherever a frame still shows it
    recolor     {old colour: new}: the old clothes' fill colours wherever they show outside the base's body (a
                raised sleeve, which comes in from the canvas edge), and lone details of a prop colour inside a sleeve.
                List the fill shades, not the outline colours the face and hands share. A new colour may be a function
                ``(x, y) -> colour`` of the frame pixel it lands on: a pattern on the sleeve (stripes, checks).
    props       colours that belong to props, never to clothes (a laptop's metal): an old-clothes pixel touching one
                is the prop's edge
    remove      a Frame: where its pixels are opaque, the base's body is taken away (the old clothes' shape the new
                ones do not have, such as a hood): clear wherever a frame still shows the base there
    tinted      colours of the body seen through a tint (a screen's glow): the clothes get the same tint there.
                "auto" (the default): any colour the base does not have that is within 40 of the base's colour there
    skin        the sprite's skin colours: clothes are not drawn over skin next to something in front of the body,
                and skin is never mistaken for hair
    behind_hat  {action: colours}: things an action puts on the head that the hat goes over (a headphones' band)
    hide_hair   a row of the base: the hair above it that the hat does not cover is hidden, as if the hat squashed
                it; so a hat can be narrower than the hair (a tall cone). None (the default): all the hair shows.
    leave_out   {action: why}: actions not shown with this outfit
    """

    def __init__(
        self,
        name: str,
        notes: str = "",
        hat: Frame | None = None,
        swing: dict | None = None,
        clothes: Frame | None = None,
        remove: Frame | None = None,
        recolor: dict | None = None,
        props=(),
        tinted="auto",
        skin=(),
        behind_hat: dict | None = None,
        hide_hair: int | None = None,
        leave_out: dict | None = None,
    ):
        self.name, self.notes = name, notes
        self.hat = hat.copy() if hat is not None else None
        self.swing = {int(k): v.copy() for k, v in (swing or {}).items()}
        self.clothes = clothes.copy() if clothes is not None else None
        self.remove = remove.copy() if remove is not None else None
        self.recolor = {rgba(k): v if callable(v) else rgba(v) for k, v in (recolor or {}).items()}
        self.props = {rgba(c) for c in props}
        self.tinted = "auto" if tinted == "auto" else {rgba(c) for c in tinted}
        self.skin = {rgba(c) for c in skin}
        self.behind_hat = {a: {rgba(c) for c in cs} for a, cs in (behind_hat or {}).items()}
        self.hide_hair = None if hide_hair is None else int(hide_hair)
        self.left_out = dict(leave_out or {})

    def hat_for(self, offset: int) -> Frame:
        return self.swing.get(offset, self.hat)

    def sleeve(self, old, x: int, y: int) -> tuple:
        """The new colour for an old-clothes pixel at (x, y) of a frame."""
        v = self.recolor[old]
        return rgba(v(x, y)) if callable(v) else v


# ---- timing ----
def linear(t: float) -> float:
    return t


def ease_in(t: float) -> float:
    return t * t


def ease_out(t: float) -> float:
    return 1 - (1 - t) * (1 - t)


def ease_in_out(t: float) -> float:
    return (1 - math.cos(math.pi * t)) / 2


def tween(a: int, b: int, n: int, ease=ease_in_out) -> list[int]:
    """n whole-pixel values from a to b (both included), spaced by ``ease``. tween(0, 3, 4) -> [0, 1, 2, 3]."""
    if n == 1:
        return [b]
    return [round(a + (b - a) * ease(i / (n - 1))) for i in range(n)]


def lag(offsets: list[tuple[int, int]], loop: bool = False, start: tuple[int, int] = (0, 0), max_step: int = 1):
    """Follow-through: each frame gets the previous frame's offset, kept within ``max_step`` px of its own.

    Give it the head's (dx, dy) per frame; use the result for the hair. The first frame follows
    ``start`` (one-shots) or the last frame (loops).

    lag([(0, -1), (0, 0), (0, 1), (0, 2)]) -> [(0, 0), (0, -1), (0, 0), (0, 1)]
    """
    prev = offsets[-1] if loop and offsets else start
    out = []
    for dx, dy in offsets:
        out.append((min(max(prev[0], dx - max_step), dx + max_step), min(max(prev[1], dy - max_step), dy + max_step)))
        prev = (dx, dy)
    return out
