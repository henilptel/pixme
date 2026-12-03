<h1 align="center">pixme</h1>

<p align="center">Turn a pixel-art avatar into a full set of animations, drawn by your coding agent.</p>

<p align="center">
  <a href="https://github.com/henilptel/pixme/actions/workflows/ci.yml"><img src="https://github.com/henilptel/pixme/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-blue" alt="Licence: MIT"></a>
  <a href="#quick-start"><img src="https://img.shields.io/badge/Claude_Code-plugin-D97757" alt="Claude Code plugin"></a>
</p>

<p align="center">
  <img src="docs/video/pixme.gif" alt="A pixel-art avatar turned into a sprite that plays its moves">
</p>

- Your face stays exact. Nothing is redrawn by AI: every move is built from the pixels of your picture, and
  `pixme check` fails any colour you did not declare.
- Moves are code. Each move is a short Python file, and the same source always renders the same frames, byte for
  byte.
- Every move must pass `pixme check` before it is done: clean imports, a valid build, frames inside the canvas,
  sane timing, only your colours, a clean start and end (or loop seam), the same pixels on every render, and
  frames on disk that match the source.
- It works with Claude Code, Codex and other agents that read Agent Skills.
- Export to GIF, Slack and Discord emoji, a web player, and a game sprite sheet.

## Quick start

You need Python 3.11 or later.

1. Install the engine. Until pixme is on PyPI, install it from a clone, in a virtual environment:

   ```sh
   git clone https://github.com/henilptel/pixme ~/pixme
   python3 -m venv ~/pixme/.venv
   ~/pixme/.venv/bin/pip install -e ~/pixme/packages/pixme
   export PATH="$HOME/pixme/.venv/bin:$PATH"   # add this line to your shell profile too
   pixme --version
   ```

2. Start Claude Code from that shell, so it finds `pixme`, and add the plugin:

   ```
   /plugin marketplace add henilptel/pixme
   /plugin install pixme@pixme
   ```

3. Give it your picture and ask: "make my avatar a sprite and teach it to blink".

Then try "add a wave" or "export it for my README". For Codex, other agents, or the CLI alone, see
[docs/install.md](docs/install.md).

## How it works

`pixme init` finds the pixel grid in your picture and saves it as a sprite: a base image and a `sprite.json`. Your
agent then writes each move as a small Python file against the pixme SDK, renders it, runs the checks, looks at the
frames and fixes what fails. When every move passes, `pixme export` writes the files you need.

## Learn more

- [Install](docs/install.md): other agents, the CLI alone, export targets and the web player
- [Writing actions](docs/writing-actions.md): write a move by hand, step by step
- [Export](docs/export.md): the targets, their size budgets and the sprite sheet format
- [Web player](docs/player.md): the `<pixel-sprite>` element
- [Format](docs/format.md): `sprite.json` and its hints
- [Security](docs/security.md): what runs where, and how to review an action
- [Demo sprite](examples/demo/): a finished sprite with 12 moves
- [Full video](docs/video/pixme.mp4)

---

Code: [MIT](LICENSE). The demo character is © its owner, all rights reserved — see [NOTICE](NOTICE).
