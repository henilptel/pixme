"""Outfits end to end on the demo sprite with parts (pixme parts, then a render): a cap that moves with the head, a
garment that replaces the body, determinism, checks and the looking tools. The dressing rules themselves are in
test_dress.py on tiny frames."""

import json
import shutil
from collections import Counter
from pathlib import Path

import pytest

from pixme.check import check
from pixme.cli import main
from pixme.maps import map_png
from pixme.outfit import check_outfit, render_outfit, tagged
from pixme.render import render
from pixme.sdk import Frame

DEMO = Path(__file__).parents[3] / "examples" / "demo"
BLUE = (0x2F, 0x5D, 0x9F, 255)

CAP = """from pixme.sdk import Frame, Outfit

BLUE, DARK = "#2F5D9F", "#1E3B66"


def build(s):
    cap = Frame(s.width, s.height).fill((16, 2, 30, 6), BLUE).fill((16, 7, 30, 1), DARK)  # a flat cap on the hair
    shirt = Frame(s.width, s.height)
    for x, y in s.torso():
        shirt[x, y] = BLUE
    return Outfit("cap", notes="A blue cap and shirt.", hat=cap, garment=shirt,
                  leave_out={"thinking": "the thought bubble sits where the cap is"})
"""


@pytest.fixture(scope="module")
def with_parts(tmp_path_factory):
    """The demo with proposed parts, rendered once for the module (every frame gets its map)."""
    root = tmp_path_factory.mktemp("demo")
    for f in ("sprite.json", "base.png"):
        shutil.copy(DEMO / f, root)
    shutil.copytree(DEMO / "actions", root / "actions")
    assert main(["parts", "--dir", str(root)]) == 0
    render(root)
    return root


@pytest.fixture
def sprite(with_parts, tmp_path):
    root = tmp_path / "s"
    shutil.copytree(with_parts, root)
    (root / "outfits").mkdir()
    (root / "outfits" / "cap.py").write_text(CAP)
    return root


def only(sprite, *keep):
    """Leave every other action out of the cap, so a test dresses a few actions, not all."""
    m = json.loads((sprite / "sprite.json").read_text())
    out = {n: "not under test" for n in m["actions"] if n not in keep}
    src = (sprite / "outfits/cap.py").read_text()
    old = 'leave_out={"thinking": "the thought bubble sits where the cap is"}'
    (sprite / "outfits/cap.py").write_text(src.replace(old, f"leave_out={out!r}"))


def test_parts_gives_a_map_and_under_layer_and_every_frame_a_map(with_parts):
    assert (with_parts / "base.parts.png").is_file() and (with_parts / "base.under.png").is_file()
    m = json.loads((with_parts / "sprite.json").read_text())
    for a in m["actions"].values():
        for f, _ in a["frames"]:
            assert (with_parts / (f[:-4] + ".map.png")).is_file()


def test_outfit_dresses_every_action_and_follows_the_head(sprite):
    assert main(["outfit", "--dir", str(sprite)]) == 0
    doc = json.loads((sprite / "outfits/cap/outfit.json").read_text())
    m = json.loads((sprite / "sprite.json").read_text())
    assert set(doc["actions"]) == set(m["actions"]) - {"thinking"}
    assert doc["left_out"] == {"thinking": "the thought bubble sits where the cap is"}
    # in the nod, the cap moves as the face skin does
    moves = []
    for (pf, _), (df, _) in zip(m["actions"]["nod"]["frames"], doc["actions"]["nod"]["frames"], strict=True):
        t = tagged(sprite, pf)
        skin = Counter((x - r[0], y - r[1]) for y in range(61) for x in range(61) for p, r, _ in [t.tag(x, y)] if p == "skin" and r)
        dx, dy = skin.most_common(1)[0][0]
        moves.append(dy)
        assert Frame.open(sprite / df)[20 + dx, 2 + dy] == BLUE
    assert any(moves), "the nod moves the head"
    idle = Frame.open(sprite / doc["actions"]["idle"]["frames"][0][0])
    assert idle[30, 55] == BLUE  # the body became the shirt
    # outside the shirt's shape, the old garment is gone: the under-layer or nothing shows
    base = Frame.open(sprite / "base.png")
    under = Frame.open(sprite / "base.under.png")
    gone = [(x, 46) for x in range(61) if base[x, 46][3] and not under[x, 46][3] and idle[x, 46] != BLUE]
    assert gone and all(idle[q] == (0, 0, 0, 0) for q in gone)
    assert main(["sheet", "--all", "--outfit", "cap", "--dir", str(sprite)]) == 0
    pages = sorted(p.name for p in (sprite / "sheets").glob("_all.cap.*.png"))
    assert pages == ["_all.cap.1.png", "_all.cap.2.png"]  # 13 actions, 11 to a page
    assert main(["sheet", "idle", "--outfit", "cap", "--crop", "20,40,10,8", "--scale", "10", "--dir", str(sprite)]) == 0


def test_outfit_is_deterministic_and_checked(sprite):
    only(sprite, "idle", "nod")
    render_outfit(sprite, "cap")
    snap = {p: p.read_bytes() for p in sorted((sprite / "outfits/cap").rglob("*")) if p.is_file()}
    render_outfit(sprite, "cap")
    assert {p: p.read_bytes() for p in sorted((sprite / "outfits/cap").rglob("*")) if p.is_file()} == snap
    assert [st for st, _ in check_outfit(sprite, "cap")] == ["pass"]
    first = sprite / json.loads((sprite / "outfits/cap/outfit.json").read_text())["actions"]["idle"]["frames"][0][0]
    first.write_bytes(Frame(61, 61).png())  # a stale frame fails the check
    assert [st for st, _ in check_outfit(sprite, "cap")] == ["fail"]


def test_an_outfit_needs_the_sprites_parts(sprite):
    (sprite / "base.parts.png").unlink()
    [(status, msg)] = check_outfit(sprite, "cap")
    assert status == "fail" and "base.parts.png" in msg


def test_an_action_made_for_an_outfit_is_shown_only_with_it(sprite):
    src = (sprite / "actions/happy.py").read_text().replace('Action("happy"', 'Action("happy", outfits=["cap"]')
    (sprite / "actions/happy.py").write_text(src)
    render(sprite, ["happy"])
    only(sprite, "happy")
    render_outfit(sprite, "cap")
    doc = json.loads((sprite / "outfits/cap/outfit.json").read_text())
    m = json.loads((sprite / "sprite.json").read_text())
    assert Frame.open(sprite / doc["actions"]["happy"]["frames"][0][0]) == Frame.open(sprite / m["actions"]["happy"]["frames"][0][0])


BAR = """from pixme.sdk import Action


def build(s):
    grey = s.color(30, 56)  # the old top's own colour
    f = s.base.copy().fill((18, 47, 26, 4), grey).fill((19, 48, 24, 2), "#101B1C")  # a bar on the chest, rim in that grey
    return Action("bar").hold(s.base, 100).hold(f, 300).hold(s.base, 100)
"""


def test_a_prop_in_the_old_colours_stays_a_prop(sprite):
    (sprite / "actions" / "bar.py").write_text(BAR)
    render(sprite, ["bar"])
    only(sprite, "bar")
    render_outfit(sprite, "cap")
    doc = json.loads((sprite / "outfits/cap/outfit.json").read_text())
    f = Frame.open(sprite / doc["actions"]["bar"]["frames"][1][0])
    base = Frame.open(sprite / "base.png")
    assert f[18, 47] == base[30, 56]  # the bar's rim keeps the old grey
    assert f[30, 56] == BLUE  # the chest below it wears the new shirt


def test_parts_check_catches_a_lying_map(sprite):
    assert {r.status for r in check(sprite, ["idle"]) if r.check == "parts"} <= {"pass", "note"}
    f = json.loads((sprite / "sprite.json").read_text())["actions"]["idle"]["frames"][0][0]
    t = tagged(sprite, f)
    t.retag((28, 30, 3, 3), "hair")  # face skin called hair
    (sprite / (f[:-4] + ".map.png")).write_bytes(map_png(t))
    assert main(["check", "idle", "--dir", str(sprite)]) == 1
    # a map edited on disk is not what the action makes: stale; the truth check itself is in test_partcheck
    assert [r.status for r in check(sprite, ["idle"]) if r.check == "built"] == ["fail"]


def test_parts_looking_tools(sprite, capsys):
    assert main(["sheet", "idle", "--parts", "--dir", str(sprite)]) == 0
    assert (sprite / "sheets" / "idle@parts.png").is_file()
    capsys.readouterr()
    assert main(["parts", "--dir", str(sprite)]) == 0  # parts already there: nothing is proposed again
    out = capsys.readouterr().out
    assert "wrote" not in out and "garment" in out and "#" in out
    assert (sprite / "sheets" / "_base.parts.png").is_file()


def test_check_fails_when_a_parts_map_is_stale_or_missing(sprite):
    mp = sprite / "frames" / "idle" / "00.map.png"
    t = tagged(sprite, "frames/idle/00.png")
    mp.write_bytes(map_png(t.retag((28, 30, 3, 3), "hair")))  # stale: not what the action makes
    assert [r.status for r in check(sprite, ["idle"]) if r.check == "built"] == ["fail"]
    mp.unlink()  # missing
    assert [r.status for r in check(sprite, ["idle"]) if r.check == "built"] == ["fail"]
