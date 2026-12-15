"""Anchors (where head, hair top and body sit in each frame) and borrowing poses (s.pose), on the demo sprite."""

import json
import shutil
from pathlib import Path

import pytest
from PIL import Image

from pixme.anchors import Matcher, flat
from pixme.check import check
from pixme.render import ActionError, build, render
from pixme.sdk import Frame

DEMO = Path(__file__).parents[3] / "examples" / "demo"


@pytest.fixture
def sprite(tmp_path):
    shutil.copy(DEMO / "sprite.json", tmp_path)
    shutil.copy(DEMO / "base.png", tmp_path)
    shutil.copytree(DEMO / "actions", tmp_path / "actions")
    return tmp_path


def write(root, name, body):
    (root / "actions" / f"{name}.py").write_text(body)


MOVED = """from pixme.sdk import Action


def build(s):
    a = Action("{name}")
    a.hold(s.base, 100)
    a.hold(s.move(head=(1, 2), crown=(0, 1), body=(0, -1)), 100{extra})
    a.hold(s.base, 100)
    return a
"""


FOUND = """from pixme.sdk import Action, Frame


def build(s):
    a = Action("found")
    a.hold(s.base, 100)
    a.hold(Frame.stack(s.move(head=(1, 2), crown=(0, 1), body=(0, -1))), 100)  # stack makes a new frame: no anchors
    a.hold(s.base, 100)
    return a
"""


def test_anchors_given_by_s_move_are_stored_and_matching_finds_the_same(sprite):
    write(sprite, "told", MOVED.format(name="told", extra=""))
    write(sprite, "found", FOUND)  # the same frame, its anchors left for pixme render to find by matching
    render(sprite, ["told", "found"])
    m = json.loads((sprite / "sprite.json").read_text())
    assert m["actions"]["told"]["anchors"][1] == [1, 2, 0, 1, 0, -1]
    assert m["actions"]["found"]["anchors"] == m["actions"]["told"]["anchors"]
    assert [r for r in check(sprite, ["told", "found"]) if r.status == "fail"] == []


def test_matching_is_deterministic_and_rerender_keeps_anchors(sprite):
    render(sprite)
    first = (sprite / "sprite.json").read_text()
    render(sprite)
    assert (sprite / "sprite.json").read_text() == first
    m = json.loads(first)
    matcher = Matcher(Image.open(sprite / "base.png"), m["hints"])
    png = (sprite / m["actions"]["nod"]["frames"][1][0]).read_bytes()
    assert matcher.frame(png) == matcher.frame(png)
    assert all(len(a["anchors"]) == len(a["frames"]) for a in m["actions"].values())


def test_a_stale_anchor_fails_the_check(sprite):
    write(sprite, "told", MOVED.format(name="told", extra=""))
    render(sprite, ["told"])
    m = json.loads((sprite / "sprite.json").read_text())
    m["actions"]["told"]["anchors"][1] = [0, 0, 0, 0, 0, 0]
    (sprite / "sprite.json").write_text(json.dumps(m))
    fails = [r for r in check(sprite, ["told"]) if r.status == "fail"]
    assert [r.check for r in fails] == ["anchors"]


def test_s_pose_borrows_a_finished_frame(sprite):
    write(
        sprite,
        "grin",
        """from pixme.sdk import Action


def build(s):
    smile = s.pose("happy", 3)  # happy's arcs and smile
    face = s.base.copy().paste(smile, (14, 18, 34, 22))
    return Action("grin").hold(s.base, 100).hold(face, 300).hold(s.base, 100)
""",
    )
    render(sprite, ["happy", "grin"])
    m = json.loads((sprite / "sprite.json").read_text())
    happy3 = Frame.open(sprite / m["actions"]["happy"]["frames"][3][0])
    grin1 = Frame.open(sprite / m["actions"]["grin"]["frames"][1][0])
    assert all(grin1[x, y] == happy3[x, y] for y in range(18, 40) for x in range(14, 48))
    assert [r for r in check(sprite, ["grin"]) if r.status == "fail"] == []


def test_borrowing_in_a_loop_is_refused(sprite):
    for a, b in (("ping", "pong"), ("pong", "ping")):
        write(sprite, a, f'from pixme.sdk import Action\n\n\ndef build(s):\n    return Action("{a}").hold(s.pose("{b}", 0), 100)\n')
    m = json.loads((sprite / "sprite.json").read_text())
    with pytest.raises(ActionError, match="loop"):
        build(sprite, m, "ping")


def test_flat_order():
    assert flat({"head": (1, 2), "crown": (3, 4), "body": None}) == [1, 2, 3, 4, None, None]
