import json
from pathlib import Path

import pytest
from PIL import Image

from pixme import look, manifest
from pixme.check import check, check_imports
from pixme.cli import main
from pixme.render import ActionError, render

SCHEMA = Path(__file__).parents[3] / "schema" / "sprite.schema.json"


def _status(results, name, which):
    return [r.status for r in results if r.action == name and r.check == which]


def test_blink_renders_and_passes(sprite, blink_src, capsys):
    root = sprite({"blink": blink_src})
    assert main(["render", "--dir", str(root)]) == 0
    m = manifest.load(root / "sprite.json")
    frames = m["actions"]["blink"]["frames"]
    assert [ms for _, ms in frames] == [120, 50, 90, 60, 200]
    assert frames[0][0] == frames[-1][0] == "frames/blink/00.png"  # identical frames share a file
    assert sorted(p.name for p in (root / "frames" / "blink").iterdir()) == ["00.png", "01.png", "02.png"]
    assert main(["check", "--dir", str(root)]) == 0
    assert "0 failure(s)" in capsys.readouterr().out
    assert main(["sheet", "--dir", str(root)]) == 0 and (root / "sheets" / "blink.png").is_file()
    assert main(["preview", "--dir", str(root)]) == 0 and "data:image/png" in (root / "preview.html").read_text()


def test_render_is_byte_identical(sprite, blink_src, tmp_path_factory):
    root = sprite({"blink": blink_src})
    render(root)
    first = {p.name: p.read_bytes() for p in (root / "frames" / "blink").iterdir()}
    render(root)
    assert first == {p.name: p.read_bytes() for p in (root / "frames" / "blink").iterdir()}


BROKEN = {
    "ends": """
from pixme.sdk import Action
def build(s):
    f = s.base.copy()
    f[30, 35] = s.color(30, 33)
    return Action("ends").hold(s.base, 100).hold(f, 100)
""",
    "colour": """
from pixme.sdk import Action, rgba
def build(s):
    f = s.base.copy()
    f[30, 35] = rgba("#00FF00")
    return Action("colour").hold(s.base, 100).hold(f, 100).hold(s.base, 100)
""",
    "imports": """
import os
from pixme.sdk import Action
def build(s):
    os.getcwd()
    return Action("imports").hold(s.base, 100)
""",
    "canvas": """
from pixme.sdk import Action
def build(s):
    f = s.base.copy()
    f[61, 0] = s.color(30, 33)
    return Action("canvas").hold(f, 100)
""",
    "fast": """
from pixme.sdk import Action
def build(s):
    return Action("fast").hold(s.base, 20)
""",
    "jump": """
from pixme.sdk import Action
def build(s):
    a = Action("jump", loop=True)
    a.hold(s.base, 100)
    a.hold(s.base.copy().fill((26, 32, 2, 2), s.color(20, 24)), 100)
    a.hold(s.base.copy().fill((26, 32, 4, 4), s.color(20, 24)), 100)  # then back to the base in one big step
    return a
""",
    "drift": """
from pixme.sdk import Action
def build(s):
    try:
        Action.calls += 1
    except AttributeError:
        Action.calls = 0
    return Action("drift").hold(s.base, 100 + 10 * Action.calls)
""",
}


def test_each_broken_action_fails_its_check(sprite):
    root = sprite(BROKEN)
    results = check(root)
    for name, which in [
        ("ends", "ends"),
        ("colour", "palette"),
        ("imports", "imports"),
        ("canvas", "canvas"),
        ("fast", "timing"),
        ("jump", "loop"),
        ("drift", "determinism"),
    ]:
        assert "fail" in _status(results, name, which), (name, [r for r in results if r.action == name])
    assert main(["check", "--dir", str(root)]) == 1
    # the imports check is static: the file never ran
    assert _status(results, "imports", "determinism") == []


def test_loop_joined_only_by_timing_is_a_note(sprite):
    src = """
from pixme.sdk import Action
def build(s):
    f = s.base.copy().fill((30, 35, 1, 1), s.color(30, 33))
    return Action("idle", loop=True).hold(s.base, 300).hold(f, 100).hold(s.base, 300)
"""
    results = check(sprite({"idle": src}))
    assert _status(results, "idle", "loop") == ["note"]
    assert "fail" not in [r.status for r in results if r.check != "built"]


def test_visible_box_and_accents(sprite):
    src = """
from pixme.sdk import Action, rgba
def build(s):
    f = s.base.copy()
    f[1, 1] = rgba("#3FB950")
    return Action("spark").hold(s.base, 100).hold(f, 100).hold(s.base, 100)
"""
    results = check(sprite({"spark": src}, accents=["#3FB950"], hints={"visible": [6, 0, 48, 48]}))
    assert _status(results, "spark", "palette") == ["pass"]
    assert _status(results, "spark", "canvas") == ["fail"]


def test_stale_frames_are_reported(sprite, blink_src):
    root = sprite({"blink": blink_src})
    render(root)
    (root / "actions" / "blink.py").write_text(blink_src.replace("a.hold(s.base, 200)", "a.hold(s.base, 240)"))
    assert _status(check(root), "blink", "built") == ["fail"]


def test_manifest_validation_and_schema(sprite, blink_src):
    root = sprite({"blink": blink_src})
    render(root)
    m = json.loads((root / "sprite.json").read_text())
    assert manifest.validate(m) == []
    schema = json.loads(SCHEMA.read_text())
    assert set(schema["required"]) <= manifest.TOP_KEYS == set(schema["properties"])
    assert set(schema["properties"]["actions"]["additionalProperties"]["properties"]) == manifest.ACTION_KEYS
    bad = {**m, "version": 2, "size": [61], "palette": ["red"], "extra": 1}
    bad["actions"] = {"Blink": {"loop": "no", "frames": [["a.png", 0]]}}
    errs = "\n".join(manifest.validate(bad))
    for word in ("version", "size", "palette", "extra", "Blink", "loop", "frames[0]"):
        assert word in errs


FACE_HELPER = """
from pixme.sdk import Frame
def closed(s):
    return s.base.copy().fill((20, 24, 8, 1), s.color(30, 33))
"""
USES_HELPER = """
from _face import closed
from pixme.sdk import Action
def build(s):
    return Action("shut").hold(s.base, 100).hold(closed(s), 100).hold(s.base, 100)
"""


def test_actions_share_a_helper(sprite):
    root = sprite({"shut": USES_HELPER, "_face": FACE_HELPER})
    assert render(root) == ["shut"]  # _face.py is a helper, not an action
    results = check(root)
    assert {r.action for r in results} == {"shut"}
    assert [r for r in results if r.status == "fail"] == []


def test_a_helper_gets_the_same_lint_and_never_runs_when_it_fails(sprite):
    bad = "import os\nos.remove('x')\n"  # would delete a file if it ran
    root = sprite({"shut": USES_HELPER, "_face": FACE_HELPER + "\nfrom _deep import x\n", "_deep": bad})
    assert any("_deep.py line 1: imports os" in r.message for r in check(root) if r.check == "imports")
    with pytest.raises(ActionError, match="_deep.py"):
        render(root)
    missing = USES_HELPER.replace("_face", "_gone")
    assert "no actions/_gone.py" in " ".join(check_imports_of(sprite({"a": missing}), "a"))
    # a private stdlib module looks like a helper name, but only actions/_name.py files ever load
    assert "no actions/_thread.py" in " ".join(check_imports_of(sprite({"b": "import _thread\n"}), "b"))
    assert check_imports_of(sprite({"c": "from __future__ import annotations\n"}), "c") == []


def check_imports_of(root, name):
    return check_imports(root / "actions" / f"{name}.py")


def test_visible_box_counts_only_effect_pixels(sprite):
    hop = """
from pixme.sdk import Action, rgba
def build(s):
    up = s.base.shift(0, -1, fill="y")  # the whole sprite up 1 px: its own colours move below the visible box
    return Action("hop").hold(s.base, 100).hold(up, 100).hold(s.base, 100)
"""
    prop = """
from pixme.sdk import Action, rgba
def build(s):
    f = s.base.copy()
    f[30, 55] = rgba("#3FB950")  # an accent over the hoodie, below the visible box
    return Action("prop").hold(s.base, 100).hold(f, 100).hold(s.base, 100)
"""
    results = check(sprite({"hop": hop, "prop": prop}, accents=["#3FB950"], hints={"visible": [6, 0, 48, 48]}))
    assert _status(results, "hop", "canvas") == ["pass"]
    assert _status(results, "prop", "canvas") == ["fail"]


AFTER = {
    "nap": """
from pixme.sdk import Action
def build(s):
    shut = s.base.copy().fill((20, 24, 8, 1), s.color(30, 33))
    return Action("nap", loop=True).hold(s.base, 300).hold(shut, 300)
""",
    "rise": """
from pixme.sdk import Action
def build(s):
    shut = s.base.copy().fill((20, 24, 8, 1), s.color(30, 33))
    return Action("rise", after="nap").hold(shut, 100).hold(s.base, 100)
""",
    "jumpy": """
from pixme.sdk import Action
def build(s):
    return Action("jumpy", after="nap").hold(s.base, 100)
""",
    "lost": """
from pixme.sdk import Action
def build(s):
    return Action("lost", after="nothing").hold(s.base, 100)
""",
}


def test_after_starts_from_another_actions_last_frame(sprite):
    root = sprite(AFTER)
    results = check(root)
    assert _status(results, "rise", "ends") == ["pass"]
    assert _status(results, "jumpy", "ends") == ["fail"]  # starts on the base, not on nap's last frame
    assert _status(results, "lost", "ends") == ["fail"]
    render(root, ["nap", "rise"])
    assert manifest.load(root / "sprite.json")["actions"]["rise"]["after"] == "nap"


def test_after_is_only_for_one_shots(sprite):
    loop = 'from pixme.sdk import Action\ndef build(s):\n    return Action("spin", loop=True, after="nap").hold(s.base, 100)\n'
    assert _status(check(sprite({"spin": loop, "nap": AFTER["nap"]})), "spin", "build") == ["fail"]
    m = manifest.new(61, 61)
    m["actions"] = {
        "a": {"loop": True, "frames": [["a.png", 100]], "after": "b"},
        "c": {"loop": False, "frames": [["c.png", 100]], "after": "B!"},
    }
    assert [e for e in manifest.validate(m) if "after" in e] == [
        "actions.a.after must be the name of another action, on a one-shot",
        "actions.c.after must be the name of another action, on a one-shot",
    ]


def test_sheet_base_and_map(sprite, capsys):
    root = sprite()
    assert main(["sheet", "--base", "--dir", str(root)]) == 0
    im = Image.open(root / "sheets" / "_base.png").convert("RGB")
    assert im.getpixel((8, 8)) in (look.TILE[:3], look.CHECK[:3])  # a clear corner shows the mid-grey checker
    capsys.readouterr()
    assert main(["map", "--dir", str(root)]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].startswith("    000000000011") and len(lines) == 2 + 61 + 1  # column numbers, every row, legend
    assert main(["map", "24", "28", "--dir", str(root)]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert [ln[:3] for ln in lines[2:6]] == [" 24", " 25", " 26", " 27"] and "=#" in lines[6]
    assert main(["map", "24", "--dir", str(root)]) == 1


def test_check_notes_a_head_hint_that_misses_pixels(sprite, capsys):
    root = sprite(hints={"head": [0, 10, 61, 30], "neck": [25, 38, 12, 4]})  # rows 0-9 of the hair are outside
    assert main(["check", "--dir", str(root)]) == 0  # a NOTE, not a failure
    out = capsys.readouterr().out
    assert "NOTE  sprite.json" in out and "hints.head misses" in out and "0 action(s)" in out
    root = sprite(hints={"head": [0, 0, 61, 40], "neck": [25, 38, 12, 4]})
    main(["check", "--dir", str(root)])
    assert "hints.head misses" not in capsys.readouterr().out
