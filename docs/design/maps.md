# Design: layered frames (what every pixel is, made where it is drawn)

Status: built on branch `layers` (16 Dec 2026), after an adversarial review that tested the first draft against all 44
studio actions. Replaces the outfit engine's guessing (sleeve detection, props lists, auto tint, "inside a prop",
colour-keyed behind_hat, painting into the base's outline).

## Root cause

Frames are flat PNGs, so every outfit render re-derives what each pixel is from colours and positions. Deriving it
from the flat frame afterwards (the first draft of this design) is the same guess: a palm on the face matches the face
skin, a grey sleeve on a grey hoodie matches the hoodie, a progress bar matches the hoodie, headphones match the hair.
The fix: record what each pixel is **where it is drawn**. The code that draws a frame already knows (face, eyes,
mouth, hair at its offset, body, arm, hand, prop, effect, glow).

## What a frame carries (as built)

Beside `frames/<action>/NN.png` (unchanged, byte for byte), `NN.map.png`: per pixel, R = the part id
(`pixme.parts.PARTS`: skin, ear, neck, hair, outline, feature, eye, brow, mouth, overlay, garment, garment_back,
sleeve, hand, prop, effect, worn, face_wear, behind), G and B = the rest pixel it copies, x + 1 and y + 1 (0 = drawn
by the action), A = 255 - extra (a drawn pixel's side or a sleeve's shade; LIT for a copy recoloured by a light).

The first draft stored per-layer transforms (translations, stretches, warps, arm bones) instead of per-pixel
sources. The build stores the source of every copied pixel directly: the code that copies a pixel knows its source
exactly, so a stretch, a tilt or a repeated neck row needs no model of its own, and `partcheck` proves each source
(a copy must have its rest pixel's colour and part). Sleeves carry a shade instead of arm coordinates; patterns
follow the frame's rows. Draw order is not stored: what is in front is known from the part (hand, prop, effect).

## Where layers come from

1. **The studio's actions** were ported from their old drawing scripts (Swift and Python, now removed) to SDK code
   that tags as it draws; every frame stayed byte-identical (verified frame by frame, 16 Dec 2026).
2. **The SDK**: Frames carry a parts plane; `s.move`, `paste`, `stamp`, `fill`, `line` propagate it; helpers draw
   arms, hands, props and effects with their part. New actions get layers for free.
3. **Flat imported frames** (animations that come in as finished pictures, with no code): not supported for
   outfits, by decision (16 Dec 2026). Guessing their parts afterwards is the root cause this design removes. Such
   frames render and check as usual, but what they change is tagged "prop", so an outfit does not dress it.

## The rest pose, and what is under the clothes

- `base.parts.png`: the base's parts, proposed at init from hints and colours, reviewed once.
- `base.under.png`: what is under the clothes and worn things: the neck curving out into bare shoulders, the hair
  without a hat. Drawn once per sprite, reviewed once. A garment narrower than the original shows this, never a hole.

## Outfits

Drawn once on the rest pose: `garment` (+ `garment_back`), `sleeves` as f(u, v, role), `hat` (+ `hat_back`), face
accessories bound to feature slots (an eyepatch over the left eye hides that eye's redrawn lines), `hide_hair`.
Every frame: each layer's pixels come from the outfit's drawing through that layer's transform; hands, props, effects
stay; light is re-applied over the new colours; draw order from the frame. No colour lists, no props lists.

## Checks (`pixme check`, no eyes needed)

- layers: present for every generated frame; unmapped = 0; warp coherence (neighbouring pixels of a layer map to
  neighbouring rest points, one transform per component); label invariants (a hand touches a sleeve or the canvas
  edge, a sleeve touches a shoulder or the edge, redrawn features sit in their boxes moved by the head); labels
  stable from frame to frame; a probe outfit (a unique colour per rest pixel) decodes back to the transforms;
  mutation tests prove the checker fails on a shifted region, a relabelled palm, a dropped seam row.
- outfits: golden re-render; no holes; garment inside its silhouette; garment outline closed; the neck joins the jaw
  and uncovered neck rows equal the under-layer; effect and feature contrast against the outfit; no lone pixels; no
  flicker (a garment pixel changes only when its transform or occlusion does).
- human review: once per garment (rest pose + one contact sheet), once per sprite (parts, under-layer).

## Migration

1. Instrument the generators; re-bake; frames byte-identical; layers for all 44 actions; checks pass.
2. Port Santa; diff every frame against the approved Santa; show every difference.
3. Port the suit and the pirate (and the rest of the trial outfits, redrawn on the rest pose).
4. Remove the old outfit engine; rewrite the pixel-outfit skill; update pixel-init (parts, under-layer) and
   pixel-animate (SDK parts).
5. Build the flat-frame deriver for other sprites and publish its measured accuracy.
