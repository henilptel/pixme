"""Every pixel's tag (part, rest pixel it shows, extra): how frame operations carry it, how maps store it, and the
rest pose's proposed parts (pixme.parts, pixme.maps, Sprite.torso)."""

import io
import json
from pathlib import Path

from pixme.maps import map_png, propose, propose_under, read_tags
from pixme.parts import LIT
from pixme.render import encode
from pixme.sdk import CLEAR, Action, Frame, Sprite

DEMO = Path(__file__).parents[3] / "examples" / "demo"
RED, SKIN = (200, 0, 0, 255), (250, 200, 170, 255)


def rest():
    """4x4: rows 0-1 hair, rows 2-3 skin, every pixel its own source."""
    f = Frame(4, 4)
    for y in range(4):
        for x in range(4):
            f.put(x, y, (10 * x, 10 * y, 0, 255), "hair" if y < 2 else "skin", src=(x, y))
    return f


def test_copying_ops_carry_tags():
    f = rest()
    assert f.copy()._tag == f._tag
    assert Frame(4, 4).paste(f, (0, 0, 2, 2), 2, 1).tag(3, 2) == f.tag(1, 1)
    assert f.shift(1, 0).tag(3, 2) == f.tag(2, 2)
    assert f.shift(0, -1, fill="y").tag(0, 3) == f.tag(0, 3)  # the repeated bottom row keeps its tag
    inside, outside = f.split((0, 0, 4, 2))
    assert inside.tag(1, 1) == f.tag(1, 1) and outside.tag(1, 1) == ("none", None, 0)
    top = Frame(4, 4).put(1, 1, RED, "hand")
    st = Frame.stack(f, top)
    assert st.tag(1, 1) == ("hand", None, 0) and st.tag(2, 2) == f.tag(2, 2)
    holed = f.copy().put(1, 0, CLEAR).backfill((0, 0, 4, 1), 3)
    assert holed.tag(1, 0) == f.tag(1, 3)


def test_drawing_tags_with_part_and_clear_untags():
    f = Frame(6, 6)
    f[0, 0] = RED
    assert f.tag(0, 0) == ("prop", None, 0)
    assert f.fill((1, 1, 2, 1), RED, part="effect").tag(2, 1) == ("effect", None, 0)
    assert f.line(0, 3, 3, 3, RED, part="hand").tag(3, 3) == ("hand", None, 0)
    assert f.stamp(0, 5, ["#"], {"#": RED}, part="sleeve", extra=2).tag(0, 5) == ("sleeve", None, 2)
    assert f.put(0, 5, CLEAR).tag(0, 5) == ("none", None, 0)
    g = rest().retag((0, 0, 1, 1), "worn")
    assert g.tag(0, 0) == ("worn", (0, 0), 0)  # retag keeps the source


def test_light_keeps_part_and_source_and_marks_lit():
    f = rest().light(2, 2, RED)
    assert f[2, 2] == RED and f.tag(2, 2) == ("skin", (2, 2), LIT)
    drawn = Frame(2, 2).put(0, 0, RED, "sleeve", extra=3).light(0, 0, SKIN)
    assert drawn.tag(0, 0) == ("sleeve", None, 3)  # a drawn pixel keeps its shade


def test_map_png_round_trips():
    f = rest().light(1, 2, RED).put(3, 3, RED, "sleeve", extra=2).put(0, 0, CLEAR)
    assert read_tags(io.BytesIO(map_png(f)), 4, 4) == bytes(f._tag)


def test_same_pixels_with_other_tags_are_two_frames():
    f = rest()
    a = Action("x").hold(f, 100).hold(f.copy().retag((0, 0, 1, 1), "skin"), 100).hold(f, 100)
    pngs, order, _ = encode(a)
    assert len(pngs) == 2 and [i for i, _ in order] == [0, 1, 0]


def demo():
    m = json.loads((DEMO / "sprite.json").read_text())
    return Frame.open(DEMO / "base.png"), m["hints"]


def test_torso_slopes_from_the_neck_to_the_arms():
    base, hints = demo()
    t = Sprite(base, [], [], hints).torso()
    nx, ny, nw, nh = hints["neck"]
    widths = [sum(1 for x, yy in t if yy == y) for y in range(ny + 2 * nh - 1, 53)]
    assert widths[0] == nw  # it starts as wide as the neck
    assert widths == sorted(widths) and widths[-1] > 3 * nw  # and widens, row by row, out to the arms


def test_propose_labels_the_demo():
    base, hints = demo()
    p = propose(base, hints)
    assert p.tag(30, 33) == ("skin", (30, 33), 0)
    assert p.tag(30, 5)[0] == "hair"
    assert p.tag(23, 25)[0] == "feature"  # inside an eye box
    assert p.tag(19, 33)[0] == p.tag(42, 33)[0] == "outline"  # the dark line round the jaw
    assert p.tag(30, 44)[0] == "neck"
    assert p.tag(30, 55)[0] == "garment"
    assert all(p.tag(x, y)[0] != "none" for y in range(61) for x in range(61) if base[x, y][3])


def test_propose_under_gives_a_neck_and_matching_shoulders():
    base, hints = demo()
    p = propose(base, hints)
    u = propose_under(p, hints, Sprite(p, [], [], hints).torso())
    assert u.tag(30, 43)[0] == "neck" and u[30, 43][3]
    assert u.tag(10, 55)[0] == "neck" and u[10, 55][3]  # a bare shoulder
    assert u[30, 33] == base[30, 33]  # the head as it is
    nx, _, nw, _ = hints["neck"]
    mid2 = 2 * nx + nw - 1
    assert all(bool(u[x, y][3]) == bool(u[mid2 - x, y][3]) for y in range(45, 61) for x in range(mid2 - 60, 61))
    assert not any(u.tag(x, y)[0] == "garment" for y in range(61) for x in range(61))


def test_torso_trims_a_slightly_wider_side_but_keeps_a_real_difference():
    def bottom_row(right):
        base = Frame(25, 21).fill((8, 0, 5, 8), "#F0E6DD", part="neck")  # the neck's middle is x 10
        base.fill((2, 12, right - 1, 9), "#555555", part="garment")  # 8 px left of the middle, right - 10 right
        xs = [x for x, y in Sprite(base, [], [], {"neck": [8, 4, 5, 4]}).torso() if y == 20]
        return min(xs), max(xs)

    assert bottom_row(19) == (2, 18)  # 1 px wider on the right: trimmed to match
    assert bottom_row(22) == (2, 22)  # 4 px wider (an arm out): the body's real shape, kept
