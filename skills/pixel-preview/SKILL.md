---
name: pixel-preview
description: Builds preview.html, one self-contained page that plays every rendered action of a pixme sprite at its real frame timing, and shows it to the user. Use when the user wants to see, watch, review or share their animated sprite, after actions pass `pixme check`, or to compare actions side by side at real speed.
license: MIT
---

# pixel-preview: watch it play

The contact sheet (`pixme sheet`) is for checking frames. The preview is for watching motion at real speed,
the way people will see it.

## Run pixme

If `pixme` is not found (`command not found`), the engine is not installed: the skills do not bring it.
With the user's OK, install it once (Python 3.11 or later), then use `~/pixme/.venv/bin/pixme` wherever this
skill says `pixme`, or ask the user to put `~/pixme/.venv/bin` on PATH (the README's quick start):

```sh
git clone https://github.com/henilptel/pixme ~/pixme && python3 -m venv ~/pixme/.venv && ~/pixme/.venv/bin/pip install -e ~/pixme/packages/pixme
```

Once pixme is on PyPI, `uvx pixme ...` or `pipx run pixme ...` works without a clone.

The sprite folder is the folder that holds `sprite.json` and `base.png`. `pixme init` writes it to `--out`
(default: the current folder), so look for `sprite.json` there or below it.
Run the commands below inside it, or add `--dir <folder>`.

## Steps

1. Render first, so the frames are current: `pixme render`, then `pixme check` (0 failures).
2. Build the page: `pixme preview` (or `pixme preview --dir me`). It prints the path, `preview.html`.
3. Open it for the user: `open preview.html` on macOS, `xdg-open preview.html` on Linux,
   `start preview.html` on Windows. Or give them the path.

## What the page does

- One card per action: the name, frame count, length, loop or once, and the action's `notes`.
- Loops play forever. One-shots replay after a 1.5 s pause. A click on a card replays it now.
- Frames are inlined as data URIs: the file works offline and can be sent as one file.
- Pixels are scaled with `image-rendering: pixelated`, so they stay sharp.
- With "reduce motion" on in the system, nothing plays until the user clicks.

## When the user reviews it

- Ask which actions to change, and what they see. Then use the `pixel-animate` skill to fix the source.
- Rebuild the page after every render: it does not update itself.
- The page shows the user's own picture. Treat it as theirs: do not upload it anywhere unless they ask.
