# sprite.json (format v1)

One sprite folder holds one sprite:

```
me/
  sprite.json        the manifest (this page)
  base.png           the base picture, RGBA, native pixel size
  actions/<name>.py  the source of each action
  frames/<name>/NN.png   build output (pixme render)
  sheets/<name>.png      contact sheets to look at (pixme sheet)
  sheets/_base.png       the base, big (pixme sheet --base)
  preview.html           the preview page (pixme preview)
```

Each animation is an *action*: a small Python file in `actions/`. `actions/` is the source. `frames/` and the
`actions` entries in `sprite.json` are build output: `pixme render` writes them, `pixme check` proves they match
the source. Commit both, so the sprite can be used without pixme.

The schema: [schema/sprite.schema.json](../schema/sprite.schema.json) (JSON Schema 2020-12).
pixme validates with the same rules in plain Python (`pixme.manifest.validate`) every time it loads the file.

## Example

```json
{
  "version": 1,
  "size": [61, 61],
  "base": "base.png",
  "palette": "auto",
  "accents": ["#3FB950"],
  "hints": {
    "visible": [6, 0, 48, 48],
    "eyes": [[19, 24, 10, 4], [34, 24, 9, 4]],
    "mouth": [[28, 35, 6, 1]],
    "head": [0, 0, 61, 41],
    "neck": [24, 36, 13, 6]
  },
  "actions": {
    "blink": {
      "loop": false,
      "frames": [
        ["frames/blink/00.png", 120],
        ["frames/blink/01.png", 50],
        ["frames/blink/02.png", 90],
        ["frames/blink/01.png", 60],
        ["frames/blink/00.png", 200]
      ],
      "notes": "Lids drop, close and open again."
    }
  }
}
```

## Fields

| Field | Required | Meaning |
| --- | --- | --- |
| `version` | yes | Always `1` for this format. |
| `size` | yes | `[width, height]` of the base and every frame, in pixels. |
| `base` | yes | The base picture, relative to `sprite.json`. |
| `palette` | yes | `"auto"` (every colour in the base) or a list of `"#RRGGBB"` / `"#RRGGBBAA"` colours. |
| `accents` | no | Extra colours actions may use. Keep it short; an action uses at most one. |
| `hints` | no | Facts about the picture that actions read (below). |
| `actions` | yes | One entry per rendered action. Names use `a-z`, `0-9`, `-`, `_`. |
| `actions.<n>.loop` | yes | `true` for a loop, `false` for a one-shot. |
| `actions.<n>.frames` | yes | `[[file, ms], ...]` in play order. Identical frames share one file. |
| `actions.<n>.notes` | no | One sentence: what happens. |
| `actions.<n>.after` | no | One-shots only: the action this one follows (`"sleep"` for wake). Its first frame is that action's last frame, not the base. A player plays it from that pose. |
| `$schema` | no | A schema URL for editors. |

Any other top-level key is an error.

## Hints

Coordinates for one sprite live here, never in the generic rules. A box is `[x, y, w, h]`, x from the left,
y from the top. `hints` is free-form, but these keys have a meaning:

| Hint | Shape | Checked | Meaning |
| --- | --- | --- | --- |
| `visible` | box | shape + `pixme check` | The area the target shows. Effect pixels (colours the base does not have) must stay inside. |
| `eyes` | list of boxes | shape | Each eye, from its top row (the lash line, when the eye has one) to its bottom row (the lower lid). |
| `mouth` | list of boxes | shape | The mouth. |
| `head` | box or list of boxes | shape + a `pixme check` note | The head layer: hair, face, ears, jaw. The rest is the body. `pixme check` notes opaque pixels above the top of `neck` that no head box holds. |
| `neck` | box | no | Behind the chin; backfilled from the row below it when the head moves. |
| `brows` | list of boxes | no | The brow line. |
| `cheeks` | list of boxes | no | Where a blush goes. |

`pixme init` writes no hints; add them by hand (the `pixel-init` skill shows how to read coordinates).

## Frames on disk

- `frames/<action>/NN.png`, numbered from `00` in order of first use.
- Same size as the base, RGBA, transparent background.
- Rendering the same source twice gives the same bytes.
- `pixme render` with no names also removes entries and frame folders whose source is gone.
