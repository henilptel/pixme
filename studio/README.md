# studio

Where the demo character's animations are made, and the source of its hub at pixme.henilbuilds.tech.
The character is the owner's; all rights reserved (see NOTICE).

- `anim/<name>/`: frames (61 x 61 PNG) and `anim.json` (timings, loop, notes) for every animation. The source of everything else.
- `parade.html`, `icons/`, `vendor/`, `hub-dates.json`, `wrangler.jsonc`: the hub page and how it is published.
- `build-hub.py`: makes the full-size files, the wall, every download format and the page's list, then publishes.
- `tools/`: the drawing scripts (Swift, run from this folder) and the recent redraws (Python).
- `tools/reactions/`: one Python script per reaction (laugh, failed, cool...), built from the finished frames'
  own pixels; run `../.venv/bin/python tools/reactions/<name>.py` from this folder to remake `anim/<name>/`.

Add or change an animation: put its frames and `anim.json` in `anim/<name>/`, then from this folder

    ../.venv/bin/python build-hub.py --deploy

Not in git: `.hub-token` (keep a copy somewhere safe; losing it changes every shared file link), and `export/`, `deploy/`,
which the build makes again.
