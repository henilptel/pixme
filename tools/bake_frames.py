"""Bake finished frames into a pixme action.

    .venv/bin/python tools/bake_frames.py SRC_DIR SPRITE_DIR [--name NAME]

SRC_DIR holds frame-NN.png files (same size as the sprite's base) and an anim.json:
{"action": "...", "loop": true|false, "frames": [{"file": "frame-00.png", "ms": 120}, ...], "notes": "..."}.
That is the format older pixel tools (and hand-drawn exports) produce.

It writes SPRITE_DIR/actions/NAME.py: each frame stored as its difference from the base, as runs of one colour,
rebuilt with Frame.fill in build(s). Colours the base does not have are added to sprite.json "accents", so
`pixme check` accepts them. Then run `pixme render NAME` and `pixme check NAME` as usual.

Use it for animations that were drawn some other way and should still play, check and export with pixme. An action
an agent writes by hand reads better; this one only replays pixels.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image


def hexc(c) -> str:
    return "#{:02X}{:02X}{:02X}".format(*c[:3]) + ("" if c[3] == 255 else f"{c[3]:02X}")


def runs(base, im) -> dict[str, list[tuple[int, int, int]]]:
    """{colour: [(x, y, width), ...]} for every pixel that differs from the base."""
    w, h = base.size
    b, f = base.load(), im.load()
    out: dict[str, list] = {}
    for y in range(h):
        x = 0
        while x < w:
            c = f[x, y]
            if c[3] == 0:
                c = (0, 0, 0, 0)
            bc = b[x, y] if b[x, y][3] else (0, 0, 0, 0)
            if c == bc:
                x += 1
                continue
            x1 = x + 1
            while x1 < w:
                c2 = f[x1, y] if f[x1, y][3] else (0, 0, 0, 0)
                bc2 = b[x1, y] if b[x1, y][3] else (0, 0, 0, 0)
                if c2 != c or c2 == bc2:
                    break
                x1 += 1
            out.setdefault(hexc(c), []).append((x, y, x1 - x))
            x = x1
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("src")
    p.add_argument("sprite")
    p.add_argument("--name")
    p.add_argument("--after", default="", help="the action this one starts from (its first frame is that one's last)")
    p.add_argument(
        "--lead-in",
        type=int,
        default=0,
        metavar="MS",
        help="hold the base this long first, for a one-shot whose drawn frames start mid-move",
    )
    p.add_argument("--notes", help="replace the notes from anim.json")
    a = p.parse_args()
    src, sprite = Path(a.src), Path(a.sprite)
    meta = json.loads((src / "anim.json").read_text())
    name = a.name or meta["action"]
    if a.notes:
        meta["notes"] = a.notes
    m = json.loads((sprite / "sprite.json").read_text())
    base = Image.open(sprite / m["base"]).convert("RGBA")
    base_colours = {hexc(c) for c in base.getdata() if c[3]}

    files, frames = [], []
    for fr in meta["frames"]:
        if fr["file"] not in files:
            files.append(fr["file"])
        frames.append((files.index(fr["file"]), int(fr["ms"])))
    diffs = []
    for f in files:
        im = Image.open(src / f).convert("RGBA")
        if im.size != base.size:
            raise SystemExit(f"{f} is {im.size}, the base is {base.size}")
        diffs.append(runs(base, im))

    new = sorted({c for d in diffs for c in d if c not in base_colours and len(c) == 7})
    accents = m.setdefault("accents", [])
    added = [c for c in new if c not in accents]
    accents.extend(added)
    (sprite / "sprite.json").write_text(json.dumps(m, indent=2) + "\n")

    lines = [
        f'"""{meta.get("notes", name)} (baked from frames by tools/bake_frames.py)."""',
        "",
        "from pixme.sdk import Action",
        "",
        "# Each pose: {colour: [(x, y, width), ...]}, the pixels that differ from the base.",
        "POSES = [",
    ]
    for d in diffs:
        lines.append("    {")
        for c in sorted(d):
            lines.append(f'        "{c}": {d[c]!r},')
        lines.append("    },")
    lines += [
        "]",
        f"# (pose, ms) in play order.\nFRAMES = {frames!r}",
        "",
        "",
        "def build(s):",
        f"    a = Action({name!r}, loop={bool(meta.get('loop'))!r}, notes={meta.get('notes', '')!r}"
        + (f", after={a.after!r})" if a.after else ")"),
        "    poses = []",
        "    for d in POSES:",
        "        f = s.base.copy()",
        "        for colour, rs in d.items():",
        "            for x, y, w in rs:",
        "                f.fill((x, y, w, 1), colour)",
        "        poses.append(f)",
        *([f"    a.hold(s.base, {a.lead_in})"] if a.lead_in else []),
        "    for i, ms in FRAMES:",
        "        a.hold(poses[i], ms)",
        "    return a",
        "",
    ]
    out = sprite / "actions" / f"{name}.py"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines))
    print(f"wrote {out} ({len(files)} poses, {len(frames)} frames); {len(added)} new accent colour(s)")


if __name__ == "__main__":
    main()
