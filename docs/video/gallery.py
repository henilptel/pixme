"""Write docs/video/gallery.png: one frame of each demo action at 3x, labelled, on a dark background.

Each tile shows the action's frame that differs most from the base, so the still says what the action does.
Run with the repo venv (needs Pillow): .venv/bin/python docs/video/gallery.py
"""

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SPRITE = HERE.parent.parent / "examples/demo/sprite.json"
NAMES = {"camera": "wink"}  # the same labels as the video
SCALE, ROWS, GAP, LABEL, PAD = 3, 2, 24, 28, 32
BG, INK = (13, 13, 16), (154, 154, 163)


def changed(a: Image.Image, b: Image.Image) -> int:
    """Pixels whose RGBA differs by more than 8 in sum, as the video counts them."""
    p, q = a.tobytes(), b.tobytes()
    return sum(sum(abs(p[i + k] - q[i + k]) for k in range(4)) > 8 for i in range(0, len(p), 4))


def load(file: str) -> Image.Image:
    return Image.open(SPRITE.parent / file).convert("RGBA")


def main() -> None:
    sprite = json.loads(SPRITE.read_text())
    base = load(sprite["base"])
    tiles = []
    for name, action in sorted(sprite["actions"].items()):
        frames = [load(f) for f in dict.fromkeys(f for f, _ in action["frames"])]
        tiles.append((NAMES.get(name, name), max(frames, key=lambda im: changed(base, im))))

    w, h = base.width * SCALE, base.height * SCALE
    cols = -(-len(tiles) // ROWS)  # even rows: 14 actions are 7 x 2
    out = Image.new("RGB", (PAD * 2 + cols * w + (cols - 1) * GAP, PAD * 2 + ROWS * (h + LABEL) + (ROWS - 1) * GAP), BG)
    draw, font = ImageDraw.Draw(out), ImageFont.load_default(size=16)
    for i, (label, im) in enumerate(tiles):
        x, y = PAD + (i % cols) * (w + GAP), PAD + (i // cols) * (h + LABEL + GAP)
        out.paste(im.resize((w, h), Image.NEAREST), (x, y), im.resize((w, h), Image.NEAREST))
        draw.text((x + w / 2, y + h + LABEL / 2 + 2), label, fill=INK, font=font, anchor="mm")
    out.save(HERE / "gallery.png", optimize=True)
    print(f"gallery.png: {len(tiles)} actions, {out.width} x {out.height}")


if __name__ == "__main__":
    main()
