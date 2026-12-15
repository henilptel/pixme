---
name: pixel-check
description: Runs the pixme machine checks on a sprite's actions and outfits (imports, timing, canvas, palette, ends, loop, determinism, built, parts, outfit) and explains how to fix each failure. Use when `pixme check` prints FAIL or NOTE lines, before committing or sharing a pixme sprite, when the user asks whether their animations are valid, or after editing sprite.json, base.png or any actions/*.py file.
license: MIT
---

# pixel-check: the machine checks

The gate every action must pass. The checks cannot be skipped; fix the source, never the check.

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

## Run it

```sh
pixme check              # every action in actions/
pixme check blink nod    # only these
pixme check --dir me     # another sprite folder
```

One line per check: `PASS`, `FAIL` or `NOTE`, then the action, the check and a message. The last line counts
the failures. The exit code is 1 on any failure, so CI can use it.

## What each check means

| Check | Fails when | Fix |
| --- | --- | --- |
| `source` | You named an action that has no `actions/<name>.py`. | Check the spelling. |
| `imports` | The file, or a shared `actions/_name.py` helper it imports, imports anything except `pixme.sdk`, `math`, `itertools`, `functools`, `collections`, `dataclasses`, `enum`, `typing`, `operator`, `__future__` and other `actions/_name.py` helpers; or uses `open`, `eval`, `exec`, `getattr` and similar; or a `__dunder__` attribute; or has a syntax error. A helper's problem names its file. | Remove it. Use `s.random()` instead of `random`. Everything an action needs is in the SDK. |
| `build` | `build(s)` raised, is missing, returned something that is not an `Action`, returned no frames, the `Action` name differs from the file name, or a loop (or the action itself) is named in `after=`. | Read the message. A `ValueError` from `s.color(..., expect=...)` means the base changed: re-read the colour. |
| `canvas` | A pixel was written outside the canvas (`OutsideCanvas`); a frame has another size; or an effect pixel (a colour the base does not have) is outside `hints.visible`. The sprite's own colours may leave the box, so a moved body passes. | Move the prop or effect inside the box the message names. Use `shift` (it clips) to move layers. |
| `timing` | A frame is shorter than 40 ms or longer than 10000 ms, or `ms` is not an int. | Use whole ms. Merge two very fast frames into one. |
| `palette` | A colour is not in the base (palette `"auto"`) or the declared `accents`. The message names the colour, the frame and the pixel. | Copy colours with `s.color(x, y)`. For a new accent, add it to `accents` in `sprite.json` (one per action at most). |
| `ends` | A one-shot's first or last frame is not exactly the base. With `Action(..., after="sleep")` the first frame must instead equal sleep's last frame, and sleep must build. | Start with `a.hold(s.base, ms)` (or the named action's last pose) and end on the base. Any leftover pixel counts; the message gives the first one. |
| `loop` | A loop's last frame changes more pixels into its first than the biggest step inside the loop: it jumps. | Add an in-between at the end, or end on a pose next to the first one. |
| `determinism` | Two renders give different bytes. | Use `s.random(seed)`; never time, ids, set order or global state. |
| `built` | The frames on disk are not what the source makes now. | Run `pixme render`. |
| `parts` | A frame's parts map (`frames/<action>/NN.map.png`, for a sprite with `base.parts.png`) is not true: a pixel has no part, or claims to copy a rest pixel but has another colour or another part. | Copy base pixels with `paste`/`shift`/`s.move` (never redraw them with `put`); name what you draw with `part=`; recolour a lit pixel with `f.light`. Then `pixme render`. |
| `outfit` | An outfit in `outfits/<name>.py` does not build, leaves out an action that does not exist, or its frames on disk are not what dressing gives now (also after an action changed). | Fix the message's problem, then `pixme outfit`. The `pixel-outfit` skill explains outfits. |

## Notes (not failures)

| Note | Meaning |
| --- | --- |
| `loop: the last frame equals the first` | The seam pose plays twice in a row, so it holds for both frame times. Fine if you meant it; otherwise drop the last frame or shorten one of the two times. |
| `built: not rendered yet` | The source passes but nothing is on disk. Run `pixme render`. |
| `parts: a seam: N px moved apart` | Neighbouring pixels of one part moved by different amounts: a head tilt or a turned nose does this on purpose; a region pasted to the wrong place does it by mistake. Look at `pixme sheet <action> --parts`. |
| `parts: a hand ... floats, attached to nothing` | A hand that touches no sleeve and no canvas edge: a hand from nowhere. Draw the arm, or bring the hand in from the edge. |
| `sprite.json hints: hints.head misses N opaque pixel(s) above the neck` | Part of the head (often the top of the hair or an ear) is outside every `hints.head` box, above the top row of `hints.neck`. An action that moves the head leaves those pixels behind. Widen the head box or add one; `pixme map` shows the rows. |

## Also

- `render` runs the import check first and refuses a file that fails it.
- Render builds every named action before it writes anything, so one broken action writes nothing.
- Passing the checks is not enough: also look at the sheet (the `pixel-animate` skill, "Look checklist").
