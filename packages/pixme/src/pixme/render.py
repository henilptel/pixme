"""Run actions/<name>.py against the base and write frames/<name>/NN.png plus the manifest entry.

ponytail: an action file is the project's own code and runs in this process with full Python
rights. The import check (check.check_imports) runs first and refuses files that reach for
anything outside pixme.sdk and a few pure stdlib modules, but it is a lint, not a sandbox.
Run pixme only on sprite folders you trust; a subprocess sandbox comes if that ever changes.
"""

from __future__ import annotations

import shutil
import types
from pathlib import Path

from . import manifest as mf
from .sdk import Action, Frame, Sprite, rgba


class ActionError(Exception):
    """An action could not be built (bad source, an exception in build(), a bad return value)."""


def action_names(root: Path) -> list[str]:
    return sorted(p.stem for p in (root / "actions").glob("*.py") if not p.name.startswith("_"))


def sprite_for(root: Path, m: dict, name: str) -> Sprite:
    base = Frame.open(root / m["base"])
    if [base.width, base.height] != m["size"]:
        raise ActionError(f"{m['base']} is {base.width}x{base.height}, sprite.json says {m['size']}")
    palette = sorted(base.colors()) if m["palette"] == "auto" else [rgba(c) for c in m["palette"]]
    return Sprite(base, palette, [rgba(c) for c in m.get("accents", [])], m.get("hints", {}), action=name)


def build(root: Path, m: dict, name: str) -> Action:
    """Run actions/<name>.py fresh (no module cache) and call its build(s)."""
    from .check import check_imports  # the static check always runs before the code does

    path = root / "actions" / f"{name}.py"
    problems = check_imports(path)
    if problems:
        raise ActionError(f"{path.name}: " + "; ".join(problems))
    # compiled from source every time: no __pycache__, and an edit is never hidden by a stale .pyc
    mod = types.ModuleType(f"pixme_action_{name}")
    mod.__file__ = str(path)
    exec(compile(path.read_text(), str(path), "exec"), mod.__dict__)
    if not callable(getattr(mod, "build", None)):
        raise ActionError(f"{path.name} has no build(s) function")
    a = mod.build(sprite_for(root, m, name))
    if not isinstance(a, Action):
        raise ActionError(f"{path.name}: build(s) must return an Action, got {type(a).__name__}")
    if a.name != name:
        raise ActionError(f"{path.name}: the Action is named {a.name!r}; it must match the file name {name!r}")
    if not a.frames:
        raise ActionError(f"{path.name}: the Action has no frames")
    return a


def encode(a: Action) -> tuple[list[bytes], list[tuple[int, int]]]:
    """(unique PNGs in order of first use, [(png index, ms) per frame]). Identical frames share one PNG."""
    pngs: list[bytes] = []
    seen: dict[Frame, int] = {}
    order = []
    for frame, ms in a.frames:
        if frame not in seen:
            seen[frame] = len(pngs)
            pngs.append(frame.png())
        order.append((seen[frame], ms))
    return pngs, order


def write(root: Path, m: dict, a: Action) -> dict:
    """Write frames/<name>/NN.png (replacing the old ones) and return the manifest entry."""
    pngs, order = encode(a)
    out = root / "frames" / a.name
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    for i, data in enumerate(pngs):
        (out / f"{i:02d}.png").write_bytes(data)
    entry = {"loop": a.loop, "frames": [[f"frames/{a.name}/{i:02d}.png", ms] for i, ms in order]}
    if a.notes:
        entry["notes"] = a.notes
    return entry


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
    built = [build(root, m, n) for n in todo]  # build all first: one bad action writes nothing
    for a in built:
        m["actions"][a.name] = write(root, m, a)
    if not names:
        for gone in set(m["actions"]) - set(available):
            del m["actions"][gone]
            shutil.rmtree(root / "frames" / gone, ignore_errors=True)
    m["actions"] = dict(sorted(m["actions"].items()))
    mf.save(root / "sprite.json", m)
    return todo
