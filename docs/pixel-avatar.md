# No pixel avatar yet?

pixme starts from pixel art. It keeps every pixel of your picture exactly, so it does not turn a photo into
pixel art itself. Make the pixel avatar first with one of the options below, then run `pixme init`.

## What `pixme init` needs

- **A real pixel grid.** Every art pixel is a clean square block of one colour. An upscaled export is fine
  (pixme finds the grid); a smooth or blurred image is not.
- **Head and shoulders, facing the front,** on a plain background.
- **A small native size:** about 40 to 80 pixels wide works best for animation.
- **A picture you have the right to use.** Use your own photo or art, or a picture whose owner agrees.

## Option 1: draw it by hand (best result)

Put your photo on a layer under the canvas, trace the main shapes, then clean up by eye. This gives the clearest
face and the easiest animation later.

| Editor | Cost | Notes |
| --- | --- | --- |
| [Aseprite](https://www.aseprite.org/) | Paid | The common standard for pixel art and animation |
| [Pixelorama](https://pixelorama.org/) | Free, open source | Desktop and web; timeline, palettes from Lospec |
| [LibreSprite](https://libresprite.github.io/) | Free, open source | A fork of an older Aseprite; looks and works much the same |
| [Piskel](https://www.piskelapp.com/) | Free | In the browser, nothing to install; simple |

Tips: start on a 48 × 48 or 64 × 64 canvas, keep to about 16 to 32 colours (palettes on
[Lospec](https://lospec.com/palette-list)), and draw the eyes and the mouth with care; they carry the expression.

## Option 2: convert a photo, then clean up

These tools pixelate a photo automatically. Faces usually come out muddy, so treat the result as a first draft and
fix the eyes, mouth and outline by hand in one of the editors above.

| Tool | Kind | Notes |
| --- | --- | --- |
| [Pyxelate](https://github.com/sedthh/pyxelate) | Python, MIT | Picks pixel colours from edge directions and builds a small palette; slow on big images |
| [Pixel It](https://github.com/giventofly/pixelit) | JavaScript, MIT | Runs in the browser; has an online demo |

## Option 3: an AI image model, then check the grid

Image models can redraw a photo as pixel art: for example ChatGPT image generation, Google Gemini, Adobe Firefly,
or pixel-art services such as PixelLab and Retro Diffusion. A prompt that works well:

> A 16-bit pixel art portrait of the person in this photo, head and shoulders, facing the front. Keep the face,
> hair and glasses the same. Flat pixel blocks, a limited colour palette, dark outline, plain background.

Then check two things before `pixme init`:

- **The grid.** Models often draw "fake" pixels of uneven size. Zoom in: if the blocks are not even, fix them in an
  editor, or pass `--cell` to `pixme init` with the real block size.
- **The likeness and the rights.** The model changes details on every run; pick the version that looks like you.
  Read the tool's terms for what you may do with the result.

## Then

```sh
pixme init my-avatar.png --out me
```

[pixel-init](../skills/pixel-init/SKILL.md) explains how to judge the result and fix the grid.
