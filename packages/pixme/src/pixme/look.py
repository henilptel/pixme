"""Pictures for eyes: a contact sheet per action (for an agent to look at) and a preview page (for people)."""

from __future__ import annotations

import base64
import html
import json
from pathlib import Path

from PIL import Image, ImageDraw

from . import manifest as mf

BG, CHECK, INK = (32, 32, 36, 255), (44, 44, 50, 255), (220, 220, 225, 255)


def _checker(w: int, h: int, step: int) -> Image.Image:
    im = Image.new("RGBA", (w, h), BG)
    d = ImageDraw.Draw(im)
    for y in range(0, h, step):
        for x in range((y // step % 2) * step, w, step * 2):
            d.rectangle([x, y, x + step - 1, y + step - 1], fill=CHECK)
    return im


def sheet(root: Path, name: str, scale: int = 6, small: int = 32, columns: int = 8) -> Path:
    """sheets/<name>.png: every frame at ``scale`` x (nearest neighbour, on a checkerboard, labelled with
    index and ms), then a strip of every frame at ``small`` px, smoothed the way a small target shows it."""
    m = mf.load(root / "sprite.json")
    entry = m["actions"].get(name)
    if entry is None:
        raise ValueError(f"{name} is not rendered yet (run pixme render {name})")
    frames = [(Image.open(root / f).convert("RGBA"), ms) for f, ms in entry["frames"]]
    w, h = frames[0][0].size
    cw, ch, pad, label = w * scale, h * scale, 8, 14
    cols = min(columns, len(frames))
    rows = -(-len(frames) // cols)
    sw = small * w // max(w, h)
    sh = small * h // max(w, h)
    width = max(pad + cols * (cw + pad), pad + len(frames) * (sw + 4) + pad)
    height = pad + rows * (ch + label + pad) + label + sh + pad
    out = Image.new("RGBA", (width, height), BG)
    d = ImageDraw.Draw(out)
    for i, (im, ms) in enumerate(frames):
        x, y = pad + (i % cols) * (cw + pad), pad + (i // cols) * (ch + label + pad)
        tile = _checker(cw, ch, scale * 2)
        tile.alpha_composite(im.resize((cw, ch), Image.NEAREST))
        out.paste(tile, (x, y))
        d.text((x, y + ch + 1), f"{i:02d}  {ms} ms", fill=INK)
    y = pad + rows * (ch + label + pad)
    d.text(
        (pad, y),
        f"{name}: {len(frames)} frames, {sum(ms for _, ms in frames)} ms, {'loop' if entry['loop'] else 'once'}; at {small} px:",
        fill=INK,
    )
    for i, (im, _) in enumerate(frames):
        out.alpha_composite(im.resize((sw, sh), Image.LANCZOS), (pad + i * (sw + 4), y + label))
    path = root / "sheets" / f"{name}.png"
    path.parent.mkdir(exist_ok=True)
    out.save(path)
    return path


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sprite Preview</title>
<style>
:root{--bg:#f5f5f3;--card:#fff;--ink:#1d1d1f;--muted:#6b6b70;--line:#e6e6e2}
@media (prefers-color-scheme: dark){:root{--bg:#111113;--card:#1a1a1d;--ink:#ececee;--muted:#8e8e96;--line:#2a2a2f}}
*{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 system-ui,sans-serif}
main{max-width:1100px;margin:0 auto;padding:32px 16px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:14px}
figure{margin:0;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px;cursor:pointer}
img{display:block;width:100%;height:auto;image-rendering:pixelated;background:#000;border-radius:8px}
figcaption span{display:block;color:var(--muted);font-size:13px}
</style></head><body><main>
<h1>Sprite preview</h1>
<p>Each action plays at its real frame timing. One-shots replay after a pause; click a card to replay it now.</p>
<div class="grid">CARDS</div></main>
<script>
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
document.querySelectorAll('figure').forEach(fig => {
  const fr = JSON.parse(fig.dataset.frames), loop = fig.dataset.loop === 'true', img = fig.querySelector('img');
  let i = 0, t;
  const step = () => { img.src = fr[i][0]; const ms = fr[i][1]; i = (i + 1) % fr.length;
    t = setTimeout(step, i === 0 && !loop ? ms + 1500 : ms); };
  fig.addEventListener('click', () => { clearTimeout(t); i = 0; step(); });
  if (!still) step();
});
</script></body></html>
"""


def preview(root: Path) -> Path:
    """preview.html: one self-contained page (frames inlined) that plays every action at its real timing."""
    m = mf.load(root / "sprite.json")
    uris: dict[str, str] = {}
    cards = []
    for name, a in m["actions"].items():
        for f, _ in a["frames"]:
            if f not in uris:
                uris[f] = "data:image/png;base64," + base64.b64encode((root / f).read_bytes()).decode()
        frames = [[uris[f], ms] for f, ms in a["frames"]]
        total = sum(ms for _, ms in a["frames"])
        cards.append(
            f"<figure data-loop=\"{str(a['loop']).lower()}\" data-frames='{html.escape(json.dumps(frames))}'>"
            f'<img src="{frames[0][0]}" alt="{html.escape(name)}">'
            f"<figcaption><b>{html.escape(name)}</b> · {len(frames)} frames · {total / 1000:.1f} s · "
            f"{'loop' if a['loop'] else 'once'}<span>{html.escape(a.get('notes', ''))}</span></figcaption></figure>"
        )
    path = root / "preview.html"
    path.write_text(PAGE.replace("CARDS", "\n".join(cards)))
    return path
