"""failed: a real failure. working-building's progress bar draws in on his chest and fills while his eyes follow it,
stalls, then turns red with a ✗ at its end; his eyes go wide (alert), then his head drops 2 px and his shoulders sag
with sad's face; he holds it, the bar closes up, and he comes back to idle."""

from _px import BASE, RED, face, pose, src, stamp, write

GREEN = (0x3F, 0xB9, 0x50)
BAR = (15, 42, 47, 48)  # working-building's bar: outline x 15-46, rows 43-47 (and its row-42 edge)


def bar_of(i):
    """working-building frame i's bar, as a patch."""
    return src("working-building", i).crop(BAR)


def red(patch):
    """The bar's green fill turned red (the one accent)."""
    p = patch.copy()
    px = p.load()
    for y in range(p.height):
        for x in range(p.width):
            if px[x, y][:3] == GREEN:
                px[x, y] = RED
    return p


def with_bar(img, patch, width=None):
    """Paste the bar; width < 32 draws it narrower, centred, keeping both ends (for drawing in and out)."""
    img = img.copy()
    if width is None:
        img.paste(patch, BAR[:2], patch)
        return img
    h, cx = width // 2, BAR[0] + 16
    img.paste(patch.crop((0, 0, h, patch.height)), (cx - h, BAR[1]), patch.crop((0, 0, h, patch.height)))
    right = patch.crop((32 - (width - h), 0, 32, patch.height))
    img.paste(right, (cx, BAR[1]), right)
    return img


X_POP = ["#.#", ".#.", "#.#"]
X = ["##.##", ".###.", "..#..", ".###.", "##.##"]  # at the bar's right end, on the hoodie: x 48-52, rows 43-47


def cross(img, size):
    img = img.copy()
    if size == 2:
        stamp(img, X, 48, 43, {"#": RED})
    elif size == 1:
        stamp(img, X_POP, 49, 44, {"#": RED})
    return img


EMPTY, FULL = bar_of(0), bar_of(5)  # empty; stalled at 12 of 30
DOWN = face(eyes=("working-building", 0))  # eyes down on the bar (its frame 0 face)
SHOCK = face(eyes=("alert", 2), mouth=("alert", 2))  # eyes snap wide, small pupils, mouth drops
SAD = face(eyes=("sad", 2), mouth=("sad", 2))
SAD_SHUT = face(eyes=("sad", 3), mouth=("sad", 2))
HALF = face(eyes=("idle", 1))

frames = []


def add(f, ms, bar=None, width=None, x=None, hy=0, cy=0, by=0):
    body = BASE if bar is None else with_bar(BASE, bar, width)
    if x:
        body = cross(body, x)
    frames.append((pose(f, 0, hy, (0, cy), 0, by, body=body), ms))


add(BASE, 100)
add(DOWN, 70, EMPTY, 12)  # the bar draws open on his chest
add(DOWN, 70, EMPTY, 22)
add(DOWN, 140, EMPTY)
for i, ms in ((1, 110), (2, 110), (3, 140), (4, 160)):  # it fills in chunks, the eyes follow its edge
    frames.append((with_bar(src("working-building", i), bar_of(i)), ms))
frames.append((src("working-building", 5), 300))  # stalls: lips press
frames.append((src("working-building", 6), 240))  # a glance up: is it stuck?
add(SHOCK, 70, red(FULL), x=1)  # it turns red, a ✗ pops: eyes snap wide
add(SHOCK, 380, red(FULL), x=2)
add(SAD, 130, red(FULL), x=2, hy=1, by=1)  # the head drops, the shoulders sag; hair a frame late
add(SAD, 130, red(FULL), x=2, hy=2, cy=1, by=1)
add(SAD, 420, red(FULL), x=2, hy=2, cy=2, by=1)
add(SAD_SHUT, 260, red(FULL), x=2, hy=2, cy=2, by=1)  # eyes close: a sigh
add(HALF, 90, red(EMPTY), 22, hy=1, cy=2)  # the bar closes up as he comes back up
add(HALF, 90, red(EMPTY), 12, cy=1)
add(BASE, 200)

write(
    "failed",
    frames,
    "Failed: the build bar draws onto his chest and fills while his eyes follow it, stalls, then turns "
    "red with a cross; his eyes go wide, his head drops and his shoulders sag with a let-down face and a sigh, then "
    "the bar closes up and he comes back to idle.",
)
