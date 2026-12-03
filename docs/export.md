# Export

`pixme export` turns a rendered sprite (`sprite.json` + `frames/`) into files for one target:

```sh
pixme export TARGET [ACTION...] [--dir D] [--out DIR] [--scale N] [--bg '#RRGGBB'] [--hold MS] [--max-kb N]
```

It reads the sprite and never changes it. Files go to `<dir>/export/<target>/`, or to `--out`. With no
actions named, it exports every action. One line per file gives its path and size.

Output is deterministic: the same sprite and options give the same bytes.

## Targets

| Target | Writes | What it is |
| --- | --- | --- |
| `gif` | `<action>.gif` | For READMEs and docs. Nearest-neighbour zoom (`--scale`, default 4), transparent or `--bg`. |
| `slack` | `<action>.gif` | A 128x128 emoji, cropped to `hints.visible`. Budget 128 KiB. |
| `discord` | `<action>.gif` | A 128x128 emoji, cropped to `hints.visible`. Budget 256 KiB. |
| `sheet` | `sheet.png` + `sheet.json` | A sprite sheet with Aseprite json-array data, for game engines. Zoom `--scale`, default 1. |
| `apng` | `<action>.png` | An animated PNG with full alpha, for the web. Zoom `--scale`, default 4. |

### Timing and looping (gif, slack, discord, apng)

- Each frame keeps its time from `sprite.json`.
- Every file loops forever. A one-shot rests on its last frame for `--hold` ms (default 1200) before it starts
  again, so it does not look like a loop.
- GIF stores times in 10 ms steps: pixme rounds each time to the nearest step (Pillow alone would round down).
- Repeated frames in a row become one frame with both times.

### GIF transparency

GIF has one transparent colour and no half-transparent pixels. Pixels under 50% alpha become transparent,
or the `--bg` colour when it is given; the rest keep their colour at full alpha. Pixel art rarely has
anything in between. APNG keeps the full alpha.

### Slack and Discord

The frame is cropped to `hints.visible` when the sprite has one (the whole canvas otherwise), zoomed by the
largest whole number that fits 128 px, and centred on a 128x128 canvas. The demo's 48x48 box gives 2x,
96 px with 16 px around it. `--scale` is refused here.

| Target | Budget | Source |
| --- | --- | --- |
| `discord` | 256 KiB | Official: "Emojis and animated emojis have a maximum file size of 256 KiB" ([Discord developer docs, Emoji](https://discord.com/developers/docs/resources/emoji)); the API calls the image "the 128x128 emoji image". |
| `slack` | 128 KiB | **Not published by Slack.** Slack's help page ([Add custom emoji](https://slack.com/help/articles/206870177)) gives no number; 128 KB is what third-party guides report, and some say 64 KB. If Slack refuses a file, try `--max-kb 64`. |

`--max-kb N` sets another budget, in KiB (1024 bytes), for any GIF target, `gif` included (it has none by
default).

## When a file is over its budget

pixme makes it smaller in this order, and prints a line for each step (`idle: over 128 KiB, 32 colours: 120.4 KiB`).
The order keeps the file sharp: the scale goes last, because a smaller picture is the change you see most.

1. **Near-identical frames merged**: a frame 4 pixels or fewer away from the one before is folded into it
   (the later picture, both times), so a one-shot still ends on its exact last frame.
2. **Fewer colours**: 64, then 32, then 16, by median cut with no dithering. A sprite with fewer colours
   than a step skips it.
3. **A lower scale**, one whole number at a time, down to 1x. Pixels stay square.

If it still does not fit, the command fails (exit 1) and names the size. Then choose a shorter action, a
smaller `hints.visible` box, or a bigger `--max-kb` if the place allows it.

## The sprite sheet

`sheet.png` holds every distinct frame of the exported actions once, in a grid, in order of first use.
`sheet.json` follows Aseprite's `--format json-array` output, checked against Aseprite's exporter source
([doc_exporter.cpp](https://github.com/aseprite/aseprite/blob/main/src/app/doc_exporter.cpp)):

- `frames` is an array with one entry per frame **in play order**, every action one after the other. Each has
  `filename` (`"<action> <n>"`), `frame` {x, y, w, h} in the sheet, `rotated`, `trimmed`,
  `spriteSourceSize`, `sourceSize` and `duration` in ms. Frames with the same picture share one `frame`
  rectangle, as with Aseprite's `--merge-duplicates`.
- `meta.frameTags` has one tag per action: `name`, `from` and `to` (inclusive indexes into `frames`),
  `direction` (`"forward"`). A one-shot also has `"repeat": "1"`, the way Aseprite writes a tag that plays once.
- `meta.size` is the sheet's {w, h}; `meta.image` is `"sheet.png"`, `meta.format` `"RGBA8888"`, `meta.scale` `"1"`.

```json
{"frames": [
  {"filename": "blink 0", "frame": {"x": 0, "y": 0, "w": 61, "h": 61}, "rotated": false, "trimmed": false, "spriteSourceSize": {"x": 0, "y": 0, "w": 61, "h": 61}, "sourceSize": {"w": 61, "h": 61}, "duration": 120},
  {"filename": "blink 1", "frame": {"x": 61, "y": 0, "w": 61, "h": 61}, "rotated": false, "trimmed": false, "spriteSourceSize": {"x": 0, "y": 0, "w": 61, "h": 61}, "sourceSize": {"w": 61, "h": 61}, "duration": 50},
  ...
 ],
 "meta": {
   "app": "https://github.com/henilptel/pixme",
   "version": "0.1.0",
   "image": "sheet.png",
   "format": "RGBA8888",
   "size": {"w": 122, "h": 122},
   "scale": "1",
   "frameTags": [
     {"name": "blink", "from": 0, "to": 4, "direction": "forward", "repeat": "1"},
     {"name": "idle", "from": 5, "to": 9, "direction": "forward"}
   ]
 }
}
```

Tools that read Aseprite JSON, such as Phaser's `this.load.aseprite(...)` and `anims.createFromAseprite(...)`,
take the tags as animations.

## Examples

```sh
pixme export gif --dir me                      # me/export/gif/<action>.gif at 4x, transparent
pixme export gif idle --dir me --bg '#0D1117'  # on GitHub's dark background
pixme export slack --dir me                    # me/export/slack/<action>.gif, 128x128, <= 128 KiB
pixme export discord happy sad --dir me        # two Discord emoji
pixme export sheet --dir me --scale 2          # me/export/sheet/sheet.png + sheet.json
pixme export apng --dir me --out site/img      # animated PNGs for a web page
```
