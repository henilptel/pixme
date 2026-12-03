"""Build the README's small pictures from the demo sprite, with pixme's own GIF writer.

    .venv/bin/python docs/readme/build.py

Writes transparent GIFs and PNGs next to this file, all at 2x. The README shows the pictures and the footer at half
their pixel size, one GIF pixel per Retina pixel. The heading icons show at 32 px, a third, to match the heading text.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pixme import manifest as mf
from pixme.export import _frames, _held, gif_bytes

HERE = Path(__file__).parent
DEMO = HERE.parents[1] / "examples" / "demo"
PHOTO = HERE.parents[1] / "packages" / "pixme" / "tests" / "fixtures" / "original-github-avatar.png"
SCALE = 2
ICONS = {"typing": "quick-start", "thinking": "how-it-works", "searching": "learn-more"}  # action -> heading
LINE = (0x8B, 0x94, 0x9E, 255)  # GitHub's muted grey: reads on the light and the dark theme
PEEK_ROWS = 28  # rows 0-27: the hair and the eyes show above the line
PEEK_WIDTH = 360
FONT = HERE.parent / "video" / "fonts" / "jersey10" / "Jersey10-Regular.ttf"
FONT_PX = 1400 / 75  # Jersey 10 draws on a 75-unit grid in a 1400-unit em: at this size, 1 font pixel = 1 px
TITLE_SCALE = 8  # 2x asset: 4 screen pixels per font pixel on the page
INK = {"light": (0x1F, 0x23, 0x28, 255), "dark": (0xF0, 0xF3, 0xF6, 255)}  # GitHub's text colours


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


def title(text, ink):
    """The title in Jersey 10 as crisp pixels: drawn big, sampled once per font pixel, then scaled by whole units."""
    k = 8
    font = ImageFont.truetype(str(FONT), FONT_PX * k)
    big = Image.new("L", (round(FONT_PX * k * (len(text) + 2)), round(FONT_PX * k * 3)))
    ImageDraw.Draw(big).text((2 * k, 2 * k), text, font=font, fill=255, anchor="la")
    cols, rows = big.width // k, big.height // k
    bits = Image.new("L", (cols, rows))
    bits.putdata([255 if big.getpixel((x * k + k // 2, y * k + k // 2)) >= 128 else 0 for y in range(rows) for x in range(cols)])
    bits = bits.crop(bits.getbbox())
    out = Image.new("RGBA", bits.size)
    out.paste(ink, mask=bits)
    return out.resize((bits.width * TITLE_SCALE, bits.height * TITLE_SCALE), Image.NEAREST)


def main():
    m = mf.load(DEMO / "sprite.json")
    w, h = m["size"]
    x, y, vw, vh = m["hints"]["visible"]
    files = {f"{heading}.gif": gif_bytes(frames(m, action, (x, y, x + vw, y + vh)), SCALE) for action, heading in ICONS.items()}
    files["animations.gif"] = gif_bytes(frames(m, "celebrate", (0, 0, w, h)), SCALE)
    files["footer.gif"] = gif_bytes(peek(m), SCALE)
    for name, data in files.items():
        (HERE / name).write_bytes(data)
    Image.open(DEMO / m["base"]).resize((w * SCALE, h * SCALE), Image.NEAREST).save(HERE / "sprite.png", optimize=True)
    Image.open(PHOTO).convert("RGB").resize((w * SCALE, h * SCALE), Image.LANCZOS).save(HERE / "picture.png", optimize=True)
    for theme, ink in INK.items():
        title("pixme", ink).save(HERE / f"title-{theme}.png", optimize=True)
    for p in sorted(HERE.glob("*.[gp][in][fg]")):
        print(f"{p.name:18} {p.stat().st_size / 1024:6.1f} KiB")


if __name__ == "__main__":
    main()
