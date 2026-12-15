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
