# Christmas drafts

Seven festive animations waiting for the owner's review: `santa`, `santa-wink`, `santa-beard`, `santa-pompom` (drawn
wearing the Santa outfit: `outfits=["santa"]`, shown only with it), `snow`, `gift` and `lights`. They are not actions
of the sprite yet: nothing in this folder is rendered, checked or put on the hub.

They are pixme SDK action files like `../../actions/`, and import its helpers (`_react_px.py`, `_rig.py`) plus
`_xmas.py` here (the hat, beard, coat and colours). Each reproduces the draft the old drawing script made (in
`../../anim/<name>/`, not in git) pixel for pixel, every pixel tagged.

To look at them, render them in a copy of the sprite, so the studio stays as it is (from `studio/`):

    P=$PWD/../.venv/bin/pixme X=/tmp/xmas
    rm -rf $X && mkdir $X && cp -R sprite.json base*.png actions frames outfits $X/ && cp drafts/christmas/*.py $X/actions/
    $P render --dir $X santa santa-wink santa-beard santa-pompom snow gift lights
    $P sheet --dir $X --parts santa snow gift      # $X/sheets/: every frame big, beside its parts
    $P preview --dir $X                            # $X/preview.html plays them all

To approve one: move its file (and `_xmas.py`, the first time) into `actions/`, then `pixme render NAME`,
`pixme outfit` and `pixme check`. `pixme check` will name the new colours to add to `sprite.json`'s `accents`:
`#E8604A #A8301E #C23A24 #E0533C #8E2618 #7E2216 #6A1C12 #581810 #4E150E #43120C` (the hat and coat),
`#C9CCE6 #9A9DC6` (the fur), `#9FBBD6` (snow), `#3FA34D #2A7436 #C9962B` (gift), and `#1E3F24 #3A3A3A #6E2A22
#7A6228 #2D4E6B #24502C #5DA9E9` (lights).
