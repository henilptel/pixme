---
name: pixel-export
description: Exports a pixme sprite's rendered actions as ready-to-use files with `pixme export`, a looping GIF for a README, a Slack or Discord emoji GIF inside its size limit, an Aseprite-style sprite sheet (PNG + JSON) for game engines, or an animated PNG for the web. Use when the user wants to use, share, post, upload or embed their animated sprite somewhere, asks for a GIF, emoji, sticker, sprite sheet or APNG, or names a place such as a README, Slack, Discord, a game engine or a website.
license: MIT
---

# pixel-export: use it everywhere

`pixme export` turns rendered frames into files for one target at a time. It only reads `sprite.json` and
`frames/`; it never changes the sprite.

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

The sprite folder is the folder that holds `sprite.json` and `base.png`. `pixme init` writes it to `--out`
(default: the current folder), so look for `sprite.json` there or below it.
Run the commands below inside it, or add `--dir <folder>`.

## Steps

1. Render and check first, so the frames are current: `pixme render`, then `pixme check` (0 failures).
2. Pick the target from where the user will use it:

| The user wants it for | Run | Gives |
| --- | --- | --- |
| A README, a doc, a chat message | `pixme export gif` | `<action>.gif`, 4x, transparent |
| A Slack emoji | `pixme export slack` | `<action>.gif`, 128x128, under 128 KiB |
| A Discord emoji | `pixme export discord` | `<action>.gif`, 128x128, under 256 KiB |
| A game engine or tool that reads Aseprite JSON (Phaser's `load.aseprite`, for one) | `pixme export sheet` | `sheet.png` + `sheet.json` (Aseprite json-array) |
| A web page | `pixme export apng` | `<action>.png`, animated PNG with full alpha |

3. When the user names an action, export only that action: `pixme export slack happy` (or several:
   `pixme export slack idle happy`). Without names it exports every action; do that only when the user asks
   for all of them.
4. Read the output: one line per file with its size. Lines that start with `<action>: over ...` say how a
   file was made smaller to fit its budget. Tell the user about them.
5. Look at the result yourself before you reply: read one exported file as an image (a GIF shows its first
   frame), and run `pixme sheet <action>` and look at `sheets/<action>.png` for every frame. Say what you saw.
6. Build the preview too: `pixme preview`, which prints `preview.html`. It plays every action at real speed.
   When the user asks to "see it" or for "a preview", this page is what they mean.
7. Give the user the folder (`export/<target>/` in the sprite folder, or `--out DIR`) and the path of
   `preview.html`, and open both for them (`open` on macOS, `xdg-open` on Linux, `start` on Windows).

## Options

| Flag | Use |
| --- | --- |
| `--scale N` | Whole-number zoom for `gif`, `apng` (default 4) and `sheet` (default 1). Slack and Discord pick the largest that fits 128 px, so they refuse it. |
| `--bg '#RRGGBB'` | A solid background for GIFs. Use it when the GIF shows on a known background colour and its edges look rough. |
| `--hold MS` | How long a one-shot rests on its last frame before it loops (default 1200). |
| `--max-kb N` | The size budget in KiB for a GIF target. Slack's 128 is not published by Slack: if an upload fails, try `--max-kb 64`. |
| `--out DIR` | Where to write. |

## When a file is over its budget

pixme reduces it in this order and prints each step: near-identical frames merged (4 pixels or fewer apart),
then fewer colours (64, 32, 16), then a lower whole-number scale, one step at a time. The scale goes last to
keep the file sharp. If it still does not fit, it fails and says
so. Then tell the user the choices: a shorter animation, a smaller `hints.visible` box, or another animation.
Do not edit the frames to make a file fit.

## Notes

- Slack and Discord crop to `hints.visible` when the sprite has it. Check the box shows the face.
- GIF has no half-transparent pixels: pixels under 50% alpha become transparent (or the `--bg` colour).
- GIF stores times in 10 ms steps; pixme rounds each frame time to the nearest one.
- The files show the user's own picture. Do not upload them anywhere unless the user asks.
