"""Outfits: dress every animation in the sprite folder without redrawing it.

    ../.venv/bin/python outfits/outfit.py santa        (from studio/)

An outfit is a module in outfits/ (santa.py) with a dress(frame, anchor, motion, name) function. This file does the
rest. An action whose sprite.json entry lists "outfits" is made for those outfits only: it is drawn already wearing them,
so it is copied as it is for those outfits and left out of every other one (and of the plain hub). An outfit can
also leave an animation out (LEAVE_OUT in its module): it is not shown while that outfit is picked.

Animations come from the sprite folder: sprite.json and the frames pixme render wrote (studio/frames/).

1. Anchors. For every frame it finds where the head, the crown of the hair and the body sit compared with the base
   sprite (base.png): the offset at which the base's pixels match the frame best, by exact pixel match.
   Results go in outfits/anchors.json keyed by the frame's content hash, so a rerun reuses them (the same frame always
   gets the same anchor, and changing an outfit never moves one). A frame that changes gets a new hash and is matched
   again; an entry with "manual": true is never recomputed.
2. Dressing. Each frame is dressed by the outfit, a pure function of the frame, its anchor and the motion from the
   frame before (for follow-through), so the same inputs always give the same bytes.
3. Output (not in git): export/outfits/<outfit>/<name>/ frames + anim.json, and export/outfits/<outfit>/review/ with
   a GIF and a side-by-side sheet (default above, dressed below) per animation, and checks.json: the numbers the
   review page shows (how well each anchor matched, what the outfit had to work around).
"""

import hashlib
import importlib.util
import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageChops

D = Path(__file__).resolve().parents[1]  # studio/
N = 61
T = (0, 0, 0, 0)
BASE = Image.open(D / "base.png").convert("RGBA")


def actions():
    """{name: {"loop", "notes", "frames": [{"file", "ms"}], ...}} from sprite.json; "file" is relative to studio/."""
    m = json.loads((D / "sprite.json").read_text())
    return {n: {**a, "frames": [{"file": f, "ms": ms} for f, ms in a["frames"]]} for n, a in m["actions"].items()}


ANCHORS = D / "outfits/anchors.json"
ALGO = 2  # bump when the matching changes, so every stored anchor is recomputed once

# The parts matched to find each anchor: rows of the base sprite (and x range).
PARTS = {
    "crown": (0, 9, 8, 54),  # the top of the hair, which lands a frame late in many animations
    "head": (9, 23, 8, 54),  # the bangs and the sides of the hair down to the brows: no eyes or mouth
    "body": (46, N, 0, N),  # the shoulders and the hoodie
}
NEAR = [(dx, dy) for dy in range(-4, 7) for dx in range(-4, 5)]  # tried first
FAR = [(dx, dy) for dy in range(-6, N + 1) for dx in range(-4, 5)]  # if nothing near matches well (peek)
GOOD = 0.85  # a match at least this good ends the search
TRUST = 0.5  # below this the part is not where any offset puts it (covered, out of the frame): no anchor
NEAR_COLOUR = 40  # "close": every channel within this of the base, as when a screen's glow tints the hoodie
MIN_VISIBLE = 40  # fewer base pixels than this on the canvas: the part is out of the frame


def shift(img, dx, dy):
    out = Image.new("RGBA", (N, N), T)
    out.alpha_composite(img.crop((max(0, -dx), max(0, -dy), N - max(0, dx), N - max(0, dy))), (max(0, dx), max(0, dy)))
    return out


def _part(name):
    y0, y1, x0, x1 = PARTS[name]
    img = Image.new("RGBA", (N, N), T)
    img.paste(BASE.crop((x0, y0, x1, y1)), (x0, y0))
    return img


_PARTS = {k: _part(k) for k in PARTS}


def _score(frame, part, dx, dy):
    """(score, visible pixel count). The score is the mean of the fraction of the part's visible pixels that match
    the frame exactly and the fraction that are close (a tinted hoodie still counts, a hand or a laptop does not)."""
    moved = shift(part, dx, dy)
    mask = moved.getchannel("A").point(lambda a: 255 if a else 0)
    visible = mask.histogram()[255]
    if visible < MIN_VISIBLE:
        return 0.0, visible
    diff = ImageChops.difference(frame, moved)
    r, g, b, a = diff.split()
    most = ImageChops.lighter(ImageChops.lighter(r, g), ImageChops.lighter(b, a))
    wrong = ImageChops.multiply(most.point(lambda v: 255 if v else 0), mask).histogram()[255]
    far = ImageChops.multiply(most.point(lambda v: 255 if v > NEAR_COLOUR else 0), mask).histogram()[255]
    return 1 - (wrong + far) / (2 * visible), visible


def find(frame, name):
    """The offset of one part: the best exact match, ties to the smallest move. None if the part is out of frame."""
    part = _PARTS[name]
    best = None
    for cands in (NEAR, FAR):
        for dx, dy in cands:
            s, vis = _score(frame, part, dx, dy)
            if vis < MIN_VISIBLE:
                continue
            key = (round(s, 4), -(abs(dx) + abs(dy)))
            if best is None or key > best[0]:
                best = (key, dx, dy, s)
        if best and best[3] >= GOOD:
            break
    if best is None or best[3] < TRUST:
        return None
    return {"d": [best[1], best[2]], "match": round(best[3], 3)}


def settle(anchors, files):
    """An animation's anchors, with each part that has no anchor in a frame (covered by a prop, say) taken from the
    nearest frame that has one, earlier first. A body covered in every frame (behind a laptop) is assumed unmoved; a
    part out of the frame stays None. Deterministic."""
    out = {f: dict(anchors[f]) for f in files}
    for part in PARTS:
        have = [i for i, f in enumerate(files) if anchors[f].get(part)]
        for i, f in enumerate(files):
            if not out[f].get(part) and have and not _out_of_frame(anchors[f], part):
                j = min(have, key=lambda k: (abs(k - i), k > i))
                out[f][part] = {**anchors[files[j]][part], "from": files[j]}
            elif not out[f].get(part) and not have and part == "body" and not _out_of_frame(anchors[f], part):
                out[f][part] = {"d": [0, 0], "match": 0.0, "from": "assumed"}  # covered in every frame (a laptop)
    return out


def _out_of_frame(a, part):
    """A part is out of the frame (not just covered) when the head is far down: the whole sprite has moved (peek)."""
    h = a.get("head") or a.get("crown")
    return bool(h) and h["d"][1] > 8 or (not a.get("head") and not a.get("crown"))


def frame_hash(path):
    """The hash of the frame's pixels (not its file): PNG bytes change with the Pillow version (12 and 13 encode the same
    pixels differently), the pixels do not."""
    im = Image.open(path).convert("RGBA")
    return hashlib.sha1(im.tobytes()).hexdigest()[:16]


def save_png(im, path):
    """Write a PNG only if the file does not already hold these pixels, so a rerun with another Pillow version does not
    rewrite unchanged files."""
    if path.exists() and Image.open(path).convert("RGBA").tobytes() == im.convert("RGBA").tobytes():
        return
    im.save(path)


def load_anchors():
    return json.loads(ANCHORS.read_text()) if ANCHORS.exists() else {}


def anchors_for(name, store):
    """{file: anchor} for one animation, from the store when the frame is unchanged, else matched and stored."""
    out = {}
    files = sorted({f["file"] for f in actions()[name]["frames"]})
    for f in files:
        path = D / f
        h = frame_hash(path)
        a = store.get(h)
        if not a or (a.get("algo") != ALGO and not a.get("manual")):
            frame = Image.open(path).convert("RGBA")
            a = {"algo": ALGO, **{k: find(frame, k) for k in PARTS}}
            store[h] = a
        out[f] = a
    return out


def save_anchors(store, used):
    """Keep only the anchors of frames that exist now: a redrawn frame's old entry goes."""
    keep = {h: a for h, a in store.items() if h in used}
    ANCHORS.write_text(json.dumps(dict(sorted(keep.items())), indent=0, sort_keys=True) + "\n")


def _load_outfit(name):
    """outfits/<name>.py, loaded by its path under a name of its own (outfit_<name>), so it can never clash with an
    animation's script of the same name; the drawing helpers it uses (tools/reactions/_*.py) come after on the path."""
    sys.modules.setdefault("outfit", sys.modules[__name__])
    helpers = str(D / "tools/reactions")
    if helpers not in sys.path:
        sys.path.append(helpers)
    spec = importlib.util.spec_from_file_location(f"outfit_{name}", D / "outfits" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build(outfit_name):
    outfit = _load_outfit(outfit_name)
    store = load_anchors()
    out = D / "export/outfits" / outfit_name
    review = out / "review"
    review.mkdir(parents=True, exist_ok=True)
    checks = {}
    every = actions()
    names = sorted(every)
    used = set()
    for name in names:  # every frame's anchors, whether or not this outfit dresses it (the store serves every outfit)
        files = {f["file"] for f in every[name]["frames"]}
        anchors_for(name, store)
        used.update(frame_hash(D / f) for f in files)
    for name in names:
        meta = every[name]
        raw = anchors_for(name, store)
        anchors = settle(raw, sorted(raw))
        frames = [(Image.open(D / f["file"]).convert("RGBA"), f["ms"], anchors[f["file"]]) for f in meta["frames"]]
        only = meta.get("outfits")  # made for these outfits only: drawn already wearing them
        if only and outfit_name not in only:
            continue
        if name in getattr(outfit, "LEAVE_OUT", {}):  # this outfit does not show it
            checks[name] = {"left_out": outfit.LEAVE_OUT[name]}
            shutil.rmtree(out / name, ignore_errors=True)
            continue
        skip = bool(only)
        dressed, notes = [], []
        prev = frames[-1][2] if meta.get("loop") else frames[0][2]
        for img, _ms, a in frames:
            if skip:
                dressed.append(img)
            else:
                im, note = outfit.dress(img, a, prev, name)
                dressed.append(im)
                notes.append(note)
            prev = a
        # frames: identical dressed frames share a file
        d = out / name
        d.mkdir(parents=True, exist_ok=True)
        keys, lst = [], []
        for im, (_, ms, _) in zip(dressed, frames, strict=True):
            k = im.tobytes()
            if k not in keys:
                keys.append(k)
                save_png(im, d / f"frame-{len(keys) - 1:02}.png")
            lst.append({"file": f"frame-{keys.index(k):02}.png", "ms": ms})
        for p in d.glob("frame-*.png"):  # frames left from a longer earlier version
            if int(p.stem[6:]) >= len(keys):
                p.unlink()
        (d / "anim.json").write_text(json.dumps({**meta, "frames": lst, "outfit": outfit_name}, indent=2) + "\n")
        _review(review, name, frames, dressed)
        checks[name] = _summary(name, frames, notes, skip, f"made for the {outfit_name} outfit, drawn already wearing it")
    save_anchors(store, used)
    (review / "checks.json").write_text(json.dumps(checks, indent=1) + "\n")
    print(f"{outfit_name}: {len(names)} animations dressed -> {out}")


def _review(review, name, frames, dressed):
    Z, BG = 6, (222, 218, 211, 255)
    big = []
    for im in dressed:
        bg = Image.new("RGBA", (N, N), BG)
        bg.alpha_composite(im)
        big.append(bg.convert("RGB").resize((N * Z, N * Z), Image.NEAREST))
    big[0].save(review / f"{name}.gif", save_all=True, append_images=big[1:], duration=[ms for _, ms, _ in frames], loop=0)
    plain = []
    for im, _, _ in frames:
        bg = Image.new("RGBA", (N, N), BG)
        bg.alpha_composite(im)
        plain.append(bg.convert("RGB").resize((N * Z, N * Z), Image.NEAREST))
    plain[0].save(review / f"{name}-default.gif", save_all=True, append_images=plain[1:], duration=[ms for _, ms, _ in frames], loop=0)
    # the sheet: every distinct frame, default above and dressed below
    seen, cols = [], []
    for (im, _, _), dr in zip(frames, dressed, strict=True):
        k = im.tobytes() + dr.tobytes()
        if k not in seen:
            seen.append(k)
            cols.append((im, dr))
    s, pad = 4, 4
    sheet = Image.new("RGBA", (len(cols) * (N * s + pad) + pad, 2 * (N * s + pad) + pad), (150, 150, 155, 255))
    for i, pair in enumerate(cols):
        for r, im in enumerate(pair):
            bg = Image.new("RGBA", (N, N), BG)
            bg.alpha_composite(im)
            sheet.paste(bg.resize((N * s, N * s), Image.NEAREST), (pad + i * (N * s + pad), pad + r * (N * s + pad)))
    sheet.save(review / f"{name}-sheet.png")


def _summary(name, frames, notes, skip, why):
    if skip:
        return {"skip": why}
    worst = {}
    for k in PARTS:
        ms = [a[k]["match"] for _, _, a in frames if a.get(k) and "from" not in a[k]]
        worst[k] = min(ms) if ms else None
    merged = {}
    for n in notes:
        for k, v in n.items():
            merged[k] = merged.get(k, 0) + v
    borrowed = sorted({k for _, _, a in frames for k in PARTS if a.get(k) and "from" in a[k]})
    return {
        "match": worst,
        "frames_out": sum(1 for _, _, a in frames if not a.get("head") and not a.get("crown")),
        "borrowed": borrowed,
        **merged,
    }


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "santa")
