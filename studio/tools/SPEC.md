# Pixel-me animation spec

Goal: clear, industry-standard sprite animations of the user's pixel portrait for the MacBook Touch Bar.
The face and hair are the user's own (remade from their GitHub avatar). Their identity must not change.

## Base
- Source sprite: `../merch/me-raised.png`, 61 x 61, transparent background, grey hoodie.
- Coordinates below are for this file (x from the left, y from the top).
- Head layer: rows 0...39 plus the jaw (row 40) and chin line (row 41, x 28-33). Body layer: the rest (neck V from row 42, hoodie).
- Eyes: lash line row 24 (left x 20-27, right x 34-41). Eye whites and iris rows 25-26: left eye x 19-28 (iris about x 22-25), right eye x 34-42 (iris about x 37-40). Row 27 is the lower lid line.
- Blush: row 30, x 20-22 and x 39-41 (x 15-18 and 43-46 are the ears). It is almost skin-coloured; a stronger blush may use E5B6B0.
- Nose: about x 30-31, rows 29-31. Mouth: row 35, x 28-33 (a short flat line). Brows: the dark lower edge of the bangs, row 22.
- The dark column at x 28, rows 19-26 is a hair strand, not the eye: leave it.
- Write pixels by copying the stored bytes, not through a colour-converting call (that drifts every pixel).
- Read the real pixel colours from the file before you edit; reuse the sprite's own colours (skin, shade, lash, iris).

## Display
- On the Touch Bar the sprite is shown cropped to 48 x 48 (x 6...53, y 0...47) and scaled to 60 x 60 screen pixels, smooth.
  So motion must read in the head and upper chest; anything below row 47 is not seen on the bar.

## Animation rules (industry standard for pixel sprites)
- Work at native resolution: whole pixels only, no sub-pixel or blurred in-betweens.
- Key poses first, then in-betweens. Hold key poses; use variable frame times (ms per frame), not one fixed rate.
  Typical: 80-120 ms for motion frames, 150-600 ms holds, idle blinks every 2-4 s.
- Use the 12 principles where they fit at this size: anticipation (a 1 px dip before a jump), ease in/out
  (more frames near the ends of a move), follow-through and overlap (hair settles 1 frame after the head),
  squash and stretch only by 1 px, arcs for props, secondary motion (breathing in the shoulders).
- Moves are small: the head moves 1-2 px, eyes change shape, the mouth changes by a few pixels.
  When the head moves, move the head layer and keep the body; fill any gap at the neck from the neck pixels.
- Keep the light from the top left. Keep outlines and colours consistent with the sprite.
- Every animation must loop cleanly (if it loops) or end on a clean pose that returns to idle.
- No text in frames. Effects (zzz, sparkles, sweat, dots) use few pixels and the sprite's own palette plus at most
  one accent colour.

## Output (per action)
- Folder: `anim/<action>/` with `frame-00.png` ... (61 x 61, transparent, same size and alignment as the base).
- `anim/<action>/anim.json`: `{"action": "...", "loop": true|false, "frames": [{"file": "frame-00.png", "ms": 120}, ...], "notes": "one sentence"}`
- The generator script: `tools/anim-<helper>.swift` (Swift, Command Line Tools only; `swift file.swift` runs it).
- Check your own work: render frames enlarged (for example with an HTML page and `image-rendering: pixelated`
  opened in headless Chrome: `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new
  --screenshot=out.png --window-size=W,H file:///...`) and look at the screenshot before you finish. Fix what looks wrong.
