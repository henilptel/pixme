"""The finished poses of the sprite, for the drawing scripts: read from the sprite itself, not from drafts.

    from pose import BASE, pose      # with studio/tools on sys.path
    pose("celebrate", 3)             # pose 3 of celebrate (an RGBA image), as its draft numbered it (frame-03.png)

A baked action (actions/<name>.py, written by tools/bake_frames.py via bake.py) keeps every pose of its draft as the
pixels that differ from base.png, in the draft's order; this rebuilds pose i exactly. It reads the file as data
(ast.literal_eval), so no action code runs.
"""

import ast
from functools import cache
from pathlib import Path

from PIL import Image

STUDIO = Path(__file__).resolve().parents[1]
BASE_PATH = STUDIO / "base.png"
BASE = Image.open(BASE_PATH).convert("RGBA")


@cache
def _poses(name: str) -> list:
    tree = ast.parse((STUDIO / "actions" / f"{name}.py").read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "POSES" for t in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError(f"actions/{name}.py has no POSES: it is not a baked action")


def pose(name: str, i: int) -> Image.Image:
    """Pose i of a baked action, as a new RGBA image."""
    im = BASE.copy()
    p = im.load()
    for colour, runs in _poses(name)[i].items():
        h = colour.lstrip("#")
        c = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16) if len(h) == 8 else 255)
        for x, y, w in runs:
            for k in range(w):
                p[x + k, y] = c
    return im
