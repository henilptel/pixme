"""Run actions/<name>.py against the base and write frames/<name>/NN.png plus the manifest entry.

ponytail: an action file is the project's own code and runs in this process with full Python
rights. The import check (check.check_imports) runs first and refuses files that reach for
anything outside pixme.sdk and a few pure stdlib modules, but it is a lint, not a sandbox.
Run pixme only on sprite folders you trust; a subprocess sandbox comes if that ever changes.
"""

from __future__ import annotations

import builtins
import io
import re
import shutil
import types
from pathlib import Path

from . import manifest as mf
from .anchors import Matcher, flat, unflat
from .maps import BASE_PARTS, base_frame, map_png
from .sdk import Action, Frame, Sprite, rgba

# A shared helper, actions/_name.py, imported as `from _name import ...`. Never a dunder like __future__.
HELPER = re.compile(r"^_[a-z0-9][a-z0-9_]*$")


class ActionError(Exception):
    """An action could not be built (bad source, an exception in build(), a bad return value)."""


def action_names(root: Path) -> list[str]:
    return sorted(p.stem for p in (root / "actions").glob("*.py") if not p.name.startswith("_"))


def sprite_for(root: Path, m: dict, name: str, poses=None) -> Sprite:
    base = base_frame(root, m["base"])
    if [base.width, base.height] != m["size"]:
        raise ActionError(f"{m['base']} is {base.width}x{base.height}, sprite.json says {m['size']}")
    palette = sorted(base.colors()) if m["palette"] == "auto" else [rgba(c) for c in m["palette"]]
    return Sprite(base, palette, [rgba(c) for c in m.get("accents", [])], m.get("hints", {}), action=name, poses=poses)


def _load(path: Path, name: str, helpers: dict) -> types.ModuleType:
    """Run one source file as a fresh module. Its imports of actions/_*.py helpers load those files the same way
    (once per build, shared through ``helpers``); every other import goes to Python as usual.

    Compiled from source every time: no __pycache__, nothing in sys.modules, and an edit is never hidden by a
    stale .pyc. check_imports has already linted this file and every helper it reaches.
    """

    def importer(mod, globals=None, locals=None, fromlist=(), level=0):
        if level == 0 and HELPER.match(mod):
            if mod not in helpers:
                _load(path.parent / f"{mod}.py", mod, helpers)
            return helpers[mod]
        return builtins.__import__(mod, globals, locals, fromlist, level)

    module = types.ModuleType(name)
    module.__file__ = str(path)
    module.__builtins__ = {**builtins.__dict__, "__import__": importer}
    helpers[name] = module  # before it runs, so two helpers that import each other do not loop
    exec(compile(path.read_text(), str(path), "exec"), module.__dict__)
    return module


def build(root: Path, m: dict, name: str, _ctx: dict | None = None) -> Action:
    """Run actions/<name>.py fresh (no module cache) and call its build(s). An action that borrows another's poses
    (s.pose) gets that one built in the same way, once per build; a loop of borrowing is an error."""

    ctx = _ctx if _ctx is not None else {"built": {}, "stack": []}
    if name in ctx["built"]:
        return ctx["built"][name]
    if name in ctx["stack"]:
        raise ActionError(f"actions borrow poses from each other in a loop: {' -> '.join([*ctx['stack'], name])}")
    if name not in action_names(root):
        raise ActionError(f"no actions/{name}.py to borrow a pose from")
    ctx["stack"].append(name)
    try:
        a = _build(root, m, name, ctx)
    finally:
        ctx["stack"].pop()
    ctx["built"][name] = a
    return a


def _build(root: Path, m: dict, name: str, ctx: dict) -> Action:
    from .check import check_imports

    path = root / "actions" / f"{name}.py"
    problems = check_imports(path)
    if problems:
        raise ActionError(f"{path.name}: " + "; ".join(problems))
    mod = _load(path, f"pixme_action_{name}", {})
    if not callable(getattr(mod, "build", None)):
        raise ActionError(f"{path.name} has no build(s) function")
    a = mod.build(sprite_for(root, m, name, poses=lambda other: build(root, m, other, ctx)))
    if not isinstance(a, Action):
        raise ActionError(f"{path.name}: build(s) must return an Action, got {type(a).__name__}")
    if a.name != name:
        raise ActionError(f"{path.name}: the Action is named {a.name!r}; it must match the file name {name!r}")
    if not a.frames:
        raise ActionError(f"{path.name}: the Action has no frames")
    if a.after and (a.loop or a.after == name):
        raise ActionError(f"{path.name}: after= names another action, and only a one-shot may use it")
    return a


def encode(a: Action) -> tuple[list[bytes], list[tuple[int, int]], list[Frame]]:
    """(unique PNGs in order of first use, [(png index, ms) per frame], the unique frames). Frames with the same
    pixels and the same parts share one PNG."""
    pngs: list[bytes] = []
    uniq: list[Frame] = []
    seen: dict[tuple[bytes, bytes], int] = {}
    order = []
    for frame, ms in a.frames:
        key = (bytes(frame._px), bytes(frame._tag))
        if key not in seen:
            seen[key] = len(pngs)
            pngs.append(frame.png())
            uniq.append(frame)
        order.append((seen[key], ms))
    return pngs, order, uniq


def same_pixels(path: Path, png: bytes) -> bool:
    """True when the PNG file holds the same pixels. PNG bytes differ between zlib builds, so never compare bytes."""
    return path.is_file() and Frame.open(path) == Frame.open(io.BytesIO(png))


def write(root: Path, m: dict, a: Action, matcher: Matcher | None = None) -> dict:
    """Write frames/<name>/NN.png and return the manifest entry. A file whose pixels did not change is kept as it is.

    The entry's anchors: the ones the action gave, and for the other frames the matcher's (kept from the last render
    when the frames did not change, so a re-render costs nothing and never moves one)."""
    pngs, order, uniq = encode(a)
    out = root / "frames" / a.name
    out.mkdir(parents=True, exist_ok=True)
    maps = (root / BASE_PARTS).is_file()  # a sprite with parts: every frame gets its map beside it
    keep = {f"{i:02d}.png" for i in range(len(pngs))} | ({f"{i:02d}.map.png" for i in range(len(pngs))} if maps else set())
    for old in out.glob("*.png"):
        if old.name not in keep:
            old.unlink()
    changed = False
    for i, data in enumerate(pngs):
        path = out / f"{i:02d}.png"
        if not same_pixels(path, data):
            path.write_bytes(data)
            changed = True
        if maps:
            mp = out / f"{i:02d}.map.png"
            data = map_png(uniq[i])
            if not same_pixels(mp, data):
                mp.write_bytes(data)
    entry = {"loop": a.loop, "frames": [[f"frames/{a.name}/{i:02d}.png", ms] for i, ms in order]}
    if a.notes:
        entry["notes"] = a.notes
    if a.after:
        entry["after"] = a.after
    if a.outfits:
        entry["outfits"] = list(a.outfits)
    if matcher is not None:
        old = m["actions"].get(a.name, {})
        entry["anchors"] = frame_anchors(a, pngs, order, matcher, None if changed or old.get("frames") != entry["frames"] else old)
    return entry


def frame_anchors(a: Action, pngs: list[bytes], order: list, matcher: Matcher, old: dict | None = None) -> list[list]:
    """[[head dx, dy, crown dx, dy, body dx, dy], ...] per frame: given by the action, else found by the matcher."""
    given = [None if v is None else {"head": v[0], "crown": v[1], "body": v[2]} for v in a.anchors]
    if old and old.get("anchors") and len(old["anchors"]) == len(given):
        kept = [unflat(v) for v in old["anchors"]]
        if all(g is None or g == k for g, k in zip(given, kept, strict=True)):
            return [list(v) for v in old["anchors"]]
    if all(g is not None for g in given):
        return [flat(g) for g in given]
    found, cache = [], {}
    for g, (i, _) in zip(given, order, strict=True):
        if g is None and i not in cache:
            cache[i] = matcher.frame(pngs[i])
        found.append(g if g is not None else cache[i])
    return [flat(v) for v in matcher.settle(found)]


def matcher_for(root: Path, m: dict) -> Matcher | None:
    """A matcher for this sprite, or None when its hints do not name a head and a neck (no anchors then)."""
    hints = m.get("hints", {})
    if "head" not in hints or "neck" not in hints:
        return None
    from PIL import Image

    return Matcher(Image.open(root / m["base"]), hints)


def render(root: Path, names: list[str] | None = None) -> list[str]:
    """Render the named actions (default: all) and update sprite.json. Returns the names rendered.

    Rendering every action also drops manifest entries and frame folders whose source is gone.
    """
    m = mf.load(root / "sprite.json")
    available = action_names(root)
    for n in names or []:
        if n not in available:
            raise ActionError(f"no actions/{n}.py")
    todo = names or available
    ctx = {"built": {}, "stack": []}
    built = [build(root, m, n, ctx) for n in todo]  # build all first: one bad action writes nothing
    matcher = matcher_for(root, m)
    for a in built:
        m["actions"][a.name] = write(root, m, a, matcher)
    if not names:
        for gone in set(m["actions"]) - set(available):
            del m["actions"][gone]
            shutil.rmtree(root / "frames" / gone, ignore_errors=True)
    m["actions"] = dict(sorted(m["actions"].items()))
    mf.save(root / "sprite.json", m)
    return todo
