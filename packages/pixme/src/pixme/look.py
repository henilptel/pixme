"""Pictures for eyes: a contact sheet per action (for an agent to look at) and a preview page (for people)."""

from __future__ import annotations

import base64
import html
import json
from pathlib import Path

from PIL import Image, ImageDraw

from . import manifest as mf
from .sdk import Frame, hexstr

BG, INK = (32, 32, 36, 255), (220, 220, 225, 255)
# Frames sit on a mid-grey checker: dark outlines and light highlights both stand out from it.
TILE, CHECK = (118, 118, 124, 255), (140, 140, 146, 255)


def _checker(w: int, h: int, step: int) -> Image.Image:
    im = Image.new("RGBA", (w, h), TILE)
    d = ImageDraw.Draw(im)
    for y in range(0, h, step):
        for x in range((y // step % 2) * step, w, step * 2):
            d.rectangle([x, y, x + step - 1, y + step - 1], fill=CHECK)
    return im


def sheet(
    root: Path, name: str, scale: int = 6, small: int = 32, columns: int = 8, outfit: str | None = None, crop=None, parts: bool = False
) -> Path:
    """sheets/<name>.png: every frame at ``scale`` x (nearest neighbour, on a mid-grey checkerboard, labelled with
    index and ms), then a strip of every frame at ``small`` px, smoothed the way a small target shows it.
    With ``outfit``: each frame plain and dressed side by side, sheets/<name>.<outfit>.png. ``crop`` (x, y, w, h):
    only that part of every frame, to look at a few pixels closely."""

    def open_(f):
        im = Image.open(root / f).convert("RGBA")
        return im.crop((crop[0], crop[1], crop[0] + crop[2], crop[1] + crop[3])) if crop else im

    if outfit:
        doc_path = root / "outfits" / outfit / "outfit.json"
        if not doc_path.is_file():
            raise ValueError(f"the {outfit} outfit is not rendered yet (run pixme outfit {outfit})")
        doc = json.loads(doc_path.read_text())
        entry = doc["actions"].get(name)
        if entry is None:
            why = doc.get("left_out", {}).get(name, "not an action")
            raise ValueError(f"{name} is not shown with {outfit}: {why}")
        plain = mf.load(root / "sprite.json")["actions"][name]["frames"]
        frames = []
        for (pf, ms), (df, _) in zip(plain, entry["frames"], strict=True):  # plain on the left, dressed on the right
            a, b = open_(pf), open_(df)
            pair = Image.new("RGBA", (a.width * 2 + 1, a.height), (0, 0, 0, 0))
            pair.paste(a, (0, 0))
            pair.paste(b, (a.width + 1, 0))
            frames.append((pair, ms))
        title = f"{name}, plain | in {outfit}: {len(frames)} frames, {sum(ms for _, ms in frames)} ms"
        return _contact(frames, title, root / "sheets" / f"{name}.{outfit}.png", scale, small, max(1, columns // 2))
    m = mf.load(root / "sprite.json")
    entry = m["actions"].get(name)
    if entry is None:
        raise ValueError(f"{name} is not rendered yet (run pixme render {name})")
    if parts:
        return _parts_sheet(root, name, entry, open_, crop, scale, small, columns)
    frames = [(open_(f), ms) for f, ms in entry["frames"]]
    total = sum(ms for _, ms in frames)
    title = f"{name}: {len(frames)} frames, {total} ms, {'loop' if entry['loop'] else 'once'}"
    return _contact(frames, title, root / "sheets" / f"{name}.png", scale, small, columns)


def overview(root: Path, outfit: str | None = None, scale: int = 2, per_page: int = 11) -> list[Path]:
    """sheets/_all.N.png (or _all.<outfit>.N.png): every action, a row each, every distinct frame at ``scale`` x,
    named, ``per_page`` actions to an image. The quick way to see that nothing is broken before looking closer."""
    if outfit:
        doc = json.loads((root / "outfits" / outfit / "outfit.json").read_text())
        actions, stem = doc["actions"], f"_all.{outfit}"
    else:
        actions, stem = mf.load(root / "sprite.json")["actions"], "_all"
    for old in (root / "sheets").glob(f"{stem}.*png"):
        if old.name.removeprefix(stem + ".").removesuffix(".png").isdigit():
            old.unlink()
    rows = []
    for n, a in actions.items():
        files = list(dict.fromkeys(f for f, _ in a["frames"]))
        rows.append((n, [Image.open(root / f).convert("RGBA") for f in files]))
    w, h = rows[0][1][0].size
    cw, ch, pad, label = w * scale, h * scale, 4, 110
    paths = []
    for k in range(0, len(rows), per_page):
        page = rows[k : k + per_page]
        width = label + max(len(fs) for _, fs in page) * (cw + pad) + pad
        out = Image.new("RGBA", (width, pad + len(page) * (ch + pad)), BG)
        d = ImageDraw.Draw(out)
        for r, (n, fs) in enumerate(page):
            y = pad + r * (ch + pad)
            d.text((pad, y + ch // 2 - 6), n, fill=INK)
            for i, im in enumerate(fs):
                tile = _checker(cw, ch, scale * 2)
                tile.alpha_composite(im.resize((cw, ch), Image.NEAREST))
                out.paste(tile, (label + i * (cw + pad), y))
        path = root / "sheets" / f"{stem}.{k // per_page + 1}.png"
        path.parent.mkdir(exist_ok=True)
        out.save(path)
        paths.append(path)
    return paths


def colours(root: Path, everything: bool = False) -> str:
    """The colours to know for an outfit: the body's (base, outside hints.head) and the ones actions add."""
    m = mf.load(root / "sprite.json")
    base = Frame.open(root / m["base"])
    heads = m.get("hints", {}).get("head") or []
    heads = heads if heads and isinstance(heads[0], list) else [heads] if heads else []

    def in_head(x, y):
        return any(bx <= x < bx + bw and by <= y < by + bh for bx, by, bw, bh in heads)

    body, head = {}, {}
    for y in range(base.height):
        for x in range(base.width):
            c = base[x, y]
            if c[3]:
                (head if in_head(x, y) else body)[c] = (head if in_head(x, y) else body).get(c, 0) + 1
    added, drawn = {}, {}  # drawn: {body colour: {action: px}} where an action draws it away from where the base has it
    for n, a in m["actions"].items():
        bodies = [v[4:6] if v and v[4] is not None else (0, 0) for v in a.get("anchors") or [None] * len(a["frames"])]
        for f, (bx, by) in dict(zip((f for f, _ in a["frames"]), bodies, strict=True)).items():
            fr = Frame.open(root / f)
            for y in range(fr.height):
                for x in range(fr.width):
                    c = fr[x, y]
                    q = (x - bx, y - by)
                    at = base[q] if 0 <= q[0] < base.width and 0 <= q[1] < base.height else None
                    if c in body and c not in head and c != at and not in_head(x, y):
                        e = drawn.setdefault(c, {})
                        e[n] = e.get(n, 0) + 1
                    if c[3] and c not in body and c not in head:
                        e = added.setdefault(c, {"px": 0, "actions": set()})
                        e["px"] += 1
                        e["actions"].add(n)
    lines = ["The body (base pixels outside hints.head), most used first. The old clothes' fill shades are here:"]
    for c, k in sorted(body.items(), key=lambda t: -t[1]):
        note = "  (also in the head)" if c in head else ""
        big = {n: v for n, v in drawn.get(c, {}).items() if v > max(60, 20 * k)}
        if big:  # far more of it in an action than on the body: a prop's colour too
            top = sorted(big.items(), key=lambda t: -t[1])[:3]
            note += "  PROP? an action draws far more: " + ", ".join(f"{n} {v} px" for n, v in top)
        lines.append(f"  {hexstr(c)}  {k:4d} px{note}")
    lines.append("  A PROP? colour in recolor recolours that prop: leave it out, or list the prop's other colours in props.")
    lines.append("Colours the actions add (not in the base), most used first: a sleeve's own shades, props, a tint:")
    rows = sorted(added.items(), key=lambda t: -t[1]["px"])
    for c, e in rows if everything else rows[:25]:
        acts = sorted(e["actions"])
        lines.append(f"  {hexstr(c)}  {e['px']:5d} px in {len(acts)} action(s): {', '.join(acts[:6])}{' ...' if len(acts) > 6 else ''}")
    if len(rows) > 25 and not everything:
        lines.append(f"  ... and {len(rows) - 25} more, each under {rows[25][1]['px'] + 1} px (pixme colors --all lists them)")
    return "\n".join(lines)


def _parts_sheet(root: Path, name: str, entry: dict, open_, crop, scale: int, small: int, columns: int) -> Path:
    """sheets/<name>.parts.png: each frame beside its parts, in the colours of pixme.parts.SHOW."""
    from .outfit import tagged
    from .parts import SHOW

    frames = []
    for f, ms in entry["frames"]:
        t = tagged(root, f)
        pic = Image.new("RGBA", (t.width, t.height), SHOW["none"])
        for y in range(t.height):
            for x in range(t.width):
                if t[x, y][3]:
                    pic.putpixel((x, y), SHOW[t.tag(x, y)[0]])
        if crop:
            pic = pic.crop((crop[0], crop[1], crop[0] + crop[2], crop[1] + crop[3]))
        a = open_(f)
        pair = Image.new("RGBA", (a.width * 2 + 1, a.height), (0, 0, 0, 0))
        pair.paste(a, (0, 0))
        pair.paste(pic, (a.width + 1, 0))
        frames.append((pair, ms))
    title = f"{name}: each frame and its parts"
    return _contact(frames, title, root / "sheets" / f"{name}.parts.png", scale, small, max(1, columns // 2))


def sheet_base(root: Path, scale: int = 6, small: int = 32) -> Path:
    """sheets/_base.png: the base alone, big and small, to judge init. The name cannot clash with an action."""
    m = mf.load(root / "sprite.json")
    im = Image.open(root / m["base"]).convert("RGBA")
    title = f"base: {im.width}x{im.height}, {len(Frame.open(root / m['base']).colors())} colours"
    return _contact([(im, None)], title, root / "sheets" / "_base.png", scale, small, 1)


def _contact(frames: list, title: str, path: Path, scale: int, small: int, columns: int) -> Path:
    w, h = frames[0][0].size
    cw, ch, pad, label = w * scale, h * scale, 8, 14
    cols = min(columns, len(frames))
    rows = -(-len(frames) // cols)
    sw = small * w // max(w, h)
    sh = small * h // max(w, h)
    width = max(pad + cols * (cw + pad), pad + len(frames) * (sw + 4) + pad, pad + 7 * len(title) + 70)
    height = pad + rows * (ch + label + pad) + label + sh + pad
    out = Image.new("RGBA", (width, height), BG)
    d = ImageDraw.Draw(out)
    for i, (im, ms) in enumerate(frames):
        x, y = pad + (i % cols) * (cw + pad), pad + (i // cols) * (ch + label + pad)
        tile = _checker(cw, ch, scale * 2)
        tile.alpha_composite(im.resize((cw, ch), Image.NEAREST))
        out.paste(tile, (x, y))
        d.text((x, y + ch + 1), f"{i:02d}  {ms} ms" if ms is not None else f"{w}x{h} at {scale}x", fill=INK)
    y = pad + rows * (ch + label + pad)
    d.text((pad, y), f"{title}; at {small} px:", fill=INK)
    for i, (im, _) in enumerate(frames):
        tile = Image.new("RGBA", (sw, sh), TILE)
        tile.alpha_composite(im.resize((sw, sh), Image.LANCZOS))
        out.paste(tile, (pad + i * (sw + 4), y + label))
    path.parent.mkdir(exist_ok=True)
    out.save(path)
    return path


SYMBOLS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"


def char_map(f: Frame, y0: int = 0, y1: int | None = None) -> str:
    """Rows y0 .. y1-1 of a frame as text: one letter per colour, ``.`` for clear, column numbers on top
    (tens, then ones), the row number on the left, and the colour of each letter below."""
    y1 = f.height if y1 is None else min(y1, f.height)
    keys: dict = {}
    # ponytail: 62 letters, then they repeat; a base with more colours than that needs a better init first.
    lines = ["    " + "".join(str(x // 10 % 10) for x in range(f.width)), "    " + "".join(str(x % 10) for x in range(f.width))]
    for y in range(max(y0, 0), y1):
        row = "".join("." if not f[x, y][3] else keys.setdefault(f[x, y], SYMBOLS[len(keys) % 62]) for x in range(f.width))
        lines.append(f"{y:3} {row}")
    lines.append(" ".join(f"{k}={hexstr(c)}" for c, k in keys.items()))
    return "\n".join(lines)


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
