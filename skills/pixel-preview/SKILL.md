---
name: pixel-preview
description: Builds preview.html, one self-contained page that plays every rendered action of a pixme sprite at its real frame timing, and shows it to the user. Use when the user wants to see, watch, review or share their animated sprite, after actions pass `pixme check`, or to compare actions side by side at real speed.
license: MIT
---

# pixel-preview: watch it play

The contact sheet (`pixme sheet`) is for checking frames. The preview is for watching motion at real speed,
the way people will see it.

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

- Ask which animations to change, and what they see. Then use the `pixel-animate` skill to fix the source.
- Rebuild the page after every render: it does not update itself.
- The page shows the user's own picture. Treat it as theirs: do not upload it anywhere unless they ask.
