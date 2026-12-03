# Install and use pixme

pixme has two parts. The skills (`skills/`) tell an agent what to do; the engine (`packages/pixme/`) is the
`pixme` command they run. Every agent needs the engine. The plugin or the skills folders only bring the skills.

## The engine

pixme needs Python 3.11 or later. Until it is on PyPI, install it from a clone, in a virtual environment:

```sh
git clone https://github.com/henilptel/pixme ~/pixme
python3 -m venv ~/pixme/.venv
~/pixme/.venv/bin/pip install -e ~/pixme/packages/pixme
export PATH="$HOME/pixme/.venv/bin:$PATH"   # add this line to your shell profile too
pixme --version
```

Once pixme is on PyPI, `uvx pixme ...` or `pipx run pixme ...` will work without a clone.

## Claude Code

Start Claude Code from a shell that has `pixme` on its PATH, then add the plugin:

```
/plugin marketplace add henilptel/pixme
/plugin install pixme@pixme
```

On Claude Code 2.1.275 or later, one line does both: `/plugin install pixme --marketplace henilptel/pixme`.
The skills show up as `/pixme:pixel-init` and so on.

Allow `Bash(pixme:*)`. It covers every command the skills run, so only file edits (the animations in `actions/` and
`sprite.json`) ask. Then ask: "make my avatar a sprite and make it blink".

## Other agents

This covers Codex, Cursor / Grok Build, and any agent that reads Agent Skills. Install the engine first, as above.
Then copy the five folders in `skills/` into the agent's skills folder. Copy them together: `pixel-init` and
`pixel-check` point to the rules in `pixel-animate/references/`.

| Agent | For one repo | For you, in every repo |
| --- | --- | --- |
| Codex | `.agents/skills/` (in the folder where you start Codex, or any folder above it up to the repo root) | `~/.agents/skills/` |
| Grok Build desktop app, the Agents Window (was Cursor) | `.agents/skills/` or `.cursor/skills/` | `~/.agents/skills/` or `~/.cursor/skills/` |
| Grok Build terminal | `.grok/skills/` | `~/.agents/skills/` or `~/.grok/skills/` |

```sh
mkdir -p ~/.agents/skills && cp -R skills/* ~/.agents/skills/   # Codex and both Grok Build surfaces read this one
```

Sources, read on 3 December 2026: [Codex, Build skills](https://learn.chatgpt.com/docs/build-skills) (OpenAI's
`developers.openai.com/codex/skills` now redirects there) and
[Grok Build, Agent skills](https://docs.grok.com/build/agents-window/skills) (Cursor's
`cursor.com/docs/context/skills` now redirects there, and cursor.com says "Cursor is now Grok Build"). These
products change fast: if the skills do not show up, check your agent's docs for its skills folder.

## CLI only

```sh
pip install -e packages/pixme       # from a clone, in a venv (Python 3.11+)
# once published: uvx pixme ...  or  pipx run pixme ...

pixme init avatar.png --out me      # picture -> me/base.png + me/sprite.json (default --out: here)
pixme sheet --base --dir me         # me/sheets/_base.png: the base big, to judge it
pixme map --dir me                  # the base as text, with row and column numbers, to write hints
# write me/actions/blink.py against pixme.sdk (see docs/writing-actions.md)
pixme render --dir me               # frames/<action>/NN.png + manifest entries
pixme check --dir me                # machine checks; exit 1 on any failure
pixme sheet --dir me                # sheets/<action>.png to look at
pixme preview --dir me              # preview.html plays every action
pixme export gif --dir me           # me/export/gif/<action>.gif for a README (see docs/export.md)
```

## Security

Action files run in-process with full Python rights; `pixme check` lints their imports but is not a sandbox.
Only render sprite folders you trust. See [security.md](security.md).

## How the parts fit

| Layer | What it is |
| --- | --- |
| Skills (`skills/`) | What the agent knows: `pixel-init`, `pixel-animate`, `pixel-check`, `pixel-preview`, `pixel-export`, the animation rules and 10 animation briefs. Instructions only; they call the CLI. |
| Engine (`packages/pixme/`) | A deterministic Python library and CLI: `pixme init`, `render`, `check`, `sheet`, `map`, `preview`, `export`, plus the SDK that actions are written in. |
| Format (`schema/`) | `sprite.json` (versioned, with a JSON Schema), `actions/<name>.py` (source), `frames/` (build output). |
| Targets | A preview page, and `pixme export`: README GIF, Slack and Discord emoji, sprite sheet, animated PNG. |

Each animation is an *action*: a small Python file in `actions/`. One rule: an action is source code. Frames are
build output. The same source gives byte-identical frames.

## The core loop

```
brief -> write actions/<name>.py -> pixme render -> pixme check -> pixme sheet (look) -> done
              ^                                                          |
              +---------------------- fix (up to 5 rounds) --------------+
```

The checks cannot be skipped: one-shots start and end on the base (or start on the pose of the action named in
`after`), loops have no jump at the seam, only palette and declared accent colours, effects (colours that are not
in the base) inside the visible box, frame times of 40 ms or more, imports limited to the SDK and pure stdlib, and
two renders give identical bytes.

## Export targets

`pixme export TARGET` writes ready-to-use files from the rendered frames. Same sprite, same bytes.

| Target | Gives | For |
| --- | --- | --- |
| `gif` | `<action>.gif`, 4x, transparent or `--bg` | READMEs and docs |
| `slack` | 128x128 GIF, at most 128 KiB | Slack emoji |
| `discord` | 128x128 GIF, at most 256 KiB | Discord emoji |
| `sheet` | `sheet.png` + Aseprite-style `sheet.json` | Game engines and tools |
| `apng` | `<action>.png`, animated, full alpha | The web |

Over a budget, it merges near-identical frames, then cuts colours, then lowers the scale, and says so.
Details: [export.md](export.md). In an agent, the `pixel-export` skill does it for you.

## On the web

`<pixel-sprite>` plays a sprite folder in any page. It has no dependencies and no build step. (The npm package
`@pixme/player` is not published yet; until then, use `packages/player/index.js`.)

```html
<script type="module" src="packages/player/index.js"></script>  <!-- later: https://unpkg.com/@pixme/player -->
<pixel-sprite src="me/sprite.json" scale="4" autoplay idle-levels="30s:fidget,8m:sleep"></pixel-sprite>
<script type="module">document.querySelector("pixel-sprite").play("happy")</script>
```

Real frame timing, `play()` and events, optional idle levels, a still frame under reduced motion, and a pause
when it is off screen or the tab is hidden. Details: [player.md](player.md).

## See it

- [How it moves](video/index.html): a short self-playing explainer, from a picture to an animated sprite. GitHub
  shows the HTML as source; open the file locally, or through GitHub Pages, to play it. `python docs/video/build.py`
  builds it again.
- [Demo preview](../examples/demo/preview.html): every demo animation, playing.

![One frame from each of the 14 demo animations](video/gallery.png)

The demo character, and every image, frame, GIF or video of it, is all rights reserved and not covered by the MIT
licence; see [NOTICE](../NOTICE).

## More docs

| Doc | For |
| --- | --- |
| [format.md](format.md) | `sprite.json` v1 and the hints |
| [writing-actions.md](writing-actions.md) | Writing an animation by hand, step by step |
| [export.md](export.md) | `pixme export`: the targets, budgets and the sprite sheet format |
| [player.md](player.md) | The `<pixel-sprite>` web player |
| [security.md](security.md) | What runs where, and how to review an action |
| [Animation rules](../skills/pixel-animate/references/SPEC.md) | The rules every animation follows |
| [SDK reference](../skills/pixel-animate/references/sdk.md) | The API actions use |
| [Animation library](../skills/pixel-animate/references/library/) | 10 briefs: blink, nod, shake-no, look-around, happy, sad, surprised, sleep, wave, celebrate |
| [CONTRIBUTING.md](../CONTRIBUTING.md) | Dev setup, tests, commits |

## Repo layout

```
.claude-plugin/   plugin.json + marketplace.json (this repo is a Claude Code marketplace)
skills/           the Agent Skills
packages/pixme/   the engine and CLI
schema/           sprite.schema.json
examples/demo/    the demo sprite (all rights reserved, see NOTICE)
docs/             the guides
```
