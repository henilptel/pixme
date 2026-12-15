# studio

The demo character's sprite folder: every animation of it, and the source of its hub at pixme.henilbuilds.tech.
The character is the owner's; all rights reserved (see NOTICE).

It is an ordinary pixme sprite folder, so the engine does everything a user's sprite gets:

- `sprite.json`, `base.png`, `actions/<name>.py`, `frames/`: the sprite, its actions and their rendered frames. This is
  the source of everything else; `pixme check --dir studio` must pass (CI runs it before every deploy).
- `hub-dates.json`, `hub-icons/`, `wrangler.jsonc`: the hub's dates, its icons and where it is published. The hub
  itself is `pixme hub`, built in CI.
- `outfits/`: outfits that dress every animation without redrawing it. `outfit.py` finds where the head, hair and body
  sit in each frame (stored in `outfits/anchors.json` by the frame's pixels, so reruns never move them) and applies an
  outfit module such as `santa.py`: `../.venv/bin/python outfits/outfit.py santa` writes `export/outfits/santa/`.
- `tools/`: the scripts that drew the animations. They write drafts to `anim/<name>/` (not in git):
  `tools/reactions/<name>.py` (Python, built from the finished frames' own pixels), `tools/redraws/` (hello, bye,
  yawn, yawn-hand; `tools/redraws/laptop/` for sending and the working set), and the older Swift scripts.
- `bake.py`: brings a draft in: `../.venv/bin/python bake.py <name>` bakes `anim/<name>/` into `actions/<name>.py`,
  renders it and checks it.

GitHub is the source of truth. The hub shows what is on `main`: every push that touches `studio/` (or the engine)
runs `.github/workflows/hub.yml`, which checks the sprite, builds the hub with `pixme hub` and deploys it. Nothing is
uploaded from a laptop. To preview locally:

    ../.venv/bin/pixme hub --dir . --out hub --title pixme      # then open hub/index.html

A new animation is dated by the commit that adds its `actions/<name>.py` (or by `hub-dates.json`).

Not in git: `.hub-token` (the `HUB_TOKEN` secret on GitHub, the private part of the file links; keep a copy somewhere
safe, losing it changes every shared link), and `anim/`, `hub/`, `export/`, which the scripts and builds make again.
