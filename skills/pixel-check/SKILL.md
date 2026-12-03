---
name: pixel-check
description: Runs the pixme machine checks on a sprite's actions (imports, timing, canvas, palette, ends, loop, determinism, built) and explains how to fix each failure. Use when `pixme check` prints FAIL or NOTE lines, before committing or sharing a pixme sprite, when the user asks whether their animations are valid, or after editing sprite.json, base.png or any actions/*.py file.
license: MIT
---

# pixel-check: the machine checks

The gate every action must pass. The checks cannot be skipped; fix the source, never the check.

## Run pixme

Use `pixme` if it is on PATH. Otherwise:
- once pixme is published: `uvx pixme ...` or `pipx run pixme ...`
- from a clone of the repo: `pip install -e packages/pixme` (in a venv), then `pixme ...`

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

## Notes (not failures)

| Note | Meaning |
| --- | --- |
| `loop: the last frame equals the first` | The seam pose plays twice in a row, so it holds for both frame times. Fine if you meant it; otherwise drop the last frame or shorten one of the two times. |
| `built: not rendered yet` | The source passes but nothing is on disk. Run `pixme render`. |

## Also

- `render` runs the import check first and refuses a file that fails it.
- Render builds every named action before it writes anything, so one broken action writes nothing.
- Passing the checks is not enough: also look at the sheet (the `pixel-animate` skill, "Look checklist").
