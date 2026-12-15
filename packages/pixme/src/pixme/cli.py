"""pixme: picture -> sprite -> animated actions. Run `pixme <command> -h` for each command."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from . import manifest as mf
from .render import ActionError


def _box(text: str) -> tuple[int, int, int, int]:
    try:
        x, y, w, h = (int(v) for v in text.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError("give x,y,w,h, e.g. 10,30,20,16") from None
    return x, y, w, h


def _offset(text: str) -> tuple[float, float]:
    parts = [float(p) for p in text.split(",")]
    if len(parts) not in (1, 2):
        raise argparse.ArgumentTypeError("use N or X,Y")
    return (parts[0], parts[-1])


def cmd_init(args) -> int:
    from .grid import near_pairs, picture_to_base

    out = Path(args.out)
    if (out / "sprite.json").exists() and not args.force:
        print(f"{out / 'sprite.json'} exists; use --force to replace it", file=sys.stderr)
        return 1
    base, (cell, ox, oy, merge) = picture_to_base(args.picture, args.cell, args.offset, args.merge, args.bg_tolerance, args.raise_by)
    out.mkdir(parents=True, exist_ok=True)
    (out / "actions").mkdir(exist_ok=True)
    (out / "base.png").write_bytes(base.png())
    mf.save(out / "sprite.json", mf.new(base.width, base.height))
    how = "given" if args.cell else "detected"
    colours = base.colors()
    native = " (native size)" if cell == 1 and not args.cell else ""
    print(
        f"grid {how}: cell {cell:g} px{native}, offset {ox:g},{oy:g} -> {base.width}x{base.height}, {len(colours)} colours, merge {merge}"
    )
    near = near_pairs(colours, merge)
    if merge and near > len(colours) / 2:
        print(f"hint: {near} colour pairs are still closer than --merge {merge}: if noisy, try --merge {merge + 10}")
    top, bottom, left, right = base._span()
    if bottom >= 0:
        print(f"opaque pixels: x {left}..{right}, y {top}..{bottom} (box [{left}, {top}, {right - left + 1}, {bottom - top + 1}])")
    print(f"wrote {out / 'base.png'} and {out / 'sprite.json'}")
    return 0


def cmd_render(args) -> int:
    from .render import render

    for name in render(Path(args.dir), args.actions or None):
        print(f"rendered {name}")
    return 0


def cmd_check(args) -> int:
    from .check import check

    results = check(Path(args.dir), args.actions or None)
    for r in results:
        print(f"{r.status.upper():5} {r.action:16} {r.check:12} {r.message}")
    fails = sum(r.status == "fail" for r in results)
    actions = len({r.action for r in results if r.check not in ("hints", "outfit")})
    outfits = len({r.action for r in results if r.check == "outfit"})
    print(f"\n{actions} action(s){f', {outfits} outfit(s)' if outfits else ''}, {fails} failure(s)")
    return 1 if fails else 0


def cmd_outfit(args) -> int:
    from .outfit import outfit_names, render_outfit

    root = Path(args.dir)
    names = args.outfits or outfit_names(root)
    if not names:
        print("no outfits/*.py yet: see the pixel-outfit skill")
        return 1
    for n in names:
        print(render_outfit(root, n))
    return 0


def cmd_parts(args) -> int:
    from .look import parts

    print(parts(Path(args.dir)))
    return 0


def cmd_sheet(args) -> int:
    from .look import sheet, sheet_base

    root = Path(args.dir)
    if args.base:
        print(sheet_base(root, args.scale, args.small))
        return 0
    if args.all:
        from .look import overview

        for p in overview(root, args.outfit):
            print(p)
        return 0
    if args.outfit and args.parts:
        raise ValueError("--parts shows the plain frames' parts; leave out --outfit")
    if args.outfit:
        doc = root / "outfits" / args.outfit / "outfit.json"
        names = args.actions or (list(json.loads(doc.read_text())["actions"]) if doc.is_file() else [])
        for name in names:
            print(sheet(root, name, args.scale, args.small, outfit=args.outfit, crop=args.crop, frame=args.frame))
        return 0
    for name in args.actions or list(mf.load(root / "sprite.json")["actions"]):
        print(sheet(root, name, args.scale, args.small, crop=args.crop, parts=args.parts, frame=args.frame))
    return 0


def cmd_preview(args) -> int:
    from .look import preview

    print(preview(Path(args.dir)))
    return 0


def cmd_map(args) -> int:
    from .look import char_map
    from .sdk import Frame

    if len(args.rows) not in (0, 2):
        raise ValueError("give two rows, Y0 Y1, or none for every row")
    root = Path(args.dir)
    m = mf.load(root / "sprite.json")
    if args.parts:
        from .look import parts_map
        from .maps import base_frame
        from .outfit import tagged

        if args.action and args.action not in m["actions"]:
            raise ValueError(f"no action {args.action!r} in sprite.json")
        frames = m["actions"][args.action]["frames"] if args.action else []
        if args.action and not 0 <= args.frame < len(frames):
            raise ValueError(f"{args.action} has {len(frames)} frames: --frame 0 .. {len(frames) - 1}")
        f = tagged(root, frames[args.frame][0]) if args.action else base_frame(root, m["base"])
        print(parts_map(f, *args.rows))
    elif args.action:
        raise ValueError("--action needs --parts (pixme map prints the base's colours)")
    else:
        print(char_map(Frame.open(root / m["base"]), *args.rows))
    return 0


def cmd_export(args) -> int:
    from .export import export

    out = Path(args.out) if args.out else None
    for line in export(Path(args.dir), args.target, args.actions or None, out, args.scale, args.bg, args.hold, args.max_kb):
        print(line)
    return 0


def cmd_hub(args) -> int:
    from .hub import hub

    print(hub(Path(args.dir), Path(args.out) if args.out else None, args.title, args.secret))
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="pixme", description=__doc__)
    p.add_argument("--version", action="version", version=f"pixme {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("init", help="picture -> base.png + sprite.json")
    s.add_argument("picture")
    s.add_argument("--cell", type=float, help="cell size in picture pixels (default: detect; 1 if the picture is already native size)")
    s.add_argument("--offset", type=_offset, help="where the grid starts: N or X,Y (default: detect, or 0 with --cell)")
    s.add_argument("--raise", dest="raise_by", type=int, default=0, metavar="N", help="move the sprite up N rows, repeating the bottom row")
    s.add_argument("--merge", type=int, help="merge colours closer than this, sum of RGB differences (default: 0 on a clean grid, else 25)")
    s.add_argument("--bg-tolerance", type=int, default=40, help="how far from the corner colour still counts as background (default 40)")
    s.add_argument("--out", default=".", help="sprite folder to write (default: here)")
    s.add_argument("--force", action="store_true", help="replace an existing sprite.json")
    s.set_defaults(fn=cmd_init)

    for name, fn, text in (
        ("render", cmd_render, "run actions/*.py, write frames/ and update sprite.json"),
        ("check", cmd_check, "the machine checks; exit 1 on any failure"),
        ("sheet", cmd_sheet, "sheets/<action>.png: every frame big, plus a strip at small size"),
    ):
        s = sub.add_parser(name, help=text)
        s.add_argument("actions", nargs="*", metavar="ACTION", help="default: all")
        s.add_argument("--dir", default=".", help="sprite folder (default: here)")
        if name == "sheet":
            s.add_argument("--base", action="store_true", help="sheets/_base.png: the base alone, to judge init")
            s.add_argument("--outfit", help="sheets/<action>.<outfit>.png: each frame plain and as this outfit dresses it")
            s.add_argument("--all", action="store_true", help="sheets/_all.N.png (with --outfit: _all.<outfit>.N.png): every action")
            s.add_argument("--parts", action="store_true", help="sheets/<action>@parts.png: each frame beside its parts")
            s.add_argument("--frame", type=int, help="only this frame (play order), big: sheets/<action>.fN.png")
            s.add_argument("--crop", type=_box, help="x,y,w,h: only that part of each frame, to see single pixels (use --scale 12)")
            s.add_argument("--scale", type=int, default=6, help="zoom for the big frames (default 6)")
            s.add_argument("--small", type=int, default=32, help="size of the small strip in px (default 32)")
        s.set_defaults(fn=fn)

    s = sub.add_parser("preview", help="preview.html that plays every action at its real timing")
    s.add_argument("--dir", default=".", help="sprite folder (default: here)")
    s.set_defaults(fn=cmd_preview)

    s = sub.add_parser("map", help="print the base as text: one letter per colour, with row and column numbers")
    s.add_argument("rows", nargs="*", type=int, metavar="Y", help="Y0 Y1: only rows Y0 .. Y1-1 (default: all rows)")
    s.add_argument("--parts", action="store_true", help="one letter per part instead of per colour (the base's parts)")
    s.add_argument("--action", help="with --parts: a frame of this action instead of the base")
    s.add_argument("--frame", type=int, default=0, help="with --action: which frame, in play order (default 0)")
    s.add_argument("--dir", default=".", help="sprite folder (default: here)")
    s.set_defaults(fn=cmd_map)

    s = sub.add_parser("export", help="ready-to-use files: gif, slack, discord, sheet, apng")
    s.add_argument("target", choices=("gif", "slack", "discord", "sheet", "apng"))
    s.add_argument("actions", nargs="*", metavar="ACTION", help="default: all")
    s.add_argument("--dir", default=".", help="sprite folder (default: here)")
    s.add_argument("--out", help="folder to write (default: <dir>/export/<target>)")
    s.add_argument("--scale", type=int, help="whole-number zoom (default 4; sheet 1; slack and discord fit 128 px)")
    s.add_argument("--bg", help="solid #RRGGBB background for GIFs (default: transparent)")
    s.add_argument("--hold", type=int, default=1200, help="ms a one-shot rests on its last frame before it loops (default 1200)")
    s.add_argument("--max-kb", type=int, help="size budget in KiB (default: slack 128, discord 256, gif none)")
    s.set_defaults(fn=cmd_export)

    s = sub.add_parser("parts", help="the sprite's parts: propose base.parts.png, sheets/_base.parts.png, part colours")
    s.add_argument("--dir", default=".", help="sprite folder (default: here)")
    s.set_defaults(fn=cmd_parts)

    s = sub.add_parser("outfit", help="dress every action in outfits/<name>.py: write outfits/<name>/frames and outfit.json")
    s.add_argument("outfits", nargs="*", metavar="OUTFIT", help="default: all")
    s.add_argument("--dir", default=".", help="sprite folder (default: here)")
    s.set_defaults(fn=cmd_outfit)

    s = sub.add_parser("hub", help="a static website of every action, to preview and download each format")
    s.add_argument("--dir", default=".", help="sprite folder (default: here)")
    s.add_argument("--out", help="folder to write (default: <dir>/hub)")
    s.add_argument("--title", help="name on the page (default: the sprite folder's name)")
    s.add_argument("--secret", action="store_true", help="put the files under a random path, kept across rebuilds (or PIXME_HUB_SECRET)")
    s.set_defaults(fn=cmd_hub)

    args = p.parse_args(argv)
    try:
        return args.fn(args)
    except (ValueError, FileNotFoundError, ActionError) as e:  # an action's own exception keeps its traceback
        print(f"pixme {args.command}: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
