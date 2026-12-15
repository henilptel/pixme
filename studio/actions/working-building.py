"""Waiting on a build: a green bar fills in chunks while the eyes follow its edge, stalls (lips press, a glance up, a blink), finishes with a white flash, a smile and a 1 px nod, then empties."""

from _work import loop

GREEN, WHITE, SILVER, GREY, OUTLINE = "#3FB950", "#F5F8F8", "#BBBBBB", "#727272", "#101B1C"


def bar(n, flash=False, lead=True):
    """The bar over the chest, ``n`` of 30 px filled: outline x 15-46, rows 43-47 (lit top and left); inside x 16-45,
    rows 44-46; a white leading edge while it fills, all white for the flash."""

    def draw(s, f):
        for y in range(43, 48):
            for x in range(15, 47):
                edge = y in (43, 47) or x in (15, 46)
                f.put(x, y, (SILVER if y == 43 or x == 15 else GREY) if edge else OUTLINE)
        for y in range(44, 47):
            for x in range(16, 16 + n):
                f.put(x, y, WHITE if flash or (lead and n < 30 and x == 15 + n) else GREEN)

    return draw


def look(n):
    """The eyes follow the bar's leading edge: x 16-45 -> iris -1, 0, +1."""
    return -1 if n < 10 else 0 if n < 21 else 1


# (ms, hx, hy, eye, iris dx, mouth, prop)
POSES = (
    [(ms, 0, 0, "down", look(n), "", bar(n)) for n, ms in [(0, 260), (3, 110), (7, 110), (10, 140), (12, 160)]]
    # stall: lips press, a glance up at the viewer (is it stuck?), a blink, back down
    + [(380, 0, 0, "down", 0, "press", bar(12, lead=False)), (320, 0, 0, "open", 0, "press", bar(12, lead=False)),
       (80, 0, 0, "closed", 0, "press", bar(12, lead=False)), (120, 0, 0, "down", 0, "press", bar(13))]
    + [(ms, 0, 0, "down", look(n), "", bar(n)) for n, ms in [(18, 90), (23, 90), (27, 110), (29, 160)]]
    # done: white flash, smile, a small 1 px nod, then the bar empties for the next build
    + [(70, 0, 0, "open", 0, "smile", bar(30, flash=True)), (110, 0, 1, "open", 0, "smile", bar(30)),
       (420, 0, 0, "open", 0, "smile", bar(30)), (160, 0, 0, "down", -1, "", bar(0))]
)


def build(s):
    return loop(s, "working-building", __doc__.strip(), POSES)
