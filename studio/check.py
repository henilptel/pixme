"""Check the studio before it goes live (CI runs this on every push; a failure stops the hub deploy).

    python studio/check.py

For every animation in anim/: anim.json has the right fields, every frame file exists and is 61 x 61, no stray frame
files, frame times are 40..10000 ms, a one-shot ends on the base pose (and starts on it, unless it is listed below),
"outfits" names outfits that exist. For the outfits: outfits/anchors.json holds an anchor for every frame, so a build
never has to guess one (run outfits/outfit.py and commit anchors.json after changing frames).
"""

import hashlib
import json
import sys
from pathlib import Path

from PIL import Image

D = Path(__file__).resolve().parent
N = 61
# One-shots that start away from the base pose by design.
STARTS_ELSEWHERE = {
    "alert": "opens on the startle",
    "nod": "opens with the chin already up",
    "wake": "starts where sleep ends",
    "glance-left": "the eyes are already moving on the first frame",
    "glance-right": "the eyes are already moving on the first frame",
}


def pixels(path):
    return Image.open(path).convert("RGBA").tobytes()


def main():
    errors = []
    base = pixels(D / "anim/idle/frame-00.png")
    outfits = {p.stem for p in (D / "outfits").glob("*.py") if p.stem != "outfit"}
    anchors = json.loads((D / "outfits/anchors.json").read_text()) if (D / "outfits/anchors.json").exists() else {}
    names = sorted(p.parent.name for p in (D / "anim").glob("*/anim.json"))
    for name in names:
        a = D / "anim" / name
        say = lambda msg, name=name: errors.append(f"{name}: {msg}")  # noqa: E731
        try:
            meta = json.loads((a / "anim.json").read_text())
        except ValueError as e:
            say(f"anim.json is not JSON ({e})")
            continue
        if meta.get("action") != name:
            say(f'"action" is {meta.get("action")!r}, not the folder name')
        if not isinstance(meta.get("loop"), bool):
            say('"loop" must be true or false')
        if not isinstance(meta.get("notes"), str) or not meta.get("notes"):
            say('"notes" must be a sentence')
        frames = meta.get("frames")
        if not isinstance(frames, list) or not frames:
            say('"frames" must be a non-empty list')
            continue
        for o in meta.get("outfits", []):
            if o not in outfits:
                say(f'"outfits" names {o!r}, which is not in outfits/')
        used = set()
        for i, f in enumerate(frames):
            ms = f.get("ms")
            if not isinstance(ms, int) or not 40 <= ms <= 10000:
                say(f"frame {i}: {ms!r} ms is outside 40..10000")
            p = a / str(f.get("file"))
            if not p.exists():
                say(f"frame {i}: {f.get('file')} does not exist")
                continue
            used.add(p.name)
        for p in sorted(a.glob("*.png")):
            if p.name not in used:
                say(f"{p.name} is not used by anim.json")
        files = [a / f["file"] for f in frames if (a / f["file"]).exists()]
        for p in sorted(set(files)):
            im = Image.open(p)
            if im.size != (N, N):
                say(f"{p.name} is {im.size[0]} x {im.size[1]}, not {N} x {N}")
            h = hashlib.sha1(im.convert("RGBA").tobytes()).hexdigest()[:16]
            if anchors and h not in anchors:
                say(f"{p.name} has no anchor in outfits/anchors.json: run outfits/outfit.py and commit anchors.json")
        if not meta.get("loop") and files and not meta.get("outfits"):
            if pixels(files[-1]) != base:
                say("a one-shot must end on the base pose")
            if pixels(files[0]) != base and name not in STARTS_ELSEWHERE:
                say("a one-shot must start on the base pose (or be listed in STARTS_ELSEWHERE with why)")
    for e in errors:
        print("FAIL", e)
    print(f"{len(names)} animations, {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
