"""Build the README's small pictures from the demo sprite, with pixme's own GIF writer.

    .venv/bin/python docs/readme/build.py

Writes transparent GIFs and PNGs next to this file, all at 2x. The README shows the pictures and the footer at half
their pixel size, one GIF pixel per Retina pixel. The heading icons show at 32 px, a third, to match the heading text.
"""

from pathlib import Path

from PIL import Image
from pixme import manifest as mf
from pixme.export import _frames, _held, gif_bytes

HERE = Path(__file__).parent
DEMO = HERE.parents[1] / "examples" / "demo"
PHOTO = HERE.parents[1] / "packages" / "pixme" / "tests" / "fixtures" / "original-github-avatar.png"
SCALE = 2
ICONS = {"typing": "quick-start", "thinking": "how-it-works", "searching": "learn-more"}  # move -> heading
LINE = (0x8B, 0x94, 0x9E, 255)  # GitHub's muted grey: reads on the light and the dark theme
PEEK_ROWS = 28  # rows 0-27: the hair and the eyes show above the line
PEEK_WIDTH = 360


def frames(m, name, box):
    return _held(_frames(DEMO, m, name, box), m["actions"][name]["loop"], 1200)


def peek(m):
    """look, cut below the eyes, with its head in the middle of a 1 px line."""
    out = []
    for im, ms in frames(m, "look", (0, 0, m["size"][0], PEEK_ROWS)):
        c = Image.new("RGBA", (PEEK_WIDTH, PEEK_ROWS + 1))
        c.paste(im, (PEEK_WIDTH // 2 - m["size"][0] // 2, 0))
        c.paste(LINE, (0, PEEK_ROWS, PEEK_WIDTH, PEEK_ROWS + 1))
        out.append((c, ms))
    return out


def main():
    m = mf.load(DEMO / "sprite.json")
    w, h = m["size"]
    x, y, vw, vh = m["hints"]["visible"]
    files = {f"{heading}.gif": gif_bytes(frames(m, move, (x, y, x + vw, y + vh)), SCALE) for move, heading in ICONS.items()}
    files["moves.gif"] = gif_bytes(frames(m, "celebrate", (0, 0, w, h)), SCALE)
    files["footer.gif"] = gif_bytes(peek(m), SCALE)
    for name, data in files.items():
        (HERE / name).write_bytes(data)
    Image.open(DEMO / m["base"]).resize((w * SCALE, h * SCALE), Image.NEAREST).save(HERE / "sprite.png", optimize=True)
    Image.open(PHOTO).convert("RGB").resize((w * SCALE, h * SCALE), Image.LANCZOS).save(HERE / "picture.png", optimize=True)
    for p in sorted(HERE.glob("*.[gp][in][fg]")):
        print(f"{p.name:18} {p.stat().st_size / 1024:6.1f} KiB")


if __name__ == "__main__":
    main()
