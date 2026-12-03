# Contributing

## Setup

Python 3.11 or later.

```sh
python3 -m venv .venv
.venv/bin/pip install -e "packages/pixme[dev]"
```

`.venv/bin/pixme` is now the CLI, and edits to `packages/pixme/src` take effect at once.

## Tests and lint

The same commands CI runs:

```sh
.venv/bin/ruff check packages
.venv/bin/ruff format --check packages
.venv/bin/pytest packages/pixme -q
```

For the plugin manifests and the skills (needs Claude Code):

```sh
claude plugin validate .
```

## What goes where

| Change | Where |
| --- | --- |
| Engine, CLI, SDK | `packages/pixme/src/pixme/`, with a test in `packages/pixme/tests/` |
| The manifest format | `schema/sprite.schema.json` and `pixme/manifest.py` together, plus `docs/format.md` |
| What agents know | `skills/*/SKILL.md`; long material in `skills/pixel-animate/references/` |
| A new library brief | `skills/pixel-animate/references/library/<name>.md`, in the same shape as the others, and a row in the `pixel-animate` skill's table |

Rules:

- Skills hold instructions only. No scripts in `skills/`; code goes in the engine, with tests.
- An SDK change updates `skills/pixel-animate/references/sdk.md` in the same commit.
- Every command in the docs must really work. Run it before you commit.
- No images of real people in tests or docs except the demo sprite, which is all rights reserved (see NOTICE).

## Commits

[Conventional Commits](https://www.conventionalcommits.org/): `type(scope): summary`, for example
`feat(sdk): mirror a layer` or `docs(skills): explain the loop check`. Types: `feat`, `fix`, `docs`, `test`,
`refactor`, `chore`, `ci`. One logical change per commit.

## Licence

By contributing code you agree it is released under the MIT licence (LICENSE). The demo sprite and its images
are not MIT; see NOTICE.
