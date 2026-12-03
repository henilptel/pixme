# pixme

Turn a pixel-art avatar into a full set of animations, drawn by your coding agent.

<p align="center">
  <img src="https://raw.githubusercontent.com/henilptel/pixme/main/docs/video/pixme.gif" alt="A pixel-art avatar turned into a sprite that plays its animations" width="640">
</p>

This is the engine: the `pixme` command that the pixme agent skills run. It is deterministic (the same source
gives the same pixels), and it checks every animation before you use it.

```sh
uv tool install pixme      # or: pipx install pixme
pixme --version
```

Then add the skills to your agent. In Claude Code:

```
/plugin install pixme --marketplace henilptel/pixme
```

Put your picture in the folder, then ask: *make avatar.png a sprite and teach it to celebrate.*

| Command | What it does |
| --- | --- |
| `pixme init` | picture → `base.png` + `sprite.json` |
| `pixme map` | the base as text, one letter per colour |
| `pixme render` | runs `actions/*.py`, writes the frames |
| `pixme check` | the machine checks, exit 1 on any failure |
| `pixme sheet` | big contact sheets to judge by eye |
| `pixme preview` | `preview.html` that plays every animation |
| `pixme export` | GIF, Slack and Discord emoji, sprite sheet, APNG |

Animations are small Python files that use `pixme.sdk`. Read more on GitHub:
[install and other agents](https://github.com/henilptel/pixme/blob/main/docs/install.md),
[writing animations](https://github.com/henilptel/pixme/blob/main/docs/writing-actions.md),
[export](https://github.com/henilptel/pixme/blob/main/docs/export.md).

MIT licence. The demo character in the repository is © its owner and is not part of this package
([NOTICE](https://github.com/henilptel/pixme/blob/main/NOTICE)).
