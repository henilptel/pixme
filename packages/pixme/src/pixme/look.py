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
    root: Path,
    name: str,
    scale: int = 6,
    small: int = 32,
    columns: int = 8,
    outfit: str | None = None,
    crop=None,
    parts: bool = False,
    frame: int | None = None,
) -> Path:
    """sheets/<name>.png: every frame at ``scale`` x (nearest neighbour, on a mid-grey checkerboard, labelled with
    index and ms), then a strip of every frame at ``small`` px, smoothed the way a small target shows it.
    With ``outfit``: each frame plain and dressed side by side, sheets/<name>.<outfit>.png. ``crop`` (x, y, w, h):
    only that part of every frame, to look at a few pixels closely. ``frame``: only that frame (play order), big.
    A crop or a single frame gets its own file name (.crop, .fN), so it never overwrites the whole sheet."""
    sfx = (f".f{frame}" if frame is not None else "") + (".crop" if crop else "")
    first = 0 if frame is None else frame

    def pick(items):
        if frame is None:
            return list(items)
        items = list(items)
        if not -len(items) <= frame < len(items):
            raise ValueError(f"{name} has {len(items)} frames; there is no frame {frame}")
        return [items[frame]]  # labelled with its own index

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
        for (pf, ms), (df, _) in pick(zip(plain, entry["frames"], strict=True)):  # plain left, dressed right
            a, b = open_(pf), open_(df)
            pair = Image.new("RGBA", (a.width * 2 + 1, a.height), (0, 0, 0, 0))
            pair.paste(a, (0, 0))
            pair.paste(b, (a.width + 1, 0))
            frames.append((pair, ms))
        title = f"{name}, plain | in {outfit}: {len(frames)} frames, {sum(ms for _, ms in frames)} ms"
        return _contact(frames, title, root / "sheets" / f"{name}.{outfit}{sfx}.png", scale, small, max(1, columns // 2), first)
    m = mf.load(root / "sprite.json")
    entry = m["actions"].get(name)
    if entry is None:
        raise ValueError(f"{name} is not rendered yet (run pixme render {name})")
    if parts:
        return _parts_sheet(root, name, pick(entry["frames"]), open_, crop, scale, small, columns, sfx, first)
    frames = [(open_(f), ms) for f, ms in pick(entry["frames"])]
    total = sum(ms for _, ms in frames)
    title = f"{name}: {len(frames)} frames, {total} ms, {'loop' if entry['loop'] else 'once'}"
    return _contact(frames, title, root / "sheets" / f"{name}{sfx}.png", scale, small, columns, first)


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


def parts(root: Path) -> str:
    """The sprite's parts: proposes base.parts.png (from the hints and colours) and base.under.png (what is under
    the clothes) when there are none, draws
    sheets/_base.parts.png (the base beside its parts) to check it, and lists, over every rendered frame, the
    colours of the parts an outfit replaces (garment, neck, sleeve by shade)."""
    from collections import Counter

    from .maps import BASE_PARTS, base_frame, map_png, propose, propose_under
    from .outfit import UNDER, tagged
    from .parts import SHOW

    m = mf.load(root / "sprite.json")
    lines = []
    if not (root / BASE_PARTS).is_file():
        (root / BASE_PARTS).write_bytes(map_png(propose(Frame.open(root / m["base"]), m.get("hints", {}))))
        lines.append(f"wrote {BASE_PARTS}, proposed from the hints: check it in sheets/_base.parts.png, then pixme render")
    base = base_frame(root, m["base"])
    if not (root / UNDER).is_file() and "neck" in m.get("hints", {}):
        from .sdk import Sprite

        under = propose_under(base, m["hints"], Sprite(base, [], [], m["hints"]).torso())
        (root / UNDER).write_bytes(under.png())
        lines.append(f"wrote {UNDER} (what is under the clothes: neck and bare shoulders), proposed: check it")
    pic = Image.new("RGBA", (base.width, base.height), SHOW["none"])
    for y in range(base.height):
        for x in range(base.width):
            if base[x, y][3]:
                pic.putpixel((x, y), SHOW[base.tag(x, y)[0]])
    im = Image.frombytes("RGBA", (base.width, base.height), base.tobytes())
    pair = Image.new("RGBA", (base.width * 2 + 1, base.height), (0, 0, 0, 0))
    pair.paste(im, (0, 0))
    pair.paste(pic, (base.width + 1, 0))
    _contact([(pair, None)], "base and its parts", root / "sheets" / "_base.parts.png", 6, 32, 1)
    seen, counts = set(), {}
    for a in m["actions"].values():
        for f in a["frames"]:
            if f[0] in seen or not (root / (f[0][:-4] + ".map.png")).is_file():
                continue
            seen.add(f[0])
            t = tagged(root, f[0])
            for y in range(t.height):
                for x in range(t.width):
                    part, _, extra = t.tag(x, y)
                    if part in ("garment", "neck", "sleeve", "prop", "effect", "worn", "overlay"):
                        key = f"sleeve, shade {extra}" if part == "sleeve" else part
                        counts.setdefault(key, Counter())[hexstr(t[x, y])] += 1
    if not lines:
        lines.append(f"{BASE_PARTS} and {UNDER} are there (delete one to propose it again)")
    lines.append(f"colours by part over {len(seen)} frames, most used first: an outfit replaces garment, neck and sleeve;")
    lines.append("keep its colours apart from the prop, effect, worn and overlay ones, or those get lost against it")
    for key in sorted(counts):
        top = ", ".join(c for c, _ in counts[key].most_common(8))
        lines.append(f"  {key:16s} {top}")
    return "\n".join(lines)


def _parts_sheet(root: Path, name: str, frames_in: list, open_, crop, scale: int, small: int, columns: int, sfx: str, first: int) -> Path:
    """sheets/<name>.parts.png: each frame beside its parts, in the colours of pixme.parts.SHOW."""
    from .outfit import tagged
    from .parts import SHOW

    frames = []
    for f, ms in frames_in:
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
    return _contact(frames, title, root / "sheets" / f"{name}@parts{sfx}.png", scale, small, max(1, columns // 2), first)


def sheet_base(root: Path, scale: int = 6, small: int = 32) -> Path:
    """sheets/_base.png: the base alone, big and small, to judge init. The name cannot clash with an action."""
    m = mf.load(root / "sprite.json")
    im = Image.open(root / m["base"]).convert("RGBA")
    title = f"base: {im.width}x{im.height}, {len(Frame.open(root / m['base']).colors())} colours"
    return _contact([(im, None)], title, root / "sheets" / "_base.png", scale, small, 1)


def _contact(frames: list, title: str, path: Path, scale: int, small: int, columns: int, first: int = 0) -> Path:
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
        d.text((x, y + ch + 1), f"{first + i:02d}  {ms} ms" if ms is not None else f"{w}x{h} at {scale}x", fill=INK)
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


PART_LETTERS = {"skin": "s", "ear": "e", "neck": "n", "hair": "h", "outline": "o", "feature": "f", "eye": "y", "brow": "b",
                "mouth": "m", "overlay": "v", "garment": "g", "garment_back": "k", "sleeve": "l", "hand": "a", "prop": "p",
                "effect": "x", "worn": "w", "face_wear": "z", "behind": "d"}  # fmt: skip


def parts_map(f: Frame, y0: int = 0, y1: int | None = None) -> str:
    """Rows y0 .. y1-1 of a tagged frame as text, one letter per part (the key below), ``.`` for clear."""
    y1 = f.height if y1 is None else min(y1, f.height)
    lines = ["    " + "".join(str(x // 10 % 10) for x in range(f.width)), "    " + "".join(str(x % 10) for x in range(f.width))]
    used = set()
    for y in range(max(y0, 0), y1):
        row = ""
        for x in range(f.width):
            part = f.tag(x, y)[0] if f[x, y][3] else None
            row += "." if part is None else PART_LETTERS.get(part, "?")
            used.add(part)
        lines.append(f"{y:3} {row}")
    lines.append(" ".join(f"{k}={p}" for p, k in PART_LETTERS.items() if p in used))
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
