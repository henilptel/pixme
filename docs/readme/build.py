"""Build the README's small pictures from the demo sprite, with pixme's own GIF writer.

    .venv/bin/python docs/readme/build.py

Writes transparent GIFs and PNGs next to this file, all at 2x. The README shows the footer and the diagram at half
their pixel size, one pixel per Retina pixel. The heading icons show at 32 px, a third, to match the heading text.
The "How it works" diagram is an SVG drawn to PNG by headless Chrome (set CHROME if it is not in the default place).
"""

import base64
import io
import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pixme import manifest as mf
from pixme.export import _frames, _held, gif_bytes

HERE = Path(__file__).parent
DEMO = HERE.parents[1] / "examples" / "demo"
SCALE = 2
ICONS = {"typing": "quick-start", "thinking": "how-it-works", "searching": "learn-more"}  # action -> heading
LINE = (0x8B, 0x94, 0x9E, 255)  # GitHub's muted grey: reads on the light and the dark theme
PEEK_ROWS = 28  # rows 0-27: the hair and the eyes show above the line
PEEK_WIDTH = 360
FONT = HERE.parent / "video" / "fonts" / "jersey10" / "Jersey10-Regular.ttf"
FONT_PX = 1400 / 75  # Jersey 10 draws on a 75-unit grid in a 1400-unit em: at this size, 1 font pixel = 1 px
TITLE_SCALE = 8  # 2x asset: 4 screen pixels per font pixel on the page
INK = {"light": (0x1F, 0x23, 0x28, 255), "dark": (0xF0, 0xF3, 0xF6, 255)}  # GitHub's text colours
MONO = HERE.parent / "video" / "fonts" / "jetbrainsmono" / "JetBrainsMono-Regular.woff2"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
THEMES = {  # GitHub's colours: text, muted text, border, code background, danger
    "light": dict(ink="#1f2328", muted="#59636e", line="#d1d9e0", fill="#f6f8fa", bad="#cf222e"),
    "dark": dict(ink="#f0f3f6", muted="#9198a1", line="#3d444d", fill="#151b23", bad="#f85149"),
}
STEPS = [  # the loop from skills/pixel-animate: title, what, command, demo action and frame
    ("BRIEF", "what to animate", "library/*.md", "thinking", 7),
    ("WRITE", "the source", "actions/blink.py", "typing", 8),
    ("RENDER", "frames", "pixme render", "nod", 5),
    ("CHECK", "7 machine checks", "pixme check", "approved", 6),
    ("LOOK", "by eye", "pixme sheet", "look", 3),
    ("DONE", "ship it", "preview · export", "celebrate", 6),
]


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


def b64(data):
    return base64.b64encode(data).decode()


def diagram(m, theme):
    """The agent's loop as an SVG: six steps, each with a sprite frame, and the two ways back to WRITE."""
    c = THEMES[theme]
    x0, y0, vw, vh = m["hints"]["visible"]
    W, H = 1000, 300
    svg = []
    for i, (t, what, cmd, action, f) in enumerate(STEPS):
        im = Image.open(DEMO / "frames" / action / f"{f:02}.png").crop((x0, y0, x0 + vw, y0 + vh))
        buf = io.BytesIO()
        im.save(buf, "PNG")
        x = 15 + i * 165
        svg += [
            f'<image href="data:image/png;base64,{b64(buf.getvalue())}" x="{x + 50}" y="14" width="{vw}" height="{vh}"/>',
            f'<rect x="{x}" y="74" width="148" height="92" class="box"/><rect x="{x + 4}" y="78" width="140" height="84" class="in"/>',
            f'<text x="{x + 14}" y="102" class="t">{t}</text><text x="{x + 14}" y="122" class="d">{what}</text>',
            f'<text x="{x + 14}" y="152" class="m">{cmd}</text>',
        ]
        if i < len(STEPS) - 1:
            svg.append(f'<line x1="{x + 148}" y1="120" x2="{x + 163}" y2="120" class="ar" marker-end="url(#k)"/>')
    svg += [
        '<path d="M 641 168 C 641 230, 230 230, 226 170" class="ar bad" marker-end="url(#r)"/>',
        '<path d="M 806 168 C 806 300, 210 300, 200 170" class="ar bad" marker-end="url(#r)"/>',
        '<text x="433" y="236" class="d bad" text-anchor="middle">a check FAILS → fix the source</text>',
        '<text x="503" y="290" class="d bad" text-anchor="middle">looks wrong → fix the source  ·  up to 5 rounds</text>',
    ]
    arrow = (
        '<marker id="{}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" orient="auto">'
        '<path d="M0,0 L8,4 L0,8 z" fill="{}"/></marker>'
    )
    page = f"""<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:J;src:url(data:font/ttf;base64,{b64(FONT.read_bytes())})}}
@font-face{{font-family:M;src:url(data:font/woff2;base64,{b64(MONO.read_bytes())})}}
html,body{{margin:0;background:transparent}} svg{{display:block}} image{{image-rendering:pixelated}}
.box{{fill:{c["fill"]};stroke:{c["ink"]};stroke-width:3}} .in{{fill:none;stroke:{c["line"]}}}
.t{{font:22px J;fill:{c["ink"]};letter-spacing:.05em}} .m{{font:11.5px M;fill:{c["ink"]};white-space:pre}}
.d{{font:11px M;fill:{c["muted"]};white-space:pre}} .d.bad{{fill:{c["bad"]}}}
.ar{{stroke:{c["ink"]};stroke-width:2;fill:none}} .ar.bad{{stroke:{c["bad"]};stroke-dasharray:6 4}}
</style><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{arrow.format("k", c["ink"])}{arrow.format("r", c["bad"])}</defs>{"".join(svg)}</svg>"""
    with tempfile.TemporaryDirectory() as tmp:
        html, png = Path(tmp) / "d.html", Path(tmp) / "d.png"
        html.write_text(page)
        subprocess.run(
            [
                CHROME,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--force-device-scale-factor=2",
                "--default-background-color=00000000",
                f"--window-size={W},{H}",
                f"--screenshot={png}",
                html.as_uri(),
            ],
            check=True,
            capture_output=True,
        )
        im = Image.open(png)
        im = im.crop(im.getbbox())
    return im


def main():
    m = mf.load(DEMO / "sprite.json")
    x, y, vw, vh = m["hints"]["visible"]
    files = {f"{heading}.gif": gif_bytes(frames(m, action, (x, y, x + vw, y + vh)), SCALE) for action, heading in ICONS.items()}
    files["footer.gif"] = gif_bytes(peek(m), SCALE)
    for name, data in files.items():
        (HERE / name).write_bytes(data)
    for theme, ink in INK.items():
        title("pixme", ink).save(HERE / f"title-{theme}.png", optimize=True)
        diagram(m, theme).save(HERE / f"loop-{theme}.png", optimize=True)
    for p in sorted(HERE.glob("*.[gp][in][fg]")):
        print(f"{p.name:18} {p.stat().st_size / 1024:6.1f} KiB")


if __name__ == "__main__":
    main()
