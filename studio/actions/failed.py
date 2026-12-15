"""failed: a real failure. working-building's progress bar draws in on his chest and fills while his eyes follow it,
stalls, then turns red with a cross at its end; his eyes go wide (alert), then his head drops 2 px and his shoulders
sag with sad's face; he holds it, the bar closes up, and he comes back to idle.

The bar is copied from working-building's frames (its box x 15-46, rows 42-47 holds hoodie pixels too, which keep
their tags); its own pixels, the ones working-building drew, are tagged "prop"."""

from _react_px import RED, face, pose, stamp

from pixme.sdk import Action

NOTES = (
    "Failed: the build bar draws onto his chest and fills while his eyes follow it, stalls, then turns "
    "red with a cross; his eyes go wide, his head drops and his shoulders sag with a let-down face and a sigh, then "
    "the bar closes up and he comes back to idle."
)
GREEN = (0x3F, 0xB9, 0x50, 255)
BX, BY, BW, BH = 15, 42, 32, 6  # working-building's bar: outline x 15-46, rows 43-47 (and its row-42 edge)


def bar_of(s, i):
    """working-building frame i, its bar box tagged: what it drew there is the bar, a prop."""
    f = s.pose("working-building", i)
    return f.retag((BX, BY, BW, BH), "prop", only=lambda x, y: f.tag(x, y)[1] is None)


def red(bar):
    """The bar's green fill turned red (the one accent)."""
    bar = bar.copy()
    for y in range(BY, BY + BH):
        for x in range(BX, BX + BW):
            if bar[x, y] == GREEN:
                bar.put(x, y, RED, "prop")
    return bar


def with_bar(img, bar, width=None):
    """The bar's opaque pixels pasted on; width < 32 draws it narrower, centred, keeping both ends (drawing in and
    out): its left width // 2 columns left of the centre, its last width - width // 2 columns right of it."""
    img = img.copy()
    width = width or BW
    h, cx = width // 2, BX + BW // 2
    cols = [(x, cx - h + x) for x in range(h)] + [(BW - (width - h) + k, cx + k) for k in range(width - h)]
    for x, tx in cols:
        for y in range(BY, BY + BH):
            if bar[BX + x, y][3]:
                img.paste(bar, (BX + x, y, 1, 1), tx - BX - x, 0)
    return img


X_POP = ["#.#", ".#.", "#.#"]
X = ["##.##", ".###.", "..#..", ".###.", "##.##"]  # at the bar's right end, on the hoodie: x 48-52, rows 43-47


def cross(img, size):
    img = img.copy()
    if size == 2:
        stamp(img, X, 48, 43, {"#": RED}, "effect")
    elif size == 1:
        stamp(img, X_POP, 49, 44, {"#": RED}, "effect")
    return img


def build(s):
    a = Action("failed", loop=False, notes=NOTES)
    base = s.base
    empty, full = bar_of(s, 0), bar_of(s, 5)  # empty; stalled at 12 of 30
    down = face(s, eyes=("working-building", 0))  # eyes down on the bar (its frame 0 face)
    shock = face(s, eyes=("alert", 2), mouth=("alert", 2))  # eyes snap wide, small pupils, mouth drops
    sad = face(s, eyes=("sad", 2), mouth=("sad", 2))
    sad_shut = face(s, eyes=("sad", 3), mouth=("sad", 2))
    half = face(s, eyes=("idle", 1))

    def add(f, ms, bar=None, width=None, x=None, hy=0, cy=0, by=0):
        body = base if bar is None else with_bar(base, bar, width)
        if x:
            body = cross(body, x)
        a.hold(pose(f, 0, hy, (0, cy), by, body=body), ms)

    add(base, 100)
    add(down, 70, empty, 12)  # the bar draws open on his chest
    add(down, 70, empty, 22)
    add(down, 140, empty)
    for i, ms in ((1, 110), (2, 110), (3, 140), (4, 160), (5, 300), (6, 240)):  # it fills in chunks, the eyes
        a.hold(bar_of(s, i), ms)  # follow its edge; it stalls (lips press); a glance up: is it stuck?
    add(shock, 70, red(full), x=1)  # it turns red, a cross pops: eyes snap wide
    add(shock, 380, red(full), x=2)
    add(sad, 130, red(full), x=2, hy=1, by=1)  # the head drops, the shoulders sag; hair a frame late
    add(sad, 130, red(full), x=2, hy=2, cy=1, by=1)
    add(sad, 420, red(full), x=2, hy=2, cy=2, by=1)
    add(sad_shut, 260, red(full), x=2, hy=2, cy=2, by=1)  # eyes close: a sigh
    add(half, 90, red(empty), 22, hy=1, cy=2)  # the bar closes up as he comes back up
    add(half, 90, red(empty), 12, cy=1)
    add(base, 200)
    return a
