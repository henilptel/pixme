"""The parts map truth checks (pixme.partcheck): failures for a lying map, notes for a floating hand and a seam."""

import json
from pathlib import Path

from pixme.maps import propose
from pixme.partcheck import check_frame
from pixme.sdk import Frame, Sprite

SKIN, RED = (250, 200, 170, 255), (200, 0, 0, 255)


def base():
    """8x7: rows 0-3 one skin colour, every pixel its own source; rows 4-6 clear."""
    f = Frame(8, 7)
    for y in range(4):
        for x in range(8):
            f.put(x, y, SKIN, "skin", src=(x, y))
    return f


def test_a_copy_of_the_rest_pose_passes():
    assert check_frame(base(), base()) == ([], [])


def test_an_untagged_pixel_fails():
    problems, _ = check_frame(base().put(1, 1, SKIN, "none"), base())
    assert len(problems) == 1 and "no part" in problems[0]


def test_a_copy_in_the_wrong_colour_fails_unless_lit():
    problems, _ = check_frame(base().put(1, 1, RED, "skin", src=(1, 1)), base())
    assert len(problems) == 1 and "another colour" in problems[0]
    assert check_frame(base().light(1, 1, RED), base())[0] == []


def test_a_copy_under_the_wrong_part_fails():
    problems, _ = check_frame(base().retag((1, 1, 1, 1), "hair"), base())
    assert len(problems) == 1 and "another part" in problems[0]


def test_a_floating_hand_is_noted_and_a_hand_on_a_sleeve_is_not():
    f = base().put(4, 5, RED, "hand")
    problems, notes = check_frame(f, base())
    assert problems == [] and any("hand" in n and "floats" in n for n in notes)
    assert check_frame(f.put(3, 6, RED, "sleeve"), base()) == ([], [])  # the sleeve holds it (and sits on the edge)


def test_a_seam_is_noted():
    f = base().put(3, 1, SKIN, "skin", src=(6, 1)).put(6, 1, (0, 0, 0, 0))  # rest pixel 6,1 moved 3 px left
    problems, notes = check_frame(f, base())
    assert problems == [] and any("seam" in n for n in notes)


def test_a_frame_made_by_move_passes():
    demo = Path(__file__).parents[3] / "examples" / "demo"
    hints = json.loads((demo / "sprite.json").read_text())["hints"]
    b = propose(Frame.open(demo / "base.png"), hints)
    s = Sprite(b, [], [], hints)
    assert check_frame(s.move(head=(1, 1), crown=(0, 1), body=(0, -1)), b)[0] == []
