---
name: pixel-export
description: Exports a pixme sprite's rendered actions as ready-to-use files with `pixme export`, a looping GIF for a README, a Slack or Discord emoji GIF inside its size limit, an Aseprite-style sprite sheet (PNG + JSON) for game engines, or an animated PNG for the web. Use when the user wants to use, share, post, upload or embed their animated sprite somewhere, asks for a GIF, emoji, sticker, sprite sheet or APNG, or names a place such as a README, Slack, Discord, a game engine or a website.
license: MIT
---

# pixel-export: use it everywhere

`pixme export` turns rendered frames into files for one target at a time. It only reads `sprite.json` and
`frames/`; it never changes the sprite.

## Run pixme

Use `pixme` if it is on PATH. Otherwise:
- once pixme is published: `uvx pixme ...` or `pipx run pixme ...`
- from a clone of the repo: `pip install -e packages/pixme` (in a venv), then `pixme ...`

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

3. Name actions to export only those: `pixme export slack idle happy`. The default is every action.
4. Read the output: one line per file with its size. Lines that start with `<action>: over ...` say how a
   file was made smaller to fit its budget. Tell the user about them.
5. Give the user the folder (`export/<target>/` in the sprite folder, or `--out DIR`) and open one file for
   them to look at.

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
so. Then tell the user the choices: a shorter action, a smaller `hints.visible` box, or another action.
Do not edit the frames to make a file fit.

## Notes

- Slack and Discord crop to `hints.visible` when the sprite has it. Check the box shows the face.
- GIF has no half-transparent pixels: pixels under 50% alpha become transparent (or the `--bg` colour).
- GIF stores times in 10 ms steps; pixme rounds each frame time to the nearest one.
- The files show the user's own picture. Do not upload them anywhere unless the user asks.
