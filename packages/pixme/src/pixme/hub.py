"""pixme hub: a static website of every action, to preview and download each format. Any static host serves it.

<out>/index.html            the page (hub_page/index.html with the sprite's data filled in)
<out>/export/               what the page draws from: wall-atlas.png + .json, <name>/<name>-1x.gif
<out>/vendor/               the GIF encoder the page uses to build GIFs in the browser
<out>/icons/                favicon, apple-touch and manifest icons, from the base image (or <dir>/hub-icons/)
<out>/files/                every file to take, plus index.json and README.txt (--secret: files/<random>/)
"""

from __future__ import annotations

import datetime
import html
import io
import json
import os
import re
import secrets
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from PIL import Image

from . import manifest as mf
from .export import _frames, _held, export, gif_bytes

PAGE = Path(__file__).parent / "hub_page"
OURS = ("index.html", "export", "vendor", "icons", "files", "robots.txt", "_headers")  # what a rebuild replaces
FILES = {"gif": ".gif", "apng": "-anim.png", "emoji": "-emoji.gif", "sheet": "-sheet.zip", "frames": "-frames.zip"}
ICON_BG = (31, 31, 29, 255)  # the page's dark ground, behind the home-screen icons


def _square(im: Image.Image, px: int) -> Image.Image:
    out = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    out.paste(im, ((px - im.width) // 2, (px - im.height) // 2))
    return out


def _icon(base: Image.Image, size: int, bg=None, margin: float = 0) -> Image.Image:
    box = base.getbbox() or (0, 0, base.width, base.height)
    im = base.crop(box)
    im = _square(im, max(im.size))
    inner = round(size * (1 - 2 * margin))
    im = im.resize((inner, inner), Image.NEAREST if inner >= im.width else Image.LANCZOS)
    out = Image.new("RGBA", (size, size), bg or (0, 0, 0, 0))
    out.alpha_composite(im, ((size - inner) // 2, (size - inner) // 2))
    return out


def _old(out: Path) -> tuple[dict, str | None]:
    """The last build's index.json (for the dates) and its secret folder name, if it had one."""
    for p in sorted((out / "files").glob("**/index.json")):
        token = p.parent.name if p.parent != out / "files" else None
        return json.loads(p.read_text()), token
    return {}, None


def _first_commit(root: Path, name: str) -> str | None:
    """The day git first saw actions/<name>.py, or None outside git (or before the first commit)."""
    try:
        r = subprocess.run(
            ["git", "log", "--diff-filter=A", "--format=%as", "--", f"actions/{name}.py"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    days = r.stdout.split() if r.returncode == 0 else []
    return days[-1] if days else None


def hub(root: Path, out: Path | None = None, title: str | None = None, secret: bool = False) -> str:
    """Write the hub folder. Returns a line to print."""
    m = mf.load(root / "sprite.json")
    names = list(m["actions"])
    if not names:
        raise ValueError("no rendered actions yet (run pixme render)")
    out = out or root / "hub"
    title = title or root.resolve().name
    # File names are <action><suffix>, so "wave" and "wave-anim" would overwrite each other's files.
    clash = [n for n in names for s in FILES.values() if s.startswith("-") and n + s.rsplit(".", 1)[0] in names]
    if clash:
        raise ValueError(f"action names collide with file names: {', '.join(sorted(set(clash)))}; rename one of each pair")
    # A rebuild replaces only the hub's own parts; it refuses a folder that holds something else.
    if out.exists() and any(out.iterdir()) and not any((out / "files").glob("**/index.json")):
        raise ValueError(f"{out} is not empty and is not a pixme hub; pick an empty folder")
    w, h = m["size"]
    px = max(w, h)
    scale = max(1, 1000 // px)  # the full files are about 1000 px, at a whole-number zoom
    big = px * scale

    # The day each action was made lives in <root>/hub-dates.json, next to sprite.json, so it travels with the sprite
    # (a fresh clone keeps it). A new action takes the last build's date, else the day git first saw its source
    # (the same on every machine and in CI), else the newest of its frame files; once.
    old, token = _old(out)
    dates_file = root / "hub-dates.json"
    made = json.loads(dates_file.read_text()) if dates_file.exists() else {}
    made = {n: d for n, d in made.items() if isinstance(d, str) and re.fullmatch(r"\d{4}-\d\d-\d\d", d)}  # bad entries: redo
    for n in names:
        if n not in made:
            if "made" in old.get(n, {}):
                made[n] = old[n]["made"]
            elif day := _first_commit(root, n):
                made[n] = day
            else:
                t = max((root / f).stat().st_mtime for f, _ in m["actions"][n]["frames"])
                made[n] = datetime.date.fromtimestamp(t).isoformat()
    dates_file.write_text(json.dumps(made, indent=1) + "\n")  # removed actions keep their day, should they return
    order = sorted(names, key=lambda n: made[n], reverse=True)  # newest day first; sprite.json order within a day

    # Build beside the old hub and swap at the end, so a failed build leaves the old one (and its links) intact.
    final, out = out, out / ".pixme-hub-build"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    # The secret part of the file links: PIXME_HUB_SECRET if set (a CI build has no last build to keep it from), else
    # the last build's, else new. A fixed secret must be a safe path segment.
    fixed = os.environ.get("PIXME_HUB_SECRET", "").strip() if secret else ""
    if fixed and not re.fullmatch(r"[A-Za-z0-9_-]{8,}", fixed):
        raise ValueError("PIXME_HUB_SECRET must be 8 or more of A-Z, a-z, 0-9, '-' and '_'")
    files_dir = f"files/{fixed or token or secrets.token_urlsafe(18)}" if secret else "files"
    F = out / files_dir
    E = out / "export"
    F.mkdir(parents=True)
    E.mkdir()

    # The wall: every frame of every action at 1x, one row per action, plus each frame's ms; and a small GIF each.
    box = (0, 0, w, h)
    longest = max(len(m["actions"][n]["frames"]) for n in names)
    atlas = Image.new("RGBA", (longest * px, len(order) * px), (0, 0, 0, 0))
    wall = {}
    for row, n in enumerate(order):
        frames = _frames(root, m, n, box)
        for i, (im, _) in enumerate(frames):
            atlas.paste(_square(im, px), (i * px, row * px))
        wall[n] = {"row": row, "d": [ms for _, ms in frames]}
        (E / n).mkdir()
        (E / n / f"{n}-1x.gif").write_bytes(gif_bytes(_held(frames, m["actions"][n]["loop"], 1200), 1, px))
        with zipfile.ZipFile(F / f"{n}-frames.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for i, (im, _) in enumerate(frames):
                z.writestr(f"{n}/{i:02d}.png", _png(im.resize((w * scale, h * scale), Image.NEAREST)))
    atlas.save(E / "wall-atlas.png")
    (E / "wall-atlas.json").write_text(json.dumps(wall, separators=(",", ":")))

    # The files to take: export.py writes them, named the way the page and index.json expect.
    export(root, "gif", out=F, scale=scale)
    export(root, "apng", out=F, scale=scale)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        export(root, "slack", out=tmp / "emoji")
        for n in names:
            (F / f"{n}.png").rename(F / f"{n}-anim.png")
            shutil.move(tmp / "emoji" / f"{n}.gif", F / f"{n}-emoji.gif")
            export(root, "sheet", [n], out=tmp / n)
            with zipfile.ZipFile(F / f"{n}-sheet.zip", "w", zipfile.ZIP_DEFLATED) as z:
                z.write(tmp / n / "sheet.png", f"{n}-sheet.png")
                z.write(tmp / n / "sheet.json", f"{n}-sheet.json")

    index = {}
    for n in order:
        a = m["actions"][n]
        index[n] = {k: n + s for k, s in FILES.items()} | {"made": made[n], "ms": sum(ms for _, ms in a["frames"]), "loop": a["loop"]}
    (F / "index.json").write_text(json.dumps(index, indent=1) + "\n")
    (F / "README.txt").write_text(f"""{title}: animations of a pixel sprite, made with pixme. Every file here is open to fetch.

Files, for every NAME listed in index.json (with the day it was made, its length in ms, and whether it loops):
  NAME.gif          {big} px animated GIF (transparent)
  NAME-anim.png     {big} px animated PNG (APNG)
  NAME-emoji.gif    128 x 128 px animated GIF, under 128 KB, for Slack and Discord emoji
  NAME-sheet.zip    sprite sheet PNG plus a JSON of frame positions and timings (Aseprite format)
  NAME-frames.zip   every frame as its own {big} px PNG

Links are relative to this folder. Example: {order[0]}.gif
""")

    # The page, its encoder and its icons.
    rows = [
        json.dumps(
            [n, made[n], index[n]["ms"], int(bool(index[n]["loop"])), m["actions"][n].get("notes", "")[:240]], separators=(",", ":")
        ).replace("<", "\\u003c")  # a note holding "</script>" must not end the page's script
        for n in order
    ]
    block = (
        "// DATA:BEGIN (written by pixme hub from sprite.json and hub-dates.json; edit those, not this)\n"
        f"const PX = {px}, BIG = {big}, FILES_DIR = {json.dumps(files_dir)};\nconst DATA = [\n " + ",\n ".join(rows) + "\n// DATA:END\n"
    )
    page = (PAGE / "index.html").read_text()
    page = re.sub(r"// DATA:BEGIN.*?// DATA:END\n", lambda _: block, page, flags=re.S).replace("{{title}}", html.escape(title))
    (out / "index.html").write_text(page)
    (out / "vendor").mkdir()
    for v in ("gifenc.esm.js", "gif-worker.js", "gifenc-LICENSE.txt"):
        shutil.copy(PAGE / v, out / "vendor" / v)
    icons = out / "icons"
    icons.mkdir()
    base = Image.open(root / m["base"]).convert("RGBA")
    own = root / "hub-icons"  # icons drawn by hand win over the ones made from the base, size by size
    for size in (32, 64):
        made = own / f"favicon-{size}.png"
        shutil.copy(made, icons / made.name) if made.is_file() else _icon(base, size).save(icons / made.name)
    for size in (180, 192, 512):
        made = own / f"icon-{size}.png"
        shutil.copy(made, icons / made.name) if made.is_file() else _icon(base, size, ICON_BG, 0.1).save(icons / made.name)
    bg = "#{:02x}{:02x}{:02x}".format(*ICON_BG[:3])
    manifest = {
        "name": title,
        "short_name": title,
        "start_url": "../",
        "scope": "../",
        "display": "standalone",
        "background_color": bg,
        "theme_color": bg,
        "icons": [{"src": f"icon-{s}.png", "sizes": f"{s}x{s}", "type": "image/png"} for s in (192, 512)],
    }
    (icons / "manifest.webmanifest").write_text(json.dumps(manifest, indent=1) + "\n")
    # Keep the hub out of search engines (_headers is read by Cloudflare and Netlify).
    (out / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    (out / "_headers").write_text("/*\n  X-Robots-Tag: noindex, nofollow\n")
    for name in OURS:
        p = final / name
        if p.is_dir():
            shutil.rmtree(p)
        else:
            p.unlink(missing_ok=True)
        if (out / name).exists():
            (out / name).rename(p)
    shutil.rmtree(out)
    out = final
    size = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    return f"{len(names)} animations, {size / 1e6:.1f} MB in {out} (files at {files_dir}/)"


def _png(im: Image.Image) -> bytes:
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()
