"""Build docs/video/index.html: a self-playing explainer (HTML, CSS, JS) of how the demo sprite was made.

Reads the test fixtures and examples/demo/sprite.json. Every image is embedded as a data URI, so the page works
offline and its canvas may read the pixels. Run: python docs/video/build.py
"""

import base64
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
FIXTURES = ROOT / "packages/pixme/tests/fixtures"
SPRITE = ROOT / "examples/demo/sprite.json"

images: dict[str, str] = {}


def add(path: Path) -> str:
    data = path.read_bytes()
    key = hashlib.md5(data).hexdigest()[:10]
    images.setdefault(key, "data:image/png;base64," + base64.b64encode(data).decode())
    return key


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
    data = json.dumps({"img": images, "k": static, "anim": anims}, separators=(",", ":"))
    page = (HERE / "template.html").read_text()
    assert "/*DATA*/null" in page
    out = HERE / "index.html"
    out.write_text(page.replace("/*DATA*/null", data))
    print(f"{out.relative_to(ROOT)}: {len(images)} images, {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
