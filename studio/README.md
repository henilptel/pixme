# studio

The demo character's sprite folder: every animation of it, and the source of its hub at pixme.henilbuilds.tech.
The character is the owner's; all rights reserved (see NOTICE).

It is an ordinary pixme sprite folder, so the engine does everything a user's sprite gets. There is one way to make
an animation: SDK code in `actions/`, rendered and checked by pixme.

- `sprite.json`, `base.png`: the sprite and its rest pose. `base.parts.png` says what every base pixel is (hair, skin,
  outline, feature, neck, garment) and `base.under.png` is what lies under the clothes (the neck and bare shoulders),
  for outfits.
- `actions/<name>.py`: the 44 actions, as pixme SDK code; `actions/_<name>.py` are the helpers they share (`_rig.py`
  moves the head, hair and body; the families build on it). Every pixel they draw is tagged with what it is.
- `frames/<name>/NN.png`: the rendered frames, each with `NN.map.png`, its parts (see `docs/design/maps.md`). Made by
  `pixme render`, committed, and checked against the source by `pixme check`.
- `outfits/`: outfits for every animation: `outfits/santa.py` (with `_santa.py`, its drawing) is applied to every
  frame through its parts by `pixme outfit santa`; the dressed frames in `outfits/santa/` are committed and
  `pixme check` keeps them current.
- `hub-dates.json`, `hub-icons/`, `wrangler.jsonc`: the hub's dates, its icons and where it is published. The hub
  itself is `pixme hub`, built in CI.
- `drafts/`: animations waiting for the owner's review, not part of the sprite yet (see `drafts/christmas/README.md`).
- `ideas.html`, `review.html`, `outfit-review.html`: review pages for the owner (animations to make next, new
  animations, the Santa outfit). They show files from `export/` and `anim/`, which are not in git.
- `sprites/`: the original pictures the sprite was made from; `tools/`: the Swift scripts for still pictures that
  are not animations (`remake.swift` and `gridy.swift` rebuilt the avatar on its pixel grid, `face.swift` cuts the
  face icon, `merch.swift`, `brand.swift`, `tailor.swift`, `wardrobe.swift` and `outfits.swift` dress the still
  sprite for merch). Run one with `swift tools/<name>.swift`, the input picture and the output as arguments.

## Adding or changing an action

From `studio/`:

    ../.venv/bin/pixme render NAME                # runs actions/NAME.py, writes frames/NAME/ and sprite.json
    ../.venv/bin/pixme sheet NAME --parts         # sheets/NAME.png and NAME.parts.png: every frame big, and its parts
    ../.venv/bin/pixme outfit                     # re-dress every frame in each outfit
    ../.venv/bin/pixme check                      # must pass: CI runs it before every deploy

The rules for animations are in `skills/pixel-animate/references/SPEC.md` and the API in `docs/writing-actions.md`.
On the Touch Bar the sprite is cropped to x 6-53, y 0-47, so motion must read in the head and upper chest. Borrow a
finished pose with `s.pose(action, i)` instead of drawing it again, and say what every drawn pixel is (`part=`).

## The hub

GitHub is the source of truth. The hub shows what is on `main`: every push that touches `studio/` (or the engine)
runs `.github/workflows/hub.yml`, which checks the sprite, builds the hub with `pixme hub` and deploys it. Nothing is
uploaded from a laptop. To preview locally:

    ../.venv/bin/pixme hub --dir . --out hub --title pixme      # then open hub/index.html

A new animation is dated by the commit that adds its `actions/<name>.py` (or by `hub-dates.json`).

Not in git: `.hub-token` (the `HUB_TOKEN` secret on GitHub, the private part of the file links; keep a copy somewhere
safe, losing it changes every shared link), `anim/` (drafts the old drawing scripts wrote), and `hub/`, `export/`,
`sheets/`, which the builds make again.
