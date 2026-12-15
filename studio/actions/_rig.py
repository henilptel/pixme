"""The studio's rig: how this sprite's head, hair and body move, shared by every action that moves them.

A frame is composed back to front: the body (moved by ``by``; its bottom row repeats when it rises), then the head
(rows 9-41 of the face, moved by the head offset), then the crown (rows 0-8 of the face, where the head was a frame
ago: the hair lands late), and a stretch row (row 8 repeated) where the crown trails above the head. Behind the head
the neck is the base's row 42 repeated up to row 38, so a lifted head never leaves a hole.

Every pixel keeps its tag through this (see pixme.parts): copies of the base keep their part and source, so
outfits can dress any frame exactly. Face edits must say what they draw: ``f.put(x, y, c, "eye", extra=0)``.
"""

from pixme.sdk import CLEAR, Frame

N = 61
CROWN = 8  # the last row of the crown


def is_head(x, y):
    """The head layer: rows 0-39, the jaw (row 40, x 26-36) and the chin line (row 41, x 28-33)."""
    return y <= 39 or (y == 40 and 26 <= x <= 36) or (y == 41 and 28 <= x <= 33)


def body_layer(s):
    """The base without the head, with the neck (row 42) repeated up to row 38 behind it."""
    b = s.base.copy()
    for y in range(42):
        for x in range(N):
            if is_head(x, y):
                b.put(x, y, CLEAR)
    for y in range(38, 42):
        for x in range(25, 37):
            if b[x, y][3] == 0:
                b.paste(s.base, (x, 42, 1, 1), 0, y - 42)
    return b


def compose(face, body, hx=0, hy=0, hair=None, by=0):
    """The frame: ``body`` moved down by ``by`` (bottom row repeats), the head of ``face`` at (hx, hy), its crown
    at ``hair`` (default: with the head), a stretch where the crown trails above the head."""
    hair = (hx, hy) if hair is None else hair
    out = Frame(N, N)
    for y in range(N):
        sy = min(N - 1, y - by)
        if sy >= 0:
            out.paste(body, (0, sy, N, 1), 0, y - sy)

    def put(sy, dx, dy, ty=None):
        t = sy + dy if ty is None else ty
        for x in range(N):
            if is_head(x, sy) and face[x, sy][3]:
                tx = x + dx
                if 0 <= tx < N and 0 <= t < N:
                    out.paste(face, (x, sy, 1, 1), tx - x, t - sy)

    for sy in range(9, 42):
        put(sy, hx, hy)
    for sy in range(0, CROWN + 1):
        put(sy, hair[0], hair[1])
    if hair[1] < hy:
        for t in range(9 + hair[1], 9 + hy):
            put(CROWN, hair[0], 0, ty=t)
    return out


def lagged(poses, loop, start=(0, 0)):
    """Where the crown goes in each frame: the head's previous offset, at most 1 px from the current one.
    ``poses``: [(hx, hy), ...]."""
    prev = poses[-1] if loop else start
    out = []
    for hx, hy in poses:
        out.append((max(hx - 1, min(hx + 1, prev[0])), max(hy - 1, min(hy + 1, prev[1]))))
        prev = (hx, hy)
    return out


def seal(f):
    """Tag the body pixels an arm encloses as that arm. Some arms were drawn by changing only the pixels that differ
    from the base, so where the sleeve's colour equals the hoodie's at that spot the pixel stayed the hoodie's copy:
    a hole in the sleeve that any other garment would show. Each such island (a few body pixels walled in by sleeve
    and hand pixels) becomes sleeve, with the shade of the sleeve pixel of the nearest colour. Pixels unchanged."""
    body = ("garment", "garment_back", "neck")
    tags = {(x, y): f.tag(x, y)[0] for y in range(N) for x in range(N) if f[x, y][3]}
    shades = {}
    for q, p in tags.items():
        if p == "sleeve":
            shades.setdefault(f[q], f.tag(*q)[2])
    if not shades:
        return f
    seen = set()
    for q0 in sorted(tags):
        if tags[q0] not in body or q0 in seen:
            continue
        comp, stack, walls = [], [q0], set()
        seen.add(q0)
        while stack:
            q = stack.pop()
            comp.append(q)
            for r in ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)):
                p = tags.get(r)
                if p in body and r not in seen:
                    seen.add(r)
                    stack.append(r)
                elif p not in body:
                    walls.add(p)
        if walls and walls <= {"sleeve", "hand"}:  # walled in by the arm alone: not the body beside it
            for q in comp:
                c = f[q]
                near = min(shades, key=lambda k: (sum(abs(k[i] - c[i]) for i in range(3)), k))
                f.put(q[0], q[1], c, "sleeve", extra=shades[near])
    return f
