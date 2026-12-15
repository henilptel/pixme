---
name: pixel-animate
description: Writes a pixel-art animation (an "action" such as blink, nod, wave, happy, sleep) for a pixme sprite as actions/<name>.py against the pixme SDK, then renders, checks, looks at the frames and fixes them until they pass. Use when a pixme sprite folder (sprite.json + base.png) exists and the user wants their avatar or character to blink, react, emote, wave, celebrate, idle, or do any new movement; or when an existing action looks wrong and needs fixing. Includes 10 ready briefs and the animation rules.
license: MIT
---

# pixel-animate: brief to action

Each animation is an *action*: a small Python file in `actions/`, `actions/<name>.py`, a short `build(s)` that
uses `pixme.sdk`. Frames are build output. The engine renders, checks and shows them; you write the source and
judge the result.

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
All commands below run inside the sprite folder (or add `--dir <folder>`).
Write files with the Write or Edit tool; read the references with Read.

## Before you write

1. Read `references/SPEC.md` (the rules) and `references/sdk.md` (the API). Both are short.
2. Get the brief. Use one from `references/library/` if it fits; otherwise write one in the same shape
   (intent, key poses, timing table, what moves, props, loop or one-shot, what to check).
3. Read `sprite.json`: the hints (eye, mouth, head boxes), `accents`, `visible`. If the brief needs a hint the
   sprite lacks, add it first (see the `pixel-init` skill, "Hints"). Put coordinates in hints, not in the
   action, when another action could use them.

| Library brief | Type | About |
| --- | --- | --- |
| [blink](references/library/blink.md) | one-shot | 0.5 s |
| [nod](references/library/nod.md) | one-shot | 1 s |
| [shake-no](references/library/shake-no.md) | one-shot | 1 s |
| [look-around](references/library/look-around.md) | loop | 3.3 s |
| [happy](references/library/happy.md) | one-shot | 2 s |
| [sad](references/library/sad.md) | one-shot | 3-4 s |
| [surprised](references/library/surprised.md) | one-shot | 1.3 s |
| [sleep](references/library/sleep.md) | loop | 3 s |
| [wave](references/library/wave.md) | one-shot | 2 s |
| [celebrate](references/library/celebrate.md) | one-shot | 1.7 s |

## Build from finished actions

Before drawing a new face part or a hand, look for it in the sprite's finished actions (`pixme sheet <action>` shows
every frame with its index). Borrow it: `f.paste(s.pose("happy", 3), box)` takes happy's frame 3 inside `box`. The
same pixels everywhere keep the character the same. Draw only what no action has yet.

Move the head with `s.move(face, head=(dx, dy), crown=...)`: it moves the head layer, the hair that lands late and
the body. Every pixel keeps its part (skin, hair, eye, garment, ...) and the rest pixel it shows, because moves are
copies. Name what you draw: `f.stamp(x, y, art, colours, part="hand")`, `f.fill(box, c, part="effect")`,
`f.put(x, y, c, "eye", extra=0)` (see `references/sdk.md`, Parts). Outfits dress every frame by these parts, and
`pixme check` proves them.

## The loop

1. **Write** `actions/<name>.py`. The `Action` name must equal the file name. Key poses first, then the
   in-betweens. Copy colours from the base with `s.color(x, y)`.
2. **Render**: `pixme render <name>`. An exception in `build` stops here; read the traceback and fix.
3. **Check**: `pixme check <name>`. Every `FAIL` must go. The `pixel-check` skill says what each one means.
4. **Look**: `pixme sheet <name>`, then open `sheets/<name>.png` and look at it. The top shows every frame big
   with its index and ms; the bottom strip shows every frame at 32 px. Use `--small 48` (or the target's size)
   when you know it.
5. **Judge** with the checklist below, and with the brief's own "Check" list. On any "no", fix the source and go
   back to 2.

One pass is rarely enough. If you would list any problem in your answer to the user ("the hand is small", "the
half blink looks like the closed one"), you are not done: fix it and go round again before you reply. Do not
report a check, from the brief or the checklist, as passed unless you opened the sheet and saw it in the frames.

Retry limit: **5 rounds** of fix and render for one action. If it still fails after 5, stop, keep the best
version, and tell the user what is still wrong and what you tried. Do not loosen a check to pass it.

## Look checklist

| Question | What a "no" looks like |
| --- | --- |
| Is it still them? | A feature redrawn in a new shape, an eye a different size, a new colour on the face |
| Does the motion read? | At small size nothing seems to happen, or the key pose is too short to see |
| Any stray pixels? | A dot left behind where something moved, a hole (background showing) at the neck, a line where two layers meet |
| Whole-pixel steps? | A feature moved 2+ px in one step, or jittered back and forth |
| Timing? | Holds on the key poses, quick in-betweens; not one fixed rate |
| Start and end? | A one-shot that snaps at the end; a loop that jumps at the seam |
| Props? | More than one accent; a prop outside the visible box or over the eyes or mouth |
| From where? | A hand, arm or prop that appears in mid-air instead of coming in from an edge or being carried in |
| Only what was asked? | A tilt, sway or other move the brief did not ask for |

## Done when

- `pixme check <name>` prints `0 failure(s)`.
- Every row of the Look checklist is a yes on the sheet, big and small, and so is every line of the brief's
  "Check". You looked at the frames for each one.
- Your answer to the user lists no problem you could still fix. If it does, you are not done (up to 5 rounds).
- A limit such as `hints.visible`, the room beside the face or the canvas size is never a reason to stop.
  Widen `hints.visible` in `sprite.json` (up to the whole canvas), move or resize the prop, then go round again.
- `notes` in the `Action` says what happens, in one sentence.
- Next: the `pixel-preview` skill to watch it at real speed.
