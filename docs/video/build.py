"""Build docs/video/index.html: the pixme product video (HTML, CSS, JS), from one picture to many moves.

Reads the test fixtures and examples/demo/sprite.json. The start card and scene 6 render the fixture blink (actions/blink.py)
on the demo base and scene 7 shows its real `pixme check` results, so this needs the engine: run it with the repo venv,
.venv/bin/python docs/video/build.py. Every image and every font in fonts/ is embedded as a data URI, so the page works
offline, its canvas may read the pixels, and every rebuild draws with the same type. docs/video/record.mjs turns the
page into pixme.mp4 and pixme.gif.
"""

import base64
import hashlib
import json
import re
import shutil
import tempfile
from pathlib import Path

from pixme import check, render

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
FIXTURES = ROOT / "packages/pixme/tests/fixtures"
SPRITE = ROOT / "examples/demo/sprite.json"
BLINK = FIXTURES / "actions/blink.py"
# The lines of blink.py that scene 6 types in. "…" marks a cut; the rest is copied as it is.
SNIPPET = [
    "def build(s):",
    "    half, closed = s.base.copy(), s.base.copy()",
    "    …",
    '    a = Action("blink", …)',
    "    a.hold(s.base, 120)",
    "    a.hold(half, 50)",
    "    a.hold(closed, 90)",
    "    a.hold(half, 60)",
    "    a.hold(s.base, 200)",
    "    return a",
]

FONT_TYPES = {".ttf": "font/ttf", ".woff2": "font/woff2"}

images: dict[str, str] = {}


def add(path: Path) -> str:
    data = path.read_bytes()
    key = hashlib.md5(data).hexdigest()[:10]
    images.setdefault(key, "data:image/png;base64," + base64.b64encode(data).decode())
    return key


def inline_fonts(page: str) -> str:
    """Replace each font url (fonts/…) in the page CSS with the file as a data URI."""

    def data_uri(m: re.Match) -> str:
        f = HERE / m[1]
        return f'url("data:{FONT_TYPES[f.suffix]};base64,{base64.b64encode(f.read_bytes()).decode()}")'

    page, n = re.subn(r'url\("(fonts/[^"]+)"\)', data_uri, page)
    fonts = [f for f in (HERE / "fonts").rglob("*") if f.suffix in FONT_TYPES]
    assert n == len(fonts), "template.html should use every font in fonts/, each once"
    return page


def blink() -> tuple[dict, list[list[str]]]:
    """The fixture blink, rendered on the demo base, and its `pixme check` results as [check, message]."""
    src = BLINK.read_text()
    assert all(line.split("…")[0].strip() in src for line in SNIPPET), "SNIPPET no longer matches blink.py"
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        m = json.loads(SPRITE.read_text())
        m["actions"] = {}
        (root / "sprite.json").write_text(json.dumps(m))
        shutil.copy(SPRITE.parent / m["base"], root / m["base"])
        (root / "actions").mkdir()
        shutil.copy(BLINK, root / "actions")
        render.render(root, ["blink"])
        results = [r for r in check.check(root, ["blink"]) if r.action == "blink"]
        assert all(r.status == "pass" for r in results), results
        a = json.loads((root / "sprite.json").read_text())["actions"]["blink"]
        anim = {"loop": a["loop"], "frames": [[add(root / f), ms] for f, ms in a["frames"]]}
    return anim, [[r.check, r.message] for r in results]


def main() -> None:
    sprite = json.loads(SPRITE.read_text())
    static = {
        "orig": add(FIXTURES / "original-github-avatar.png"),
        "native": add(FIXTURES / "me-native.png"),
        "clear": add(FIXTURES / "me-native-transparent.png"),
        "base": add(SPRITE.parent / sprite["base"]),
    }
    anims = {
        name: {"loop": a.get("loop", False), "frames": [[add(SPRITE.parent / f), ms] for f, ms in a["frames"]]}
        for name, a in sprite["actions"].items()
    }
    blink_anim, checks = blink()
    data = {
        "img": images,
        "k": static,
        "anim": anims,
        "blink": blink_anim,
        "checks": checks,
        "code": SNIPPET,
        "visible": sprite["hints"]["visible"],
    }
    page = inline_fonts((HERE / "template.html").read_text())
    assert "/*DATA*/null" in page
    out = HERE / "index.html"
    out.write_text(page.replace("/*DATA*/null", json.dumps(data, separators=(",", ":"), ensure_ascii=False)))
    print(f"{out.relative_to(ROOT)}: {len(images)} images, {len(checks)} checks, {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
