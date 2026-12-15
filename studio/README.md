# studio

Where the demo character's animations are made, and the source of its hub at pixme.henilbuilds.tech.
The character is the owner's; all rights reserved (see NOTICE).

- `anim/<name>/`: frames (61 x 61 PNG) and `anim.json` (timings, loop, notes) for every animation. The source of everything else.
- `parade.html`, `icons/`, `vendor/`, `hub-dates.json`, `wrangler.jsonc`: the hub page and how it is published.
- `build-hub.py`: makes the full-size files, the wall, every download format and the page's list, into `deploy/`.
- `tools/`: the drawing scripts (Swift, run from this folder) and the redraws (Python): `tools/redraws/` for hello,
  bye, yawn and yawn-hand, `tools/redraws/laptop/` for sending and the working set (`python <script> OUTDIR`).
- `tools/reactions/`: one Python script per reaction (laugh, failed, cool...), built from the finished frames'
  own pixels; run `../.venv/bin/python tools/reactions/<name>.py` from this folder to remake `anim/<name>/`.

- `outfits/`: outfits that dress every animation without redrawing it. `outfit.py` finds where the head, hair and
  body sit in each frame (stored in `outfits/anchors.json` by the frame's hash, so reruns never move them) and applies
  an outfit module such as `santa.py`: `../.venv/bin/python outfits/outfit.py santa` writes `export/outfits/santa/`
  and the review files `outfit-review.html` shows.

GitHub is the source of truth. The hub shows what is on `main`: every push that touches `studio/` runs
`.github/workflows/hub.yml`, which builds the hub and deploys it. Nothing is uploaded from a laptop.

Add or change an animation: put its frames and `anim.json` in `anim/<name>/` (or run its script), preview locally with

    ../.venv/bin/python build-hub.py        # then open deploy/index.html

and push to `main`. A new animation is dated by the commit that adds it (or by `hub-dates.json`).

Not in git: `.hub-token` (also the `HUB_TOKEN` secret on GitHub; keep a copy somewhere safe, losing it changes every
shared file link), and `export/`, `deploy/`, which the build makes again.
