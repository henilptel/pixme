"""The Santa outfit: the Santa hat, and instead of the hoodie a red Santa coat: a thick fur collar of tufts round the
neck where the hood was, and a fur strip down the front where the zip was."""

from _santa import fluff, santa_hat
from pixme.sdk import Frame, Outfit

# The hoodie's greys (and the sleeves' light grey) to the coat's reds, darkest to lightest; outlines stay.
# The coat keeps the hoodie's shape: the fur collar sits where the hood was.
COAT = {
    "#7A7A7A": "#E8604A",
    "#727272": "#E0533C",
    "#6C6C6C": "#D9452B",
    "#666162": "#C23A24",
    "#5B595A": "#A8301E",
    "#4F4F4F": "#8E2618",
    "#4A4748": "#7E2216",
    "#424242": "#6A1C12",
    "#3C3036": "#5E1A11",
    "#373C3B": "#581810",
    "#32332B": "#4E150E",
    "#2C2932": "#43120C",
}
METAL = ["#D6D6D6", "#C2C2C2", "#BBBBBB"]  # seam dashes drawn inside some sleeves

COLLAR = [(19.5, 40.8), (17.5, 43), (20, 45.5), (22.5, 47.5), (25, 49.5), (27.5, 51.5)]
FUR = [(x, y, 2.7) for x, y in COLLAR] + [(61 - x, y, 2.7) for x, y in COLLAR] + [(30.5, 53, 2.6)]
FUR += [(30.5, y, 2.2) for y in (56, 59, 62)]


def build(s):
    heads = s.hints["head"]
    coat = Frame(s.width, s.height)  # the base's body in the coat's reds, then the fur
    for y in range(s.height):
        for x in range(s.width):
            c = s.base[x, y]
            in_head = any(bx <= x < bx + bw and by <= y < by + bh for bx, by, bw, bh in heads)
            if c[3] and not in_head:
                coat[x, y] = COAT.get("#{:02X}{:02X}{:02X}".format(*c[:3]), c)
    fluff(coat, FUR)
    # the base's right shoulder juts out 1-2 px further than the left: trim it to the left side's mirror, with the
    # outline moved in, so the coat's shoulders match
    nx, _, nw, _ = s.hints["neck"]
    mid2 = 2 * nx + nw - 1  # twice the neck's middle column: x mirrors to mid2 - x
    low = [x for x in range(s.width) if coat[x, s.height - 1][3]]
    edge = coat[low[0], s.height - 1]  # the coat's outline, from its lowest row's left end
    for y in range(52, s.height):  # below the fur collar
        xs = [x for x in range(s.width) if coat[x, y][3]]
        if not xs:
            continue
        right = mid2 - min(xs)
        if max(xs) > right:
            for x in range(right + 1, s.width):
                coat[x, y] = (0, 0, 0, 0)
            coat[right, y] = edge
    return Outfit(
        "santa",
        notes="The Santa hat, and a red coat with a fur collar and a fur strip down the front.",
        hat=santa_hat(Frame(s.width, s.height)),
        swing={k: santa_hat(Frame(s.width, s.height), k) for k in (-2, -1, 1, 2)},
        garment=coat,
        sleeves={**COAT, **{m: COAT["#7A7A7A"] for m in METAL}},
        leave_out={"peek": "he rises from the bottom edge, so the hat shows before his face and looks like it floats there"},
    )
