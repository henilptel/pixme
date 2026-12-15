"""Reviewing: a three-item list writes in at the left, the head leans and the eyes read each item down the list while a green tick pops in, then a smiling 1 px nod, a blink, and the list clears."""

from _work import loop

GREEN, SILVER, GREY, DIM = "#3FB950", "#BBBBBB", "#727272", "#4F4F4F"
ITEMS = [(28, 3), (32, 6), (36, 5)]  # (y, text length): a 3 x 3 box at x 6-8, a text line from x 10 on its middle row
TICK = ["..#", "#.#", ".#."]
BOX = ["###", "#.#", "###"]
POP = ["#.#", ".+.", "#.#"]  # the next tick as a 1 px dot in a dimmed box


def checklist(shown, ticked, pop=False, fade=False):
    """``shown`` items, ``ticked`` of them ticked, ``pop``: the next one popping; ``fade``: a checker dissolve back to
    the base."""

    def draw(s, f):
        for k, (y, n) in enumerate(ITEMS[:shown]):
            if k < ticked:
                f.stamp(6, y, TICK, {"#": GREEN})
            elif pop and k == ticked:
                f.stamp(6, y, POP, {"#": DIM, "+": GREEN})
            else:
                f.stamp(6, y, BOX, {"#": GREY})
            f.fill((10, y + 1, n, 1), SILVER)
        if fade:
            for y in range(28, 39):
                for x in range(6, 16):
                    if (x + y) % 2 == 0:
                        f.paste(s.base, (x, y, 1, 1))

    return draw


# (ms, hx, hy, eye, iris dx, mouth, prop)
POSES = [
    (70, 0, 0, "open", -1, "", checklist(1, 0)),  # the list writes in, top to bottom
    (70, 0, 0, "open", -2, "", checklist(2, 0)),
    (120, -1, 0, "open", -2, "", checklist(3, 0)),  # the head leans toward it
]
for k in range(3):
    hy = 1 if k == 2 else 0  # the chin drops for the last item
    POSES += [(260, -1, hy, "down", -2, "", checklist(3, k)),  # read the item
              (60, -1, hy, "down", -2, "", checklist(3, k, pop=True)),
              (160, -1, hy, "down", -1, "", checklist(3, k + 1))]  # ticked; the eyes run along the line
POSES += [
    (100, 0, 0, "open", 0, "", checklist(3, 3)),  # back to centre
    (110, 0, 1, "open", 0, "smile", checklist(3, 3)),  # approving nod
    (380, 0, 0, "open", 0, "smile", checklist(3, 3)),
    (80, 0, 0, "closed", 0, "smile", checklist(3, 3)),
    (220, 0, 0, "open", 0, "smile", checklist(3, 3)),
    (90, 0, 0, "open", 0, "", checklist(3, 3, fade=True)),  # the list clears
    (380, 0, 0, "open", 0, "", checklist(0, 0)),
]


def build(s):
    return loop(s, "working-reviewing", __doc__.strip(), POSES)
