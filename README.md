# pixme

> **Licence:** the code is MIT (see [LICENSE](LICENSE)). The demo character and every image, frame, GIF or video of it
> are all rights reserved and not covered by the MIT licence; see [NOTICE](NOTICE).

**Your pixel avatar, alive everywhere. Animated by your coding agent.**

Give your agent a pixel-art picture. It turns it into a sprite, animates it pixel by pixel through a small,
tested SDK, checks every frame, and shows you the result.

## See it

- **[How it moves](docs/video/index.html):** a short self-playing explainer, from a picture to an animated sprite.
  GitHub shows the HTML as source; open the file locally, or through GitHub Pages, to play it.
  `python docs/video/build.py` builds it again.
- **[Demo preview](examples/demo/preview.html):** every demo action, playing.

![One frame from each of the 12 demo actions](docs/video/gallery.png)

_The character in these images is all rights reserved and not covered by the MIT licence; see [NOTICE](NOTICE)._

## How it works

| Layer | What it is |
| --- | --- |
| **Skills** (`skills/`) | What the agent knows: `pixel-init`, `pixel-animate`, `pixel-check`, `pixel-preview`, `pixel-export`, the animation rules and 10 action briefs. Instructions only; they call the CLI. |
| **Engine** (`packages/pixme/`) | A deterministic Python library and CLI: `pixme init`, `render`, `check`, `sheet`, `preview`, `export`, plus the SDK that actions are written in. |
| **Format** (`schema/`) | `sprite.json` (versioned, with a JSON Schema), `actions/<name>.py` (source), `frames/` (build output). |
| **Targets** | A preview page, and `pixme export`: README GIF, Slack and Discord emoji, sprite sheet, animated PNG. |

One rule: an action is source code. Frames are build output. The same source gives byte-identical frames.

## Quick start

### Claude Code

```
/plugin marketplace add henilptel/pixme
/plugin install pixme@pixme
```

On Claude Code 2.1.275 or later, one line does both: `/plugin install pixme --marketplace henilptel/pixme`.
Then ask: "make my avatar a sprite and make it blink". The skills show up as `/pixme:pixel-init` and so on.

### Other agents (Codex, Cursor, and any agent that reads Agent Skills)

Copy the five folders in `skills/` into the agent's skills folder. Copy them together: `pixel-init` and
`pixel-check` point to the rules in `pixel-animate/references/`.

| Agent | For one repo | For you, in every repo |
| --- | --- | --- |
| Codex | `.agents/skills/` (in the repo root, or any folder from where you start Codex up to the root) | `~/.agents/skills/` |
| Cursor | `.agents/skills/` or `.cursor/skills/` | `~/.agents/skills/` or `~/.cursor/skills/` |

```sh
mkdir -p ~/.agents/skills && cp -R skills/* ~/.agents/skills/   # both Codex and Cursor read this one
```

Sources: [Codex, Agent Skills](https://developers.openai.com/codex/skills) and
[Cursor, Agent Skills](https://cursor.com/docs/context/skills). Cursor also reads `.claude/skills/` and `.codex/skills/`.

### CLI only

```sh
pip install -e packages/pixme       # from a clone, in a venv (Python 3.11+)
# once published: uvx pixme ...  or  pipx run pixme ...

pixme init avatar.png --out me      # picture -> me/base.png + me/sprite.json
# write me/actions/blink.py against pixme.sdk (see docs/writing-actions.md)
pixme render --dir me               # frames/<action>/NN.png + manifest entries
pixme check --dir me                # machine checks; exit 1 on any failure
pixme sheet --dir me                # sheets/<action>.png to look at
pixme preview --dir me              # preview.html plays every action
pixme export gif --dir me           # me/export/gif/<action>.gif for a README (see docs/export.md)
```

Action files run in-process with full Python rights; `pixme check` lints their imports but is not a sandbox.
Only render sprite folders you trust. See [docs/security.md](docs/security.md).

## Use it everywhere

`pixme export TARGET` writes ready-to-use files from the rendered frames. Same sprite, same bytes.

| Target | Gives | For |
| --- | --- | --- |
| `gif` | `<action>.gif`, 4x, transparent or `--bg` | READMEs and docs |
| `slack` | 128x128 GIF, at most 128 KiB | Slack emoji |
| `discord` | 128x128 GIF, at most 256 KiB | Discord emoji |
| `sheet` | `sheet.png` + Aseprite-style `sheet.json` | Game engines and tools |
| `apng` | `<action>.png`, animated, full alpha | The web |

Over a budget, it merges near-identical frames, then cuts colours, then lowers the scale, and says so.
Details: [docs/export.md](docs/export.md). In an agent, the `pixel-export` skill does it for you.

## On the web

`<pixel-sprite>` plays a sprite folder in any page. It has no dependencies and no build step. (The npm package `@pixme/player` is not published yet; until then, use `packages/player/index.js`.)

```html
<script type="module" src="https://unpkg.com/@pixme/player"></script>
<pixel-sprite src="me/sprite.json" scale="4" autoplay idle-levels="30s:fidget,8m:sleep"></pixel-sprite>
<script type="module">document.querySelector("pixel-sprite").play("happy")</script>
```

Real frame timing, `play()` and events, optional idle levels, a still frame under reduced motion, and a pause
when it is off screen or the tab is hidden. Details: [docs/player.md](docs/player.md).

## The core loop

```
brief -> write actions/<name>.py -> pixme render -> pixme check -> pixme sheet (look) -> done
              ^                                                          |
              +---------------------- fix (up to 5 rounds) --------------+
```

The checks cannot be skipped: one-shots start and end on the base (or start on the pose of the action named in
`after`), loops have no jump at the seam, only palette and declared accent colours, effects (colours that are not
in the base) inside the visible box, frame times of 40 ms or more, imports limited to the SDK and pure stdlib, and two renders give identical bytes.

## Docs

| Doc | For |
| --- | --- |
| [docs/format.md](docs/format.md) | `sprite.json` v1 and the hints |
| [docs/writing-actions.md](docs/writing-actions.md) | Writing an action by hand, step by step |
| [docs/export.md](docs/export.md) | `pixme export`: the targets, budgets and the sprite sheet format |
| [docs/security.md](docs/security.md) | What runs where, and how to review an action |
| [Animation rules](skills/pixel-animate/references/SPEC.md) | The rules every action follows |
| [SDK reference](skills/pixel-animate/references/sdk.md) | The API actions use |
| [Action library](skills/pixel-animate/references/library/) | 10 briefs: blink, nod, shake-no, look-around, happy, sad, surprised, sleep, wave, celebrate |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Dev setup, tests, commits |

## Layout

```
.claude-plugin/   plugin.json + marketplace.json (this repo is a Claude Code marketplace)
skills/           the Agent Skills
packages/pixme/   the engine and CLI
schema/           sprite.schema.json
examples/demo/    the demo sprite (all rights reserved, see NOTICE)
docs/             the guides
```
