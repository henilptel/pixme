# Security

pixme runs on your machine, on your files. This page says what runs where, and what pixme does not protect
you from.

## What runs where

| Part | Runs | Reads | Writes |
| --- | --- | --- | --- |
| Skills (`skills/`) | Nothing. They are Markdown: instructions for the agent. They bundle no scripts. | — | — |
| `pixme init` | The engine, in Python. | The picture you name. | `base.png`, `sprite.json`, an empty `actions/` in `--out`. |
| `pixme render` | The engine, plus each `actions/*.py` **in the same process**. | The sprite folder. | `frames/`, `sprite.json`. |
| `pixme check` | The same as render (it builds each action twice). | The sprite folder. | Nothing. |
| `pixme sheet` | The engine. | `sprite.json`, `frames/` (with `--base`: `base.png`). | `sheets/`. |
| `pixme map` | The engine. | `sprite.json`, `base.png`. | Nothing; it prints. |
| `pixme preview` | The engine. | `sprite.json`, `frames/`. | `preview.html`. |
| `preview.html` | Your browser. Plain JS, no network requests; the frames are inlined. | — | — |

The engine makes no network calls and starts no shell or subprocess. Its one dependency is Pillow.

## Action code runs in-process

An action is Python. `pixme render` and `pixme check` run it inside the pixme process, with your user's rights.
Before they run it, they lint it (`pixme check`, the `imports` check):

- imports only from `pixme.sdk` and `math`, `itertools`, `functools`, `collections`, `dataclasses`, `enum`,
  `typing`, `operator`, `__future__`, plus shared helpers in the same folder (`from _face import ...` loads
  `actions/_face.py`, never a Python module of that name); every helper gets the same lint, and nothing runs
  if one fails;
- no `open`, `exec`, `eval`, `compile`, `__import__`, `globals`, `locals`, `vars`, `getattr`, `setattr`,
  `delattr`, `breakpoint`, `input`;
- no `__dunder__` attribute access.

**The lint is not a sandbox.** It catches mistakes and obvious misuse. A file written to get past it may
succeed. Only render sprite folders you trust, the same way you only run code you trust.

## How to review an action

Before you render an action someone else wrote (a pull request, a shared sprite, an agent's output):

1. Run `pixme check <name>` first and read the `imports` line. A `FAIL` there means stop.
2. Read the file. It should be short: a `build(s)` that copies, fills, pastes, shifts and stacks frames.
3. Look for anything that is not drawing: string building that looks like code, very long literals, deep
   attribute chains, `lambda` tricks, anything that touches `s` in ways the [SDK reference](../skills/pixel-animate/references/sdk.md) does not list.
4. Check the size of what it makes: a sane frame count (tens, not thousands) and ms per frame.
5. When in doubt, render it in a throwaway container or VM with no secrets and no network.

## For agents using the skills

- The skills write only inside the sprite folder: `actions/`, `sprite.json`, and the build output.
- An agent should not run `pixme` on a folder it was not asked to work on, and should show the user any
  action it did not write before rendering it.

## Reporting a problem

Open a private security advisory on the GitHub repository rather than a public issue.
