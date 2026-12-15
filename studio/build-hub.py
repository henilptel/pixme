"""Build the pixme hub from the frames in anim/, into deploy/.

    ../.venv/bin/python build-hub.py            (from studio/; open deploy/index.html or parade.html to preview)

Publishing is GitHub's job: .github/workflows/hub.yml builds and deploys on every push to main that touches studio/,
so the hub always shows what is on main. Nothing is uploaded from a laptop.

A new animation is a folder anim/<name>/ with frame-NN.png (61 x 61) and anim.json
({"action", "loop", "frames": [{"file", "ms"}], "notes"}). This script does the rest:
  export/<name>/            976 px GIF, a still, and 976 px frames (remade when the frames are newer)
  export/<name>/<name>-1x.gif and export/wall-atlas.*   what the wall and diary draw from
  parade.html               its animation list (names, lengths, loops, the day each was made)
  deploy/                   the site: index.html, export/, vendor/, icons/, and every file to take
  deploy/f/<token>/         <name>.gif, -anim.png (APNG), -emoji.gif, -sheet.zip, -frames.zip,
                            index.json and README.txt; the token in .hub-token keeps links stable
The day an animation was made: hub-dates.json, else the day its anim.json was first committed.
Needs the pixme virtualenv (for pixme's GIF, APNG and sheet writers).
"""

import datetime
import json
import re
import secrets
import shutil
import subprocess
import zipfile
from pathlib import Path

from PIL import Image
from pixme.export import EMOJI, EMOJI_PX, _held, apng_bytes, fit_gif, sheet

D = Path(__file__).parent
OUT = D / "deploy"
HOLD = 1200  # ms a one-shot rests on its last frame before it loops, as pixme export does
BIG = 16  # 61 px -> 976 px

TOKEN_FILE = D / ".hub-token"
token = TOKEN_FILE.read_text().strip() if TOKEN_FILE.exists() else secrets.token_urlsafe(18)
TOKEN_FILE.write_text(token + "\n")

names = sorted(p.parent.name for p in (D / "anim").glob("*/anim.json"))
meta = {n: json.loads((D / "anim" / n / "anim.json").read_text()) for n in names}


def frames_of(n):
    return [(Image.open(D / "anim" / n / f["file"]).convert("RGBA"), f["ms"]) for f in meta[n]["frames"]]


def newest(folder):
    return max(p.stat().st_mtime for p in folder.iterdir())


# 1. Full-size files and the small wall GIFs, remade only when the frames changed.
made = []
for n in names:
    a, ex = D / "anim" / n, D / "export" / n
    if (ex / f"{n}.gif").exists() and (ex / f"{n}-1x.gif").exists() and newest(ex) >= newest(a):
        continue
    shutil.rmtree(ex, ignore_errors=True)
    (ex / "frames").mkdir(parents=True)
    fr = frames_of(n)
    big = [im.resize((im.width * BIG, im.height * BIG), Image.NEAREST) for im, _ in fr]
    for i, im in enumerate(big):
        im.save(ex / "frames" / f"frame-{i:02}.png")
    ms = [m for _, m in fr]
    big[0].save(ex / f"{n}.png")
    big[0].save(ex / f"{n}.gif", save_all=True, append_images=big[1:], duration=ms, loop=0, disposal=2)
    fr[0][0].save(ex / f"{n}-1x.gif", save_all=True, append_images=[im for im, _ in fr[1:]], duration=ms, loop=0, disposal=2)
    made.append(n)

# 2. The wall's atlas: every frame of every animation at 1x, one row each.
W = max(len(meta[n]["frames"]) for n in names)
atlas = Image.new("RGBA", (W * 61, len(names) * 61), (0, 0, 0, 0))
rows = {}
for r, n in enumerate(names):
    for i, (im, _) in enumerate(frames_of(n)):
        atlas.paste(im, (i * 61, r * 61))
    rows[n] = {"row": r, "d": [f["ms"] for f in meta[n]["frames"]]}
atlas.save(D / "export" / "wall-atlas.png", optimize=True)
(D / "export" / "wall-atlas.json").write_text(json.dumps(rows, separators=(",", ":")))

# 3. The page's animation list. The day an animation was made: hub-dates.json if it is listed there, else the day its
#    anim.json was first committed (so GitHub decides, and CI needs to write nothing back), else today (not committed).
dates_file = D / "hub-dates.json"
dates = json.loads(dates_file.read_text()) if dates_file.exists() else []
known = {n for n, _ in dates}
today = datetime.date.today().isoformat()


def first_commit(n):
    r = subprocess.run(
        ["git", "log", "--diff-filter=A", "--format=%as", "--", f"anim/{n}/anim.json"], cwd=D, capture_output=True, text=True
    )
    return (r.stdout.split() or [today])[-1]


dates = [[n, first_commit(n)] for n in names if n not in known] + [[n, d] for n, d in dates if n in names]
dates.sort(key=lambda x: x[1], reverse=True)  # newest day first; order within a day is kept
rowtext = [
    json.dumps(
        [n, d, sum(f["ms"] for f in meta[n]["frames"]), int(bool(meta[n].get("loop"))), meta[n].get("notes", "")[:240]],
        separators=(",", ":"),
        ensure_ascii=False,
    )
    for n, d in dates
]
page = (D / "parade.html").read_text()
block = (
    "// DATA:BEGIN (written by build-hub.py from anim/*/anim.json and hub-dates.json; edit those, not this)\nconst DATA = [\n "
    + ",\n ".join(rowtext)
    + "\n// DATA:END\n"
)
page = re.sub(r"// DATA:BEGIN.*?// DATA:END\n", lambda m: block, page, flags=re.S)
(D / "parade.html").write_text(page)  # the local page stays in step too

# 4. The site.
shutil.rmtree(OUT, ignore_errors=True)
F = OUT / "f" / token
F.mkdir(parents=True)
shutil.copytree(D / "vendor", OUT / "vendor")
shutil.copytree(D / "icons", OUT / "icons")
(OUT / "index.html").write_text(page.replace('const FILES_TOKEN = "";', f'const FILES_TOKEN = "{token}";'))
E = OUT / "export"
E.mkdir()
for f in ("wall-atlas.png", "wall-atlas.json"):
    shutil.copy(D / "export" / f, E / f)
for n in names:
    (E / n).mkdir()
    for f in (f"{n}.gif", f"{n}-1x.gif"):
        shutil.copy(D / "export" / n / f, E / n / f)
    loop = bool(meta[n].get("loop"))
    held = _held(frames_of(n), loop, HOLD)
    shutil.copy(D / "export" / n / f"{n}.gif", F / f"{n}.gif")
    (F / f"{n}-anim.png").write_bytes(apng_bytes(held, BIG))
    (F / f"{n}-emoji.gif").write_bytes(fit_gif(held, EMOJI_PX // 61, EMOJI_PX, None, EMOJI["slack"])[0])
    m = {"size": [61, 61], "actions": {n: {"loop": loop, "frames": [[f["file"], f["ms"]] for f in meta[n]["frames"]]}}}
    png, data = sheet(D / "anim" / n, m, [n], 1)
    data["meta"]["image"] = f"{n}-sheet.png"
    with zipfile.ZipFile(F / f"{n}-sheet.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(f"{n}-sheet.png", png)
        z.writestr(f"{n}-sheet.json", json.dumps(data, indent=1))
    with zipfile.ZipFile(F / f"{n}-frames.zip", "w", zipfile.ZIP_STORED) as z:
        for p in sorted((D / "export" / n / "frames").glob("*.png")):
            z.write(p, f"{n}/{p.name}")

(OUT / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
(OUT / "_headers").write_text("/*\n  X-Robots-Tag: noindex, nofollow\n")
(F / "index.json").write_text(
    json.dumps(
        {
            n: {
                k: f"{n}{s}"
                for k, s in (
                    ("gif", ".gif"),
                    ("apng", "-anim.png"),
                    ("emoji", "-emoji.gif"),
                    ("sheet", "-sheet.zip"),
                    ("frames", "-frames.zip"),
                )
            }
            for n in names
        },
        indent=1,
    )
)
base = f"https://pixme.henilbuilds.tech/f/{token}/"
(F / "README.txt").write_text(f"""pixme: animations of Henil's pixel avatar. Every file here is open to fetch.

Files, for every NAME listed in index.json:
  NAME.gif          976 x 976 px animated GIF (transparent)
  NAME-anim.png     976 x 976 px animated PNG (APNG)
  NAME-emoji.gif    128 x 128 px animated GIF, under 128 KB, for Slack and Discord emoji
  NAME-sheet.zip    sprite sheet PNG plus a JSON of frame positions and timings
  NAME-frames.zip   every frame as its own 976 x 976 PNG

The list, with each file name: index.json (in this folder).
Example: {base}celebrate.gif

The character is Henil's and all rights are reserved: use these for Henil's own posts, docs and chats only.
""")
size = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
new = [n for n, d in dates if d == today and n not in known]
print(
    f"{len(names)} animations, {size / 1e6:.1f} MB in {OUT}"
    + (f"; remade {', '.join(made)}" if made else "")
    + (f"; new today: {', '.join(new)}" if new else "")
)
