"""Reading and writing parts maps, and proposing the rest pose's parts.

A map is a PNG the size of its frame: R the part id, G the source x + 1, B the source y + 1 (0: drawn, not a copy
of the rest pose), A 255 - extra; clear pixels are (0, 0, 0, 0). ``base.parts.png`` is the rest pose's own map
(every pixel's source is itself); ``frames/<action>/NN.map.png`` sits beside each frame.
"""

from __future__ import annotations

import io
from pathlib import Path

from .parts import MAX_SIDE
from .sdk import Frame

BASE_PARTS = "base.parts.png"


def map_png(f: Frame) -> bytes:
    """The frame's tags as map PNG bytes (same tags -> same pixels)."""
    from PIL import Image

    if max(f.width, f.height) > MAX_SIDE:
        raise ValueError(f"parts maps need canvases up to {MAX_SIDE} px; this one is {f.width}x{f.height}")
    t = bytearray(f._tag)
    for i in range(0, len(t), 4):
        if f._px[i + 3]:
            t[i + 3] = 255 - t[i + 3]
        else:
            t[i : i + 4] = b"\0\0\0\0"
    buf = io.BytesIO()
    Image.frombytes("RGBA", (f.width, f.height), bytes(t)).save(buf, "PNG")
    return buf.getvalue()


def read_tags(path: Path | io.BytesIO, width: int, height: int) -> bytes:
    """A map PNG back to tag bytes."""
    from PIL import Image

    with Image.open(path) as im:
        im = im.convert("RGBA")
        if im.size != (width, height):
            raise ValueError(f"{path}: the map is {im.width}x{im.height}, its frame {width}x{height}")
        t = bytearray(im.tobytes())
    for i in range(0, len(t), 4):
        t[i + 3] = 255 - t[i + 3] if t[i] else 0
    return bytes(t)


def with_tags(f: Frame, tags: bytes) -> Frame:
    return Frame(f.width, f.height, f.tobytes(), tags)


def base_frame(root: Path, base_file: str) -> Frame:
    """The base with its parts (from base.parts.png when the sprite has one), every pixel its own source."""
    base = Frame.open(root / base_file)
    parts = root / BASE_PARTS
    if parts.is_file():
        return with_tags(base, read_tags(parts, base.width, base.height))
    return base


def propose(base: Frame, hints: dict) -> Frame:
    """The rest pose's parts, proposed from the hints and colours, for a person to check once (pixme parts).

    skin: colours near the middle of the face; features: inside the eye, brow, mouth and cheek boxes, and what the
    face encloses; outline: dark pixels against the face or neck skin; hair: the rest of the head boxes; garment:
    the rest of the body. Every pixel's source is itself.
    """
    W, H = base.width, base.height

    def boxes(v):
        return v if v and isinstance(v[0], list | tuple) else [v] if v else []

    def inside(b, x, y):
        return b[0] <= x < b[0] + b[2] and b[1] <= y < b[1] + b[3]

    def luma(c):
        return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]

    head = {(x, y) for y in range(H) for x in range(W) if any(inside(b, x, y) for b in boxes(hints["head"]))}
    opaque = [(x, y) for y in range(H) for x in range(W) if base[x, y][3]]
    eyes, mouth = boxes(hints["eyes"]), boxes(hints["mouth"])
    cx = round(sum(b[0] + b[2] / 2 for b in eyes) / len(eyes))
    probe = [(cx + dx, y) for y in range(eyes[0][1] + eyes[0][3] + 1, mouth[0][1] - 1) for dx in range(-3, 4)]
    skin_cols = {base[q] for q in probe if luma(base[q]) > 170}

    def near_skin(c):
        return any(max(abs(c[i] - s[i]) for i in range(3)) <= 28 for s in skin_cols)

    skin = {q for q in opaque if near_skin(base[q])}
    face, stack = set(), [q for q in probe if q in skin][:1]
    face.update(stack)
    while stack:
        x, y = stack.pop()
        for r in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if r in skin and r not in face:
                face.add(r)
                stack.append(r)
    outside, stack = {(0, 0)}, [(0, 0)]
    while stack:
        x, y = stack.pop()
        for r in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= r[0] < W and 0 <= r[1] < H and r not in outside and r not in face:
                outside.add(r)
                stack.append(r)
    marked = {q for k in ("eyes", "brows", "mouth", "cheeks") for b in boxes(hints.get(k)) for q in opaque if inside(b, *q)}
    out = Frame(W, H)
    for q in opaque:
        c = base[q]
        n4 = ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1))
        if q in marked or (q not in outside and q not in face):
            part = "feature"
        elif q in skin:
            part = "skin" if q in head else "neck"
        elif q in head and luma(c) < 70 and any(r in face for r in n4):
            part = "outline"  # the line round the face; below the head, a dark line is the garment's edge
        elif q in head:
            part = "hair"
        else:
            part = "garment"
        out.put(q[0], q[1], c, part, src=q)
    return out
