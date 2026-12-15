---
name: pixel-init
description: Turns a pixel-art picture (an avatar, a portrait, an upscaled sprite PNG) into a pixme sprite folder with base.png and sprite.json, at native pixel size. Use when the user wants to start animating a picture of themselves or a character, says "make my avatar a sprite", "pixelate", "set up pixme", or gives an image and no sprite.json exists yet. Also use to redo a base that came out wrong (blurred cells, wrong size, sprite too low).
license: MIT
---

# pixel-init: picture to base

Makes `base.png` (one image pixel per art pixel, clear background) and `sprite.json` (the manifest).
Every animation is drawn on this base, so get it right before you animate.

If the picture is a photo or smooth art, not pixel art (no even square blocks, hundreds of colours), do not run
`pixme init` on it: pixme keeps pixels, it does not draw them. Tell the user, and offer the three ways in
[docs/pixel-avatar.md](https://github.com/henilptel/pixme/blob/main/docs/pixel-avatar.md): the easiest is an image
model with the ready prompt there (then check the grid); the others are drawing it by hand, or a pixelate tool plus
cleanup.

## Run pixme

Run `pixme --version` first. If it prints a version, pixme is installed: use `pixme` as written below.

Only if it says `command not found`: the skills do not bring the engine. With the user's OK, install it once
(Python 3.11 or later) as [docs/install.md](https://github.com/henilptel/pixme/blob/main/docs/install.md)
says: clone `https://github.com/henilptel/pixme`, and in the clone run

```sh
python3 -m venv .venv && .venv/bin/pip install -e packages/pixme
```

Then ask the user to put the clone's `.venv/bin` on PATH, or call that `pixme` by its full path.

Once pixme is on PyPI, `uvx pixme ...` or `pipx run pixme ...` works without a clone.

## Steps

1. Run init on the picture, into a new folder (without `--out` it writes into the current folder):
   ```sh
   pixme init avatar.png --out me
   ```
   It prints what it found, for example
   ```
   grid detected: cell 7.5 px, offset 2.2,0.29 -> 61x61, 25 colours, merge 25
   opaque pixels: x 4..59, y 4..60 (box [4, 4, 56, 57])
   wrote me/base.png and me/sprite.json
   ```
   A picture that is already pixel art at its real size (40-80 px) prints `cell 1 px (native size)` and keeps
   every pixel and colour as it is.
   The opaque box is where the sprite is on the canvas: a start for `hints.visible`, not the final box.
   Leave room beside the head for hands and props (a wave's hand is about 1/3 of the face wide), up to the
   canvas edge.
2. Look at the result big: `pixme sheet --base --dir me`, then open `me/sheets/_base.png` (step "Judge" below).
3. If it is wrong, run again with `--force` and the options in the table.
4. Add `hints` to `sprite.json` (see "Hints").
5. Give the sprite its parts: `pixme parts --dir me`. It proposes `base.parts.png` (what each pixel of the rest
   pose is: hair, skin, outline, the face's features, neck, garment) and `base.under.png` (what is under the clothes:
   the neck curving out into bare shoulders), and draws `me/sheets/_base.parts.png`. Show the user both once
   (see "Parts"). Every frame rendered from now on gets a parts map, which outfits and `pixme check` use.

Every command here is a `pixme` command, so a `Bash(pixme:*)` permission covers them all. Do not write
temporary actions or scripts to look at the base.
Write files with the Write or Edit tool; read the references with Read.

## Options

| Option | Pass it when |
| --- | --- |
| `--cell N` | The detected cell is wrong: the base has an odd size, doubled or missing rows, or features look chopped. Also pass it when you know the scale (a 64 px sprite saved at 512 px is `--cell 8`). Decimals are fine (`7.5`). A native-size picture read as a tiny grid (9x9 instead of 61x61): `--cell 1`. |
| `--offset X,Y` (or `N`) | The cell is right but the grid starts in the wrong place: every cell takes the colour of its neighbour's edge, so outlines look doubled or smeared. Without it init detects the offset; with `--cell` alone it is 0. Try half a cell. |
| `--raise N` | The sprite sits too low: the target crops the top part (for example a square crop of the head) and the face is not in it, or there is empty space above the head. Moves the sprite up N rows and repeats the bottom row. |
| `--merge N` | Too many colours (noise from JPEG or scaling), or init prints a `hint:` line: raise it (default 25 for an upscaled picture, 0 for a native-size one). Two real colours got merged: lower it, or `--merge 0` to keep every colour. |
| `--bg-tolerance N` | Background is left around the sprite: raise it (default 40). Edge pixels of the sprite disappear: lower it. A picture with transparent pixels keeps its own background and ignores this. |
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

To see the base big, `pixme sheet --base --dir me --scale 8` and open `me/sheets/_base.png`: the base at 8x on a
grey checker, then at 32 px. It writes no action, so there is nothing to delete.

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
  "neck": [24, 36, 13, 6],
  "crown": 9
}
```

`crown` is a row: the head's rows above it are the top of the hair, which lands a frame late when the head moves
(often the rows above the forehead). `s.move` uses it.

Read coordinates from the character map, never by guessing from the picture. Print the **whole** map first
(one letter per colour, `.` for clear, column numbers on top, the row number on the left, the colour of each
letter at the end):

```sh
pixme map --dir me          # every row
pixme map 20 32 --dir me    # rows 20 to 31 only, to look closer
```

The head box must hold every opaque pixel above the neck: the hair, the ears, the top of the head. Read the
top row and the left and right ends of the hair from the full map, not from the face rows.

Then run `pixme check --dir me` to confirm `sprite.json` still loads. A bad hint shape fails with a clear
message. A note such as
`NOTE  sprite.json      hints        hints.head misses 20 opaque pixel(s) above the neck (row 15), first at (6, 1)`
means the head box leaves part of the head behind when it moves: widen it, or add a box, until the note goes.

## Parts

In `sheets/_base.parts.png` the base sits beside its parts in flat colours: hair brown, face skin peach, neck a
darker peach, the line round the face black, eyes, brows, mouth and blush blue, the clothes green. Check:
- every hair pixel is hair (including strands over the face), and the clothes are green down to the neckline;
- the eyes, brows, mouth and blush are blue, the nose too or skin;
- the under-layer (`base.under.png`) has the neck with its own outline and skin, curving out at its foot into
  bare shoulders that slope down to the arms, both sides alike.
Fix a wrong pixel by editing the PNG (part ids in `pixme.parts.PARTS`; or adjust the hints and delete the file to
propose again), then `pixme render`.

## Done when

- The base looks like the picture at native size, with a clear background.
- `sprite.json` has the hints the planned actions need, and `pixme check` prints no `hints` note.
- `base.parts.png` and `base.under.png` exist and the user has seen them.
- Next: the `pixel-animate` skill.
