"""Golden test: the demo's actions render to exactly the committed frames, and every check passes."""

import json
import shutil
from pathlib import Path

from pixme.check import check
from pixme.render import render

DEMO = Path(__file__).parents[3] / "examples" / "demo"


def test_demo_renders_the_committed_frames(tmp_path):
    root = tmp_path
    shutil.copy(DEMO / "sprite.json", root)
    shutil.copy(DEMO / "base.png", root)
    shutil.copytree(DEMO / "actions", root / "actions")
    render(root)
    rendered = {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted((root / "frames").rglob("*.png"))}
    committed = {p.relative_to(DEMO).as_posix(): p.read_bytes() for p in sorted((DEMO / "frames").rglob("*.png"))}
    assert rendered.keys() == committed.keys()
    assert [name for name in rendered if rendered[name] != committed[name]] == []
    assert json.loads((root / "sprite.json").read_text()) == json.loads((DEMO / "sprite.json").read_text())


def test_demo_passes_every_check():
    results = check(DEMO)
    assert len({r.action for r in results}) == 12
    assert [f"{r.action} {r.check}: {r.message}" for r in results if r.status == "fail"] == []
