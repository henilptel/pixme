"""Golden test: the demo's actions render to exactly the committed frames, and every check passes."""

import json
import shutil
from pathlib import Path

from pixme.check import check
from pixme.render import render
from pixme.sdk import Frame

DEMO = Path(__file__).parents[3] / "examples" / "demo"


def test_demo_renders_the_committed_frames(tmp_path):
    root = tmp_path
    shutil.copy(DEMO / "sprite.json", root)
    shutil.copy(DEMO / "base.png", root)
    shutil.copytree(DEMO / "actions", root / "actions")
    render(root)
    # Compare pixels, not PNG bytes: zlib builds compress differently (macOS and Linux CI give other bytes).
    rendered = {p.relative_to(root).as_posix(): Frame.open(p) for p in sorted((root / "frames").rglob("*.png"))}
    committed = {p.relative_to(DEMO).as_posix(): Frame.open(p) for p in sorted((DEMO / "frames").rglob("*.png"))}
    assert rendered.keys() == committed.keys()
    assert [name for name in rendered if rendered[name] != committed[name]] == []
    assert json.loads((root / "sprite.json").read_text()) == json.loads((DEMO / "sprite.json").read_text())


def test_demo_passes_every_check():
    results = check(DEMO)
    assert len({r.action for r in results}) == 14
    assert [f"{r.action} {r.check}: {r.message}" for r in results if r.status == "fail"] == []


def test_demo_wake_starts_where_sleep_ends():
    actions = json.loads((DEMO / "sprite.json").read_text())["actions"]
    assert actions["wake"]["after"] == "sleep"
    first, last = actions["wake"]["frames"][0][0], actions["sleep"]["frames"][-1][0]
    assert (DEMO / first).read_bytes() == (DEMO / last).read_bytes()
    assert min(ms for _, ms in actions["wake"]["frames"]) > 40  # the old 40 ms flash of open eyes is gone


def test_built_check_ignores_png_encoding(tmp_path):
    """Another zlib build writes other PNG bytes for the same pixels; the built check must still pass."""
    from PIL import Image

    root = tmp_path / "demo"
    shutil.copytree(DEMO, root)
    frame = root / "frames" / "idle" / "00.png"
    with Image.open(frame) as im:
        im.load()
        im.save(frame, compress_level=1)
    assert frame.read_bytes() != (DEMO / "frames" / "idle" / "00.png").read_bytes()
    assert [r for r in check(root, ["idle"]) if r.status == "fail"] == []


FULL = Path(__file__).parents[3] / "examples" / "full"


def test_full_set_passes_every_check():
    results = check(FULL)
    assert len({r.action for r in results}) == 33
    assert [f"{r.action} {r.check}: {r.message}" for r in results if r.status == "fail"] == []
