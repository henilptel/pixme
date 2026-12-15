"""Outfits: every action of a sprite, dressed, without redrawing it.

An outfit is ``outfits/<name>.py`` in the sprite folder with one function, ``build(s)``, that returns a
:class:`pixme.sdk.Outfit` drawn on the rest pose. ``pixme outfit`` dresses every frame through its parts map
(pixme.dress) and writes ``outfits/<name>/frames/`` and ``outfits/<name>/outfit.json``; ``pixme check`` re-dresses
and compares (the same frames and outfit always give the same pixels). Needs a sprite with parts (base.parts.png,
so every frame has its map).
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from . import manifest as mf
from .dress import dress, hat_place, offsets
from .maps import BASE_PARTS, base_frame, read_tags, with_tags
from .render import ActionError, _load, same_pixels
from .sdk import Frame, Outfit

FORMAT = 2
UNDER = "base.under.png"


def outfit_names(root: Path) -> list[str]:
    return sorted(p.stem for p in (root / "outfits").glob("*.py") if not p.name.startswith("_"))


def build_outfit(root: Path, m: dict, name: str) -> Outfit:
    """Run outfits/<name>.py (the same import lint as an action) and call its build(s)."""
    from .check import check_imports
    from .render import sprite_for

    path = root / "outfits" / f"{name}.py"
    problems = check_imports(path)
    if problems:
        raise ActionError(f"outfits/{path.name}: " + "; ".join(problems))
    mod = _load(path, f"pixme_outfit_{name}", {})
    if not callable(getattr(mod, "build", None)):
        raise ActionError(f"outfits/{path.name} has no build(s) function")
    o = mod.build(sprite_for(root, m, ""))
    if not isinstance(o, Outfit):
        raise ActionError(f"outfits/{path.name}: build(s) must return an Outfit, got {type(o).__name__}")
    if o.name != name:
        raise ActionError(f"outfits/{path.name}: the Outfit is named {o.name!r}; it must match the file name {name!r}")
    unknown = sorted(set(o.left_out) - set(m["actions"]))
    if unknown:
        raise ActionError(f"outfits/{path.name}: leaves out {', '.join(unknown)}, which are not actions")
    return o


def tagged(root: Path, file: str) -> Frame:
    """A rendered frame with its parts map."""
    f = Frame.open(root / file)
    mp = root / (file[: -len(".png")] + ".map.png")
    if not mp.is_file():
        raise ActionError(f"{file} has no parts map: run pixme render (the sprite needs {BASE_PARTS})")
    return with_tags(f, read_tags(mp, f.width, f.height))


class Wardrobe:
    """One outfit on one sprite: what every frame needs, loaded once."""

    def __init__(self, root: Path, m: dict, o: Outfit):
        if not (root / BASE_PARTS).is_file():
            raise ActionError(f"outfits need the sprite's parts: {BASE_PARTS} (see pixme parts)")
        self.root, self.o = root, o
        self.base = base_frame(root, m["base"])
        self.under = Frame.open(root / UNDER) if (root / UNDER).is_file() else None
        self.crown = int(m.get("hints", {}).get("crown", 0))

    def action(self, entry: dict) -> list[tuple[Frame, int]]:
        """Every frame of one action, dressed, with its ms. The hat swings after the head moves."""
        frames = [(tagged(self.root, f), ms) for f, ms in entry["frames"]]
        heads = [hat_place(f, self.o, self.crown) or offsets(f, self.crown)["head"] for f, _ in frames]
        prev = heads[-1] if entry["loop"] else heads[0]
        out = []
        for (f, ms), head in zip(frames, heads, strict=True):
            ph = prev or head
            sway = 0 if head is None or ph is None else max(-2, min(2, 2 * (ph[0] - head[0]) + (ph[1] - head[1])))
            out.append((dress(f, self.base, self.under, self.o, self.crown, sway), ms))
            prev = head
        return out


def plan(m: dict, o: Outfit) -> tuple[list[str], dict[str, str]]:
    """(the actions this outfit shows, {action: why it is not shown})."""
    shown, hidden = [], {}
    for n, a in m["actions"].items():
        made_for = a.get("outfits")
        if made_for and o.name not in made_for:
            hidden[n] = "made for " + ", ".join(made_for)
        elif n in o.left_out:
            hidden[n] = o.left_out[n]
        else:
            shown.append(n)
    return shown, hidden


def _dressed(root: Path, m: dict, w: Wardrobe, n: str) -> list[tuple[Frame, int]]:
    a = m["actions"][n]
    return [(Frame.open(root / f), ms) for f, ms in a["frames"]] if a.get("outfits") else w.action(a)


def render_outfit(root: Path, name: str) -> str:
    """Write outfits/<name>/frames/<action>/NN.png and outfits/<name>/outfit.json. Returns a line to print."""
    m = mf.load(root / "sprite.json")
    o = build_outfit(root, m, name)
    w = Wardrobe(root, m, o)
    shown, hidden = plan(m, o)
    out = root / "outfits" / name
    entries = {}
    for n in shown:
        a = m["actions"][n]
        folder = out / "frames" / n
        folder.mkdir(parents=True, exist_ok=True)
        files, order = [], []
        for f, ms in _dressed(root, m, w, n):
            if f not in files:
                files.append(f)
            order.append([f"outfits/{name}/frames/{n}/{files.index(f):02d}.png", ms])
        keep = {f"{i:02d}.png" for i in range(len(files))}
        for p in folder.glob("*.png"):
            if p.name not in keep:
                p.unlink()
        for i, f in enumerate(files):
            data, path = f.png(), folder / f"{i:02d}.png"
            if not same_pixels(path, data):
                path.write_bytes(data)
        entries[n] = {"loop": a["loop"], "frames": order, **({"notes": a["notes"]} if a.get("notes") else {})}
    for p in (out / "frames").glob("*"):
        if p.name not in entries:
            shutil.rmtree(p)
    doc = {"version": FORMAT, "name": name, "notes": o.notes, "actions": entries, "left_out": dict(sorted(hidden.items()))}
    (out / "outfit.json").write_text(mf.dumps(doc))
    return f"{name}: {len(entries)} actions dressed, {len(hidden)} not shown -> outfits/{name}/"


def check_outfit(root: Path, name: str) -> list[tuple[str, str]]:
    """[(status, message)] for one outfit: it builds, and its frames on disk are what dressing gives now."""
    m = mf.load(root / "sprite.json")
    try:
        o = build_outfit(root, m, name)
        w = Wardrobe(root, m, o)
    except Exception as e:
        return [("fail", f"{type(e).__name__}: {e}")]
    doc_path = root / "outfits" / name / "outfit.json"
    if not doc_path.is_file():
        return [("fail", "not rendered yet: run pixme outfit")]
    doc = json.loads(doc_path.read_text())
    shown, hidden = plan(m, o)
    if doc.get("version") != FORMAT or sorted(doc.get("actions", {})) != sorted(shown):
        return [("fail", "the outfit changed: run pixme outfit")]
    stale = []
    for n in shown:
        want = _dressed(root, m, w, n)
        have = doc["actions"][n]["frames"]
        if len(have) != len(want) or any(ms != hm or Frame.open(root / hf) != f for (f, ms), (hf, hm) in zip(want, have, strict=False)):
            stale.append(n)
    if stale:
        return [("fail", f"frames are stale for {', '.join(stale[:5])}: run pixme outfit")]
    return [("pass", f"{len(shown)} actions dressed, {len(hidden)} not shown")]
