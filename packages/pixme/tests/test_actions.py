import json
from pathlib import Path

from pixme import manifest
from pixme.check import check
from pixme.cli import main
from pixme.render import render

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
