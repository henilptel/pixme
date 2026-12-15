# Outfits

An outfit dresses every animation of a sprite without redrawing it: a hat or head piece, and new clothes. Write one
with your agent (the `pixel-outfit` skill), or by hand:

```sh
pixme parts                       # the sprite's parts and under-layer (proposed once), part colours
pixme outfit santa                # writes outfits/santa/frames/ and outfit.json
pixme check                       # checks the actions, their parts, and every outfit
pixme sheet --all --outfit santa  # every action dressed: sheets/_all.santa.1.png, .2.png, ...
pixme sheet nod --outfit santa    # each frame of nod, plain and dressed side by side
pixme sheet nod --parts           # each frame of nod beside its parts
```

`outfits/<name>.py` has one function, `build(s)`, that returns an `Outfit` (`from pixme.sdk import Outfit`) drawn
once on the rest pose: a garment, sleeve colours, a hat. The fields are in the
[pixel-outfit skill](../skills/pixel-outfit/SKILL.md).

How it works: every pixel of every frame knows what it is and which pixel of the rest pose it shows, because it is
recorded where the pixel is drawn. Moving the head or the body copies pixels with their tags; what an action draws
it names (`part="hand"`, `part="effect"`, ...). Rendering writes the tags beside each frame as
`frames/<action>/NN.map.png`. Dressing is then exact lookups: a garment pixel takes the outfit's garment at its rest
pixel (with any light on it), a sleeve pixel the sleeve colour for its shade, the hat sits on the hair under it, and
hands, props and effects stay in front. No colours are guessed. `pixme check` proves every map true (a copy must have
its rest pixel's colour and part) and fails when an outfit's frames are stale.

Outfits need animations drawn by code (actions/<name>.py through the SDK), as the pixel-animate skill writes them:
that is where each pixel's part is recorded. Animations imported as finished pictures render and check, but what
they change is tagged "prop", so an outfit leaves it as it is.

The design and the reasons for it: [docs/design/maps.md](design/maps.md).
