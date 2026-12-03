---
name: pixel-init
description: Turns a pixel-art picture (an avatar, a portrait, an upscaled sprite PNG) into a pixme sprite folder with base.png and sprite.json, at native pixel size. Use when the user wants to start animating a picture of themselves or a character, says "make my avatar a sprite", "pixelate", "set up pixme", or gives an image and no sprite.json exists yet. Also use to redo a base that came out wrong (blurred cells, wrong size, sprite too low).
license: MIT
---

# pixel-init: picture to base

Makes `base.png` (one image pixel per art pixel, clear background) and `sprite.json` (the manifest).
Every action is drawn on this base, so get it right before you animate.

## Run pixme

Use `pixme` if it is on PATH. Otherwise:
- once pixme is published: `uvx pixme ...` or `pipx run pixme ...`
- from a clone of the repo: `pip install -e packages/pixme` (in a venv), then `pixme ...`

## Steps

1. Run init on the picture, into a new folder:
   ```sh
   pixme init avatar.png --out me
   ```
   It prints what it found, for example
   `grid detected: cell 7.5 px, offset 2.2,0.29 -> 61x61, 47 colours`.
2. Look at the result big (step "Judge" below).
3. If it is wrong, run again with `--force` and the options in the table.
4. Add `hints` to `sprite.json` (see "Hints").

## Options

| Option | Pass it when |
| --- | --- |
| `--cell N` | The detected cell is wrong: the base has an odd size, doubled or missing rows, or features look chopped. Also pass it when you know the scale (a 64 px sprite saved at 512 px is `--cell 8`). Decimals are fine (`7.5`). |
| `--offset X,Y` (or `N`) | The cell is right but the grid starts in the wrong place: every cell takes the colour of its neighbour's edge, so outlines look doubled or smeared. Without it init detects the offset; with `--cell` alone it is 0. Try half a cell. |
| `--raise N` | The sprite sits too low: the target crops the top part (for example a square crop of the head) and the face is not in it, or there is empty space above the head. Moves the sprite up N rows and repeats the bottom row. |
| `--merge N` | Too many colours (noise from JPEG or scaling): raise it (default 16). Two real colours got merged: lower it. |
| `--bg-tolerance N` | Background is left around the sprite: raise it (default 40). Edge pixels of the sprite disappear: lower it. |
| `--force` | Replace an existing `sprite.json`. Without it init refuses. |

## Judge

Check these. If any fails, fix with the options above and run again.

| Look at | Good | Bad means |
| --- | --- | --- |
| Size | The number of art pixels across (often 32-64) | Twice or half the expected size: wrong `--cell` |
| Colours | Pixel art: tens of colours | Hundreds: wrong grid or not pixel art; raise `--merge` |
| Outlines | One pixel wide, sharp | Doubled or blurred: wrong `--offset` |
| Background | Clear all round | A band of background: raise `--bg-tolerance` |
| The face | Every feature present, same as the picture | A missing eye pixel: lower `--merge` |
| Position | The face where the target will show it | Too low: `--raise` |

To see the base big, render a one-frame action, look at its sheet, then delete it:

```sh
cd me
printf 'from pixme.sdk import Action\n\n\ndef build(s):\n    return Action("still").hold(s.base, 1000)\n' > actions/still.py
pixme render still && pixme sheet still --scale 8    # look at sheets/still.png
rm actions/still.py sheets/still.png && pixme render
```

## Hints

`init` writes no hints. Add them by hand to `sprite.json`, so actions can find the face. Boxes are
`[x, y, w, h]`, x from the left, y from the top. The names and their meaning are in the `pixel-animate` skill,
`references/SPEC.md`, section 12. A typical set:

```json
"hints": {
  "visible": [6, 0, 48, 48],
  "eyes": [[19, 24, 10, 4], [34, 24, 9, 4]],
  "mouth": [[28, 35, 6, 1]],
  "head": [0, 0, 61, 41],
  "neck": [24, 36, 13, 6]
}
```

To read coordinates, print a character map of some rows (one letter per colour, `.` for clear), with the
Python that has pixme installed:

```sh
python - me/base.png 20 32 <<'EOF'
import sys
from pixme.sdk import Frame, hexstr
f, y0, y1 = Frame.open(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
keys, sym = {}, "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
print("    " + "".join(str(x // 10) for x in range(f.width)))
print("    " + "".join(str(x % 10) for x in range(f.width)))
for y in range(y0, y1):
    print(f"{y:3} " + "".join("." if not f[x, y][3] else keys.setdefault(f[x, y], sym[len(keys) % 62]) for x in range(f.width)))
print(" ".join(f"{k}={hexstr(c)}" for c, k in keys.items()))
EOF
```

Then run `pixme render` (with no actions yet it only re-saves the manifest) to confirm `sprite.json` still
loads. A bad hint shape fails with a clear message.

## Done when

- The base looks like the picture at native size, with a clear background.
- `sprite.json` has the hints the planned actions need.
- Next: the `pixel-animate` skill.
