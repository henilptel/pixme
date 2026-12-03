<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/readme/title-dark.png">
    <img src="docs/readme/title-light.png" alt="pixme" width="148" height="48">
  </picture>
</h1>

<p align="center">Turn a pixel-art avatar into a full set of animations, drawn by your coding agent.</p>

<p align="center">
  <a href="#quick-start"><img src="https://img.shields.io/badge/Claude_Code-plugin-D97757?logo=claude&logoColor=white" alt="Claude Code plugin"></a>
  <a href="docs/install.md"><img src="https://img.shields.io/badge/Agent_Skills-ready-111111" alt="Agent Skills ready"></a>
  <a href="docs/install.md"><img src="https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white" alt="Python 3.11 or later"></a>
</p>

<p align="center">
  <img src="docs/video/pixme.gif" alt="A pixel-art avatar turned into a sprite that plays its animations">
</p>

## Quick start

**1.** Install the engine (Python 3.11+):

```sh
git clone https://github.com/henilptel/pixme ~/pixme
python3 -m venv ~/pixme/.venv
~/pixme/.venv/bin/pip install -e ~/pixme/packages/pixme
export PATH="$HOME/pixme/.venv/bin:$PATH"   # also add to your shell profile
```

**2.** In Claude Code, started from that shell:

```
/plugin install pixme --marketplace henilptel/pixme
```

**3.** Ask: *make avatar.png a sprite and teach it to blink* (your picture, in the folder where you started Claude Code).

<sub>Allow `Bash(pixme:*)` so pixme commands do not ask each time. No pixel avatar yet? [Make one](docs/pixel-avatar.md). Codex, other agents, CLI only: [Install](docs/install.md).</sub>

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/loop-dark.png">
  <img src="docs/readme/loop-light.png" width="976" alt="The agent's loop: brief, write the source, render, check, look, done. A failed check or a wrong look goes back to write, up to 5 rounds.">
</picture>

## Learn more

- [Install](docs/install.md): other agents and the CLI
- [Writing animations](docs/writing-actions.md): make your own
- [Export](docs/export.md): GIF, emoji, web, sprite sheet
- [Demo](examples/demo/): a finished sprite with 14 animations

<p align="center"><img src="docs/readme/footer.gif" width="360" height="29" alt=""></p>

<p align="center"><sub><a href="LICENSE">MIT</a> · the demo character is © its owner (<a href="NOTICE">NOTICE</a>)</sub></p>
