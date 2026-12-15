"""Outfits on the demo sprite: a hat that moves with the head, clothes that replace the body, determinism, checks."""

import json
import shutil
from pathlib import Path

import pytest

from pixme.check import check
from pixme.cli import main
from pixme.outfit import render_outfit
from pixme.render import render
from pixme.sdk import Frame

DEMO = Path(__file__).parents[3] / "examples" / "demo"

CAP = """from pixme.sdk import Frame, Outfit

BLUE, DARK = "#2F5D9F", "#1E3B66"


def build(s):
    cap = Frame(s.width, s.height).fill((16, 2, 30, 6), BLUE).fill((16, 7, 30, 1), DARK)  # a flat cap on the hair
    shirt = Frame(s.width, s.height)
    for y in range(s.height):
        for x in range(s.width):
            c = s.base[x, y]
            if c[3] and y >= 44 and c != s.color(30, 33):  # the body below the neck, not skin
                shirt[x, y] = BLUE
    return Outfit("cap", notes="A blue cap and shirt.", hat=cap, clothes=shirt, skin=[s.color(30, 33)],
                  leave_out={"thinking": "the thought bubble sits where the cap is"})
"""


@pytest.fixture
def sprite(tmp_path):
    for f in ("sprite.json", "base.png"):
        shutil.copy(DEMO / f, tmp_path)
    shutil.copytree(DEMO / "actions", tmp_path / "actions")
    render(tmp_path)
    (tmp_path / "outfits").mkdir()
    (tmp_path / "outfits" / "cap.py").write_text(CAP)
    return tmp_path


def test_outfit_dresses_every_action_and_follows_the_head(sprite):
    assert main(["outfit", "--dir", str(sprite)]) == 0
    doc = json.loads((sprite / "outfits/cap/outfit.json").read_text())
    m = json.loads((sprite / "sprite.json").read_text())
    assert set(doc["actions"]) == set(m["actions"]) - {"thinking"}
    assert doc["left_out"] == {"thinking": "the thought bubble sits where the cap is"}
    # in the nod, the cap's top row moves with the head's anchor
    for (f, _), v in zip(doc["actions"]["nod"]["frames"], m["actions"]["nod"]["anchors"], strict=True):
        im = Frame.open(sprite / f)
        assert im[20, 2 + v[1]] == (0x2F, 0x5D, 0x9F, 255)
    # the base's body pixels became the shirt
    idle = Frame.open(sprite / doc["actions"]["idle"]["frames"][0][0])
    assert idle[30, 55] == (0x2F, 0x5D, 0x9F, 255)


def test_outfit_is_deterministic_and_checked(sprite):
    render_outfit(sprite, "cap")
    snap = {p: p.read_bytes() for p in sorted((sprite / "outfits/cap").rglob("*")) if p.is_file()}
    render_outfit(sprite, "cap")
    assert {p: p.read_bytes() for p in sorted((sprite / "outfits/cap").rglob("*")) if p.is_file()} == snap
    results = [r for r in check(sprite) if r.check == "outfit"]
    assert [r.status for r in results] == ["pass"]
    # a stale frame fails the check
    first = sprite / json.loads((sprite / "outfits/cap/outfit.json").read_text())["actions"]["idle"]["frames"][0][0]
    first.write_bytes(Frame(61, 61).png())
    assert [r.status for r in check(sprite) if r.check == "outfit"] == ["fail"]


def test_an_action_made_for_an_outfit_is_shown_only_with_it(sprite):
    src = (sprite / "actions/happy.py").read_text().replace('Action("happy"', 'Action("happy", outfits=["cap"]')
    (sprite / "actions/happy.py").write_text(src)
    render(sprite, ["happy"])
    render_outfit(sprite, "cap")
    doc = json.loads((sprite / "outfits/cap/outfit.json").read_text())
    assert "happy" in doc["actions"]  # drawn already wearing it: copied as it is
    m = json.loads((sprite / "sprite.json").read_text())
    assert Frame.open(sprite / doc["actions"]["happy"]["frames"][0][0]) == Frame.open(sprite / m["actions"]["happy"]["frames"][0][0])


BAR = """from pixme.sdk import Action


def build(s):
    grey = s.color(30, 56)  # the old top's own colour
    f = s.base.copy().fill((18, 47, 26, 4), grey).fill((19, 48, 24, 2), "#101B1C")  # a bar on the chest, rim in that grey
    return Action("bar").hold(s.base, 100).hold(f, 300).hold(s.base, 100)
"""


def test_a_prop_in_the_old_colours_does_not_undress_the_chest(sprite):
    (sprite / "actions" / "bar.py").write_text(BAR)
    render(sprite, ["bar"])
    render_outfit(sprite, "cap")
    doc = json.loads((sprite / "outfits/cap/outfit.json").read_text())
    f = Frame.open(sprite / doc["actions"]["bar"]["frames"][1][0])
    assert f[30, 56] == (0x2F, 0x5D, 0x9F, 255)  # the chest below the bar still wears the new shirt


def test_remove_takes_away_the_old_shape(sprite):
    src = (
        (sprite / "outfits/cap.py")
        .read_text()
        .replace("    return Outfit(", "    gone = Frame(s.width, s.height).fill((0, 57, 8, 4), BLUE)\n    return Outfit(remove=gone, ")
    )
    (sprite / "outfits/cap.py").write_text(src.replace('Outfit(remove=gone, "cap"', 'Outfit("cap", remove=gone'))
    render_outfit(sprite, "cap")
    doc = json.loads((sprite / "outfits/cap/outfit.json").read_text())
    idle = Frame.open(sprite / doc["actions"]["idle"]["frames"][0][0])
    base = Frame.open(sprite / "base.png")
    assert any(base[x, y][3] for y in range(57, 61) for x in range(0, 8))
    assert all(idle[x, y][3] == 0 for y in range(57, 61) for x in range(0, 8))


def test_looking_tools(sprite, capsys):
    render_outfit(sprite, "cap")
    assert main(["sheet", "--all", "--outfit", "cap", "--dir", str(sprite)]) == 0
    pages = sorted(p.name for p in (sprite / "sheets").glob("_all.cap.*.png"))
    assert pages == ["_all.cap.1.png", "_all.cap.2.png"]  # 14 actions, 11 to a page
    assert main(["sheet", "idle", "--outfit", "cap", "--crop", "20,40,10,8", "--scale", "10", "--dir", str(sprite)]) == 0
    assert main(["colors", "--dir", str(sprite)]) == 0
    assert "The body" in capsys.readouterr().out


def test_a_body_sunk_low_is_still_found(tmp_path):
    from PIL import Image

    from pixme.anchors import Matcher

    m = json.loads((DEMO / "sprite.json").read_text())
    base = Image.open(DEMO / "base.png").convert("RGBA")
    matcher = Matcher(base, m["hints"])
    dy = base.height - matcher.rows["body"][0] + 1  # the usual body rows are all below the canvas
    low = Image.new("RGBA", base.size, (0, 0, 0, 0))
    low.alpha_composite(base.crop((0, 0, base.width, base.height - dy)), (0, dy))
    assert matcher.find(low, "body") == (0, dy)


def test_a_sleeve_colour_can_be_a_pattern():
    from pixme.sdk import Outfit

    o = Outfit("x", recolor={"#6C6C6C": lambda x, y: "#000000" if y % 2 else "#FFFFFF"})
    assert o.sleeve((0x6C, 0x6C, 0x6C, 255), 3, 1) == (0, 0, 0, 255)
    assert o.sleeve((0x6C, 0x6C, 0x6C, 255), 3, 2) == (255, 255, 255, 255)


def test_hide_hair_hides_the_hair_the_hat_does_not_cover(sprite):
    src = (sprite / "outfits/cap.py").read_text()
    src = src.replace(".fill((16, 2, 30, 6), BLUE).fill((16, 7, 30, 1), DARK)", ".fill((28, 2, 6, 6), BLUE)")  # narrow
    (sprite / "outfits/cap.py").write_text(src.replace('Outfit("cap",', 'Outfit("cap", hide_hair=8,'))
    render_outfit(sprite, "cap")
    doc = json.loads((sprite / "outfits/cap/outfit.json").read_text())
    idle = Frame.open(sprite / doc["actions"]["idle"]["frames"][0][0])
    base = Frame.open(sprite / "base.png")
    hair = [(x, y) for y in range(8) for x in range(61) if base[x, y][3] and not 28 <= x < 34]
    assert hair and all(idle[q][3] == 0 for q in hair)


def test_a_hole_the_outfit_cuts_is_noted(sprite):
    src = (sprite / "outfits/cap.py").read_text()
    src = src.replace("    return Outfit(", "    cut = Frame(s.width, s.height).fill((0, 50, 61, 1), BLUE)\n    return Outfit(")
    (sprite / "outfits/cap.py").write_text(src.replace('Outfit("cap",', 'Outfit("cap", remove=cut,'))
    assert "holes the outfit made" in render_outfit(sprite, "cap")


def test_torso_slopes_from_the_neck_to_the_arms():
    from pixme.sdk import Sprite

    m = json.loads((DEMO / "sprite.json").read_text())
    s = Sprite(Frame.open(DEMO / "base.png"), [], [], m["hints"])
    t = s.torso()
    nx, ny, nw, nh = m["hints"]["neck"]
    widths = [sum(1 for x, yy in t if yy == y) for y in range(ny + 2 * nh - 1, 53)]
    assert widths[0] == nw  # it starts as wide as the neck
    assert widths == sorted(widths) and widths[-1] > 3 * nw  # and widens, row by row, out to the arms
