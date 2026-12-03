# pixme

> **Licence:** the code is MIT (see [LICENSE](LICENSE)). The demo character and every image, frame, GIF or video of it
> are all rights reserved and not covered by the MIT licence; see [NOTICE](NOTICE).

Your pixel avatar, alive everywhere. Animated by your coding agent.

pixme turns a pixel-art picture into a sprite, animates it through a small, tested SDK, checks every frame and
shows the result. Actions are source code (`actions/<name>.py`); frames are build output.

## Quick start (engine)

```sh
pixme init avatar.png --out me        # detect the grid -> me/base.png + me/sprite.json
# write me/actions/blink.py against pixme.sdk
pixme render --dir me                 # frames/<action>/NN.png + manifest entries
pixme check --dir me                  # machine checks; exit 1 on failure
pixme sheet --dir me                  # sheets/<action>.png to look at
pixme preview --dir me                # preview.html, plays every action
```

Layout: `packages/pixme/` (engine + CLI), `schema/` (sprite.json schema), `skills/`, `examples/`, `docs/` (coming).

Action files run in-process with full Python rights; `pixme check` lints their imports but is not a sandbox.
Only render sprite folders you trust.
