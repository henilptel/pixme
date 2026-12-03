"""pixme export: rendered frames -> files for READMEs, Slack, Discord, game engines and the web.

Pillow only, and deterministic: the same sprite gives the same bytes.
"""

from __future__ import annotations

import io
import json
import math
from collections import Counter
from pathlib import Path

from PIL import Image

from . import __version__
from . import manifest as mf
from .sdk import rgba

TARGETS = ("gif", "slack", "discord", "sheet", "apng")
EMOJI = {"slack": 128, "discord": 256}  # KiB budgets; Slack publishes none, 128 is the common report
EMOJI_PX = 128
NEAR = 4  # frames that differ in this many pixels or fewer count as near-identical
COLOURS = (64, 32, 16)  # the colour counts the budget tries, in order


def _crop_box(m: dict, target: str) -> tuple[int, int, int, int]:
    w, h = m["size"]
    if target in EMOJI and "visible" in m.get("hints", {}):
        x, y, vw, vh = m["hints"]["visible"]
        return (max(x, 0), max(y, 0), min(x + vw, w), min(y + vh, h))
    return (0, 0, w, h)


def _frames(root: Path, m: dict, name: str, box) -> list[tuple[Image.Image, int]]:
    cache: dict[str, Image.Image] = {}
    out = []
    for f, ms in m["actions"][name]["frames"]:
        if f not in cache:
            cache[f] = Image.open(root / f).convert("RGBA").crop(box)
        out.append((cache[f], ms))
    return out


def _held(frames, loop: bool, hold: int):
    """One-shots loop too, so they rest on their last frame for ``hold`` ms first."""
    if loop or not hold:
        return frames
    return frames[:-1] + [(frames[-1][0], frames[-1][1] + hold)]


def _diff(a: Image.Image, b: Image.Image) -> int:
    x, y = a.tobytes(), b.tobytes()
    return sum(x[i : i + 4] != y[i : i + 4] for i in range(0, len(x), 4))


def merge_near(frames):
    """Fold each frame within NEAR pixels of the one before into it: the later picture, both times.
    The later picture wins so a one-shot still ends exactly on its last frame."""
    out = [frames[0]]
    for im, ms in frames[1:]:
        if _diff(out[-1][0], im) <= NEAR:
            out[-1] = (im, out[-1][1] + ms)
        else:
            out.append((im, ms))
    return out


def _opaque_colours(frames) -> Counter:
    counts: Counter = Counter()
    seen = set()
    for im, _ in frames:
        if id(im) in seen:
            continue
        seen.add(id(im))
        for n, c in im.getcolors(im.width * im.height):
            if c[3] >= 128:
                counts[c[:3]] += n
    return counts


def cut_colours(frames, n: int):
    """At most ``n`` opaque colours: median cut weighted by use, no dithering. Alpha is kept."""
    counts = _opaque_colours(frames)
    if len(counts) <= n:
        return frames
    colours = sorted(counts)
    strip = Image.frombytes("RGB", (sum(counts.values()), 1), b"".join(bytes(c) * counts[c] for c in colours))
    q = strip.quantize(n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    idx, pal, at = q.tobytes(), q.getpalette(), 0
    lut = {}
    for c in colours:
        i = idx[at]
        lut[bytes(c)] = bytes(pal[3 * i : 3 * i + 3])
        at += counts[c]
    done: dict[int, Image.Image] = {}
    out = []
    for im, ms in frames:
        if id(im) not in done:
            b = im.tobytes()
            px = (lut[b[i : i + 3]] + b[i + 3 : i + 4] if b[i + 3] >= 128 else b[i : i + 4] for i in range(0, len(b), 4))
            done[id(im)] = Image.frombytes("RGBA", im.size, b"".join(px))
        out.append((done[id(im)], ms))
    return out


def gif_bytes(frames, scale: int, canvas: int | None = None, bg=None) -> bytes:
    """A looping GIF. Pixels under 50% alpha become index 0: transparent, or ``bg`` when given.
    One shared palette, sorted, so the bytes never depend on dict or set order."""
    frames = cut_colours(frames, 255)
    colours = sorted(_opaque_colours(frames))
    lut = {bytes(c): i + 1 for i, c in enumerate(colours)}
    palette = list(bg[:3] if bg else (0, 0, 0)) + [v for c in colours for v in c]
    pics = []
    for im, _ in frames:
        b = im.tobytes()
        p = Image.frombytes("P", im.size, bytes(lut[b[i : i + 3]] if b[i + 3] >= 128 else 0 for i in range(0, len(b), 4)))
        p = p.resize((im.width * scale, im.height * scale), Image.NEAREST)
        if canvas:
            c = Image.new("P", (canvas, canvas), 0)
            c.paste(p, ((canvas - p.width) // 2, (canvas - p.height) // 2))
            p = c
        p.putpalette(palette)
        pics.append(p)
    extra = {} if bg else {"transparency": 0}
    buf = io.BytesIO()
    pics[0].save(
        buf,
        "GIF",
        save_all=True,
        append_images=pics[1:],
        duration=[(ms + 5) // 10 * 10 for _, ms in frames],  # GIF counts in 10 ms; Pillow would truncate
        loop=0,
        disposal=2,
        optimize=False,
        **extra,
    )
    return buf.getvalue()


def fit_gif(frames, scale: int, canvas: int | None, bg, budget_kb: int | None) -> tuple[bytes, list[str]]:
    """Encode; when over the budget merge near-identical frames, then cut colours, then lower the scale.
    The scale goes last because it is the step that makes a file blurrier to look at.
    Returns the bytes and one line per step taken. Raises ValueError when nothing fits."""
    data = gif_bytes(frames, scale, canvas, bg)
    budget = budget_kb * 1024 if budget_kb else None
    steps: list[str] = []

    def over():
        return budget is not None and len(data) > budget

    def note(what):
        steps.append(f"over {budget_kb} KiB, {what}: {len(data) / 1024:.1f} KiB")

    if over():
        merged = merge_near(frames)
        if len(merged) < len(frames):
            frames = merged
            data = gif_bytes(frames, scale, canvas, bg)
            note(f"merged near-identical frames to {len(frames)}")
    for n in COLOURS:
        if not over():
            break
        if len(_opaque_colours(frames)) > n:
            frames = cut_colours(frames, n)
            data = gif_bytes(frames, scale, canvas, bg)
            note(f"{n} colours")
    while over() and scale > 1:
        scale -= 1
        data = gif_bytes(frames, scale, canvas, bg)
        note(f"scale {scale}x")
    if over():
        raise ValueError(f"still {len(data) / 1024:.1f} KiB after every step, over the {budget_kb} KiB budget; try a shorter action")
    return data, steps


def apng_bytes(frames, scale: int) -> bytes:
    pics = [im.resize((im.width * scale, im.height * scale), Image.NEAREST) for im, _ in frames]
    buf = io.BytesIO()
    pics[0].save(buf, "PNG", save_all=True, append_images=pics[1:], duration=[ms for _, ms in frames], loop=0)
    return buf.getvalue()


def sheet(root: Path, m: dict, names: list[str], scale: int) -> tuple[bytes, dict]:
    """sheet.png + Aseprite json-array data: one entry per frame in play order, identical frames packed once
    and sharing their rectangle, one frameTag per action (one-shots carry repeat "1", as Aseprite writes)."""
    w, h = m["size"]
    cells: dict[bytes, int] = {}
    pics: list[Image.Image] = []
    plan = []
    for name in names:
        for im, ms in _frames(root, m, name, (0, 0, w, h)):
            key = im.tobytes()
            if key not in cells:
                cells[key] = len(pics)
                pics.append(im)
            plan.append((name, cells[key], ms))
    cols = math.ceil(math.sqrt(len(pics)))
    cw, ch = w * scale, h * scale
    out = Image.new("RGBA", (cols * cw, math.ceil(len(pics) / cols) * ch), (0, 0, 0, 0))
    for i, im in enumerate(pics):
        out.paste(im.resize((cw, ch), Image.NEAREST), (i % cols * cw, i // cols * ch))
    frames, tags, count = [], [], Counter()
    for name, cell, ms in plan:
        frames.append(
            {
                "filename": f"{name} {count[name]}",
                "frame": {"x": cell % cols * cw, "y": cell // cols * ch, "w": cw, "h": ch},
                "rotated": False,
                "trimmed": False,
                "spriteSourceSize": {"x": 0, "y": 0, "w": cw, "h": ch},
                "sourceSize": {"w": cw, "h": ch},
                "duration": ms,
            }
        )
        count[name] += 1
    at = 0
    for name in names:
        tag = {"name": name, "from": at, "to": at + count[name] - 1, "direction": "forward"}
        if not m["actions"][name]["loop"]:
            tag["repeat"] = "1"
        tags.append(tag)
        at += count[name]
    meta = {
        "app": "https://github.com/henilptel/pixme",
        "version": __version__,
        "image": "sheet.png",
        "format": "RGBA8888",
        "size": {"w": out.width, "h": out.height},
        "scale": "1",
        "frameTags": tags,
    }
    buf = io.BytesIO()
    out.save(buf, "PNG")
    return buf.getvalue(), {"frames": frames, "meta": meta}


def export(
    root: Path,
    target: str,
    names: list[str] | None = None,
    out: Path | None = None,
    scale: int | None = None,
    bg: str | None = None,
    hold: int = 1200,
    max_kb: int | None = None,
) -> list[str]:
    """Write the target's files into ``out`` (default <root>/export/<target>). Returns lines to print."""
    if target not in TARGETS:
        raise ValueError(f"unknown target {target!r}; use one of {', '.join(TARGETS)}")
    if target in EMOJI and scale:
        raise ValueError(f"{target} picks the largest whole scale that fits {EMOJI_PX} px; drop --scale")
    if target in ("sheet", "apng") and (bg or max_kb):
        raise ValueError("--bg and --max-kb are for the GIF targets (gif, slack, discord)")
    if scale is not None and scale < 1 or hold < 0 or max_kb is not None and max_kb < 1:
        raise ValueError("--scale and --max-kb must be 1 or more, --hold 0 or more")
    m = mf.load(root / "sprite.json")
    names = names or list(m["actions"])
    for n in names:
        if n not in m["actions"]:
            raise ValueError(f"{n} is not rendered yet (run pixme render {n})")
    out = out or root / "export" / target
    out.mkdir(parents=True, exist_ok=True)
    lines = []

    def write(path: Path, data: bytes, what: str):
        path.write_bytes(data)
        lines.append(f"{path}  {len(data) / 1024:.1f} KiB  {what}")

    if target == "sheet":
        png, data = sheet(root, m, names, scale or 1)
        write(out / "sheet.png", png, f"{data['meta']['size']['w']}x{data['meta']['size']['h']}")
        rows = ",\n  ".join(json.dumps(f) for f in data["frames"])  # one frame per line, like Aseprite
        meta = json.dumps(data["meta"], indent=2).replace("\n", "\n ")
        text = '{"frames": [\n  ' + rows + '\n ],\n "meta": ' + meta + "\n}\n"
        write(out / "sheet.json", text.encode(), f"{len(data['frames'])} frames")
        return lines
    box = _crop_box(m, target)
    for name in names:
        frames = _held(_frames(root, m, name, box), m["actions"][name]["loop"], hold)
        if target == "apng":
            s = scale or 4
            write(out / f"{name}.png", apng_bytes(frames, s), f"{s}x")
            continue
        canvas = EMOJI_PX if target in EMOJI else None
        if canvas:
            s = EMOJI_PX // max(box[2] - box[0], box[3] - box[1])
            if s < 1:
                raise ValueError(f"the sprite is bigger than {EMOJI_PX} px; set hints.visible to the part to show")
        else:
            s = scale or 4
        data, steps = fit_gif(frames, s, canvas, rgba(bg) if bg else None, max_kb or EMOJI.get(target))
        lines += [f"{name}: {step}" for step in steps]
        write(out / f"{name}.gif", data, target)
    return lines
