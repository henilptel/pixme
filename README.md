<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/readme/title-dark.png">
    <img src="docs/readme/title-light.png" alt="pixme" width="148" height="48">
  </picture>
</h1>

<p align="center">Turn a pixel-art avatar into a full set of animations, drawn by your coding agent.</p>

<p align="center">
  <a href="#-quick-start"><img src="https://img.shields.io/badge/Claude_Code-plugin-D97757?logo=claude&logoColor=white" alt="Claude Code plugin"></a>
  <a href="docs/install.md"><img src="https://img.shields.io/badge/Agent_Skills-ready-111111" alt="Agent Skills ready"></a>
  <a href="docs/install.md"><img src="https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white" alt="Python 3.11 or later"></a>
</p>

<p align="center">
  <img src="docs/video/pixme.gif" alt="A pixel-art avatar turned into a sprite that plays its animations">
</p>

## <img src="docs/readme/quick-start.gif" width="32" height="32" align="absmiddle" alt=""> Quick start

```sh
git clone https://github.com/henilptel/pixme ~/pixme
python3 -m venv ~/pixme/.venv
~/pixme/.venv/bin/pip install -e ~/pixme/packages/pixme
export PATH="$HOME/pixme/.venv/bin:$PATH"

# then in Claude Code, started from that shell:
/plugin marketplace add henilptel/pixme
/plugin install pixme@pixme
```

Python 3.11 or later. Add the `export PATH` line to your shell profile too.

Then ask: *make my avatar a sprite and teach it to blink.*

No pixel avatar yet? See [docs/pixel-avatar.md](docs/pixel-avatar.md). For Codex, other agents or the CLI alone, see [docs/install.md](docs/install.md).

## <img src="docs/readme/how-it-works.gif" width="32" height="32" align="absmiddle" alt=""> How it works

<p align="center">
  <img src="docs/readme/picture.png" width="61" height="61" alt="The picture">
  &nbsp;&nbsp;&nbsp;
  <img src="docs/readme/sprite.png" width="61" height="61" alt="The sprite pixme makes from it">
  &nbsp;&nbsp;&nbsp;
  <img src="docs/readme/animations.gif" width="61" height="61" alt="One of its animations">
  <br>
  <sub>picture &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; sprite &nbsp;&nbsp;&nbsp;&nbsp;&nbsp; animations</sub>
</p>

## <img src="docs/readme/learn-more.gif" width="32" height="32" align="absmiddle" alt=""> Learn more

- [Install](docs/install.md): other agents and the CLI
- [Writing animations](docs/writing-actions.md): make your own
- [Export](docs/export.md): GIF, emoji, web, sprite sheet
- [Demo](examples/demo/): a finished sprite with 14 animations

<p align="center"><img src="docs/readme/footer.gif" width="360" height="29" alt=""></p>

<p align="center"><sub><a href="LICENSE">MIT</a> · the demo character is © its owner (<a href="NOTICE">NOTICE</a>)</sub></p>
