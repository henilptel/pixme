"""Bring drafted frames into the sprite: anim/<name>/ (what a drawing script writes) -> actions/<name>.py -> frames/.

    ../.venv/bin/python bake.py NAME [NAME ...]      (from studio/)

The scripts in tools/ draw an animation as frames in anim/<name>/ (frame-NN.png + anim.json), a draft folder that is
not in git. This bakes each one into actions/<name>.py with tools/bake_frames.py (the frames stored as differences
from base.png), renders it with pixme render and runs pixme check on it. actions/, frames/ and sprite.json are what is
committed; the hub, outfits and checks read only those.
"""

import subprocess
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
ROOT = D.parent
PIXME = [sys.executable, "-m", "pixme"]

# One-shots whose drawn frames start mid-move: a short hold on the base pose first, so they start on it.
LEAD_IN = {"alert": 80, "nod": 80, "glance-left": 80, "glance-right": 80}
# One-shots that start where another action ends.
AFTER = {"wake": "sleep"}


def bake(name: str) -> None:
    src = D / "anim" / name
    if not (src / "anim.json").is_file():
        raise SystemExit(f"no draft: {src}/anim.json (run the script that draws {name} first)")
    cmd = [sys.executable, "-W", "ignore", str(ROOT / "tools/bake_frames.py"), str(src), str(D)]
    if name in LEAD_IN:
        cmd += ["--lead-in", str(LEAD_IN[name])]
    if name in AFTER:
        cmd += ["--after", AFTER[name]]
    subprocess.run(cmd, check=True)


def main(names: list[str]) -> int:
    if not names:
        print(__doc__)
        return 2
    for n in names:
        bake(n)
    subprocess.run([*PIXME, "render", "--dir", str(D), *names], check=True)
    return subprocess.run([*PIXME, "check", "--dir", str(D), *names], check=False).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
