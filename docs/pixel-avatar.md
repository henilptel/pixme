# No pixel avatar yet?

pixme starts from pixel art. It keeps every pixel of a native-size picture exactly (an upscaled one loses only its
scaling noise), so it does not turn a photo into pixel art itself. Make the pixel avatar first with one of the
options below, then run `pixme init`.

## What `pixme init` needs

- **A real pixel grid.** Every art pixel is a clean square block of one colour. An upscaled export is fine
  (pixme finds the grid); a smooth or blurred image is not.
- **Head and shoulders, facing the front,** on a plain background.
- **A small native size:** about 40 to 80 pixels wide works best for animation.
- **A picture you have the right to use.** Use your own photo or art, or a picture whose owner agrees.

## Option 1: ask an image model (easiest)

Use any image model that takes a photo: ChatGPT image generation, Google Gemini, Adobe Firefly, or pixel-art
services such as PixelLab and Retro Diffusion. Give it a clear, well-lit, front-facing photo of your face (a flat,
evenly lit photo turns into a beige blob), then paste this prompt:

```text
Turn the person in this photo into a pixel art avatar.

- Head and shoulders, facing the front, centred.
- Keep the likeness: the same face shape, hair, skin tone, eyes and glasses.
- Real pixel art on a 64 x 64 grid: every pixel a hard square block, no anti-aliasing,
  no blur, no gradients, no dithering.
- 16 to 24 colours in total, a 1-pixel dark outline around the figure.
- One flat, solid background colour that is not used anywhere in the figure.
- No text, no frame, no shadow on the background.
```

Then check two things:

- **The grid.** Models often draw uneven "fake" pixels, and some ignore the grid size. Zoom in: the blocks must be
  even squares with no soft halos. If they are not, ask again ("make every pixel an even hard square on a 64 x 64
  grid"), fix it in an editor below, or pass `--cell` to `pixme init` with the real block size.
- **The likeness and the rights.** The model changes details on every run; generate a few and keep the one that
  looks most like you. Read the tool's terms for what you may do with the result.

## Option 2: draw it by hand (best result)

Put your photo on a layer under the canvas, trace the main shapes, then clean up by eye. This takes longer, but it
gives the clearest face and the easiest animation later. It is also the best way to clean up a result from option 1.

| Editor | Cost | Notes |
| --- | --- | --- |
| [Aseprite](https://www.aseprite.org/) | Paid | The common standard for pixel art and animation |
| [Pixelorama](https://pixelorama.org/) | Free, open source | Desktop and web; timeline, palettes from Lospec |
| [LibreSprite](https://libresprite.github.io/) | Free, open source | A fork of an older Aseprite; looks and works much the same |
| [Piskel](https://www.piskelapp.com/) | Free | In the browser, nothing to install; simple |

Tips: start on a 48 × 48 or 64 × 64 canvas, keep to about 16 to 32 colours (palettes on
[Lospec](https://lospec.com/palette-list)), and draw the eyes and the mouth with care; they carry the expression.

## Option 3: convert a photo with a pixelate tool, then clean up

These tools pixelate a photo with fixed rules, with no AI. Faces usually come out muddy, so treat the result as a
first draft and fix the eyes, mouth and outline by hand.

| Tool | Kind | Notes |
| --- | --- | --- |
| [Pyxelate](https://github.com/sedthh/pyxelate) | Python, MIT | Picks pixel colours from edge directions and builds a small palette; slow on big images |
| [Pixel It](https://github.com/giventofly/pixelit) | JavaScript, MIT | Runs in the browser; has an online demo |

## Then

```sh
pixme init my-avatar.png --out me
```

[pixel-init](../skills/pixel-init/SKILL.md) explains how to judge the result and fix the grid.
