"""The machine checks every action must pass (repo plan, section 4)."""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path

from . import manifest as mf
from .render import ActionError, action_names, build, encode, sprite_for
from .sdk import CLEAR, Frame, OutsideCanvas, hexstr

MIN_MS, MAX_MS = 40, 10_000
# Pure, deterministic stdlib modules an action may import besides pixme.sdk. No random (use s.random()).
ALLOWED_IMPORTS = {"pixme.sdk", "math", "itertools", "functools", "collections", "dataclasses", "enum", "typing", "operator", "__future__"}
# Builtins that reach files, dynamic code or arbitrary attributes. With the dunder rule this is a lint, not a sandbox.
FORBIDDEN_NAMES = set("__import__ open exec eval compile globals locals vars breakpoint input getattr setattr delattr".split())


@dataclass
class Result:
    action: str
    check: str
    status: str  # "pass", "fail" or "note"
    message: str


def check_imports(path: Path) -> list[str]:
    """Static (ast) check: imports only from ALLOWED_IMPORTS, no dynamic-code builtins, no dunder attributes."""
    try:
        tree = ast.parse(Path(path).read_text(), filename=str(path))
    except SyntaxError as e:
        return [f"syntax error on line {e.lineno}: {e.msg}"]
    problems = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            mod = "." * node.level + (node.module or "")
            mods = [f"{mod}.{a.name}" for a in node.names] if mod == "pixme" else [mod]
        else:
            mods = []
            if isinstance(node, ast.Name) and node.id in FORBIDDEN_NAMES:
                problems.append(f"line {node.lineno}: {node.id}() is not allowed in an action")
            if isinstance(node, ast.Attribute) and node.attr.startswith("__"):
                problems.append(f"line {node.lineno}: dunder attribute {node.attr} is not allowed in an action")
        for mod in mods:
            if mod not in ALLOWED_IMPORTS:
                allowed = ", ".join(sorted(ALLOWED_IMPORTS - {"pixme.sdk"}))
                problems.append(f"line {node.lineno}: imports {mod}; actions may import only pixme.sdk and {allowed}")
    return problems


def _diff(a: Frame, b: Frame) -> list[tuple[int, int]]:
    return [(x, y) for y in range(a.height) for x in range(a.width) if a[x, y] != b[x, y]]


def check_action(root: Path, m: dict, name: str) -> list[Result]:
    def r(check, status, message):
        return Result(name, check, status, message)

    problems = check_imports(root / "actions" / f"{name}.py")
    if problems:
        return [r("imports", "fail", p) for p in problems]
    out = [r("imports", "pass", "only pixme.sdk and allowed stdlib")]
    try:
        a = build(root, m, name)
    except OutsideCanvas as e:
        return out + [r("canvas", "fail", str(e))]
    except ActionError as e:
        return out + [r("build", "fail", str(e))]
    except Exception as e:  # the action's own bug: report it, keep checking the others
        return out + [r("build", "fail", f"build(s) raised {type(e).__name__}: {e}")]

    s = sprite_for(root, m, name)
    base, frames = s.base, [f for f, _ in a.frames]

    bad_ms = [(i, ms) for i, (_, ms) in enumerate(a.frames) if not isinstance(ms, int) or not MIN_MS <= ms <= MAX_MS]
    out.append(
        r("timing", "fail", "; ".join(f"frame {i}: {ms!r} ms is outside {MIN_MS}..{MAX_MS}" for i, ms in bad_ms[:5]))
        if bad_ms
        else r("timing", "pass", f"{len(frames)} frames, {sum(ms for _, ms in a.frames)} ms")
    )

    wrong = [(i, f.width, f.height) for i, f in enumerate(frames) if (f.width, f.height) != (base.width, base.height)]
    if wrong:
        i, w, h = wrong[0]
        out.append(r("canvas", "fail", f"frame {i} is {w}x{h}; the base is {base.width}x{base.height}"))
        return out  # the pixel checks below assume one size
    vis = s.hints.get("visible")
    if vis:
        vx, vy, vw, vh = vis
        for i, f in enumerate(frames):
            stray = [
                (x, y)
                for y in range(f.height)
                for x in range(f.width)
                if f[x, y][3] and base[x, y] == CLEAR and not (vx <= x < vx + vw and vy <= y < vy + vh)
            ]
            if stray:
                out.append(
                    r("canvas", "fail", f"frame {i}: new pixel at {stray[0]} is outside the visible box {vis} ({len(stray)} such pixels)")
                )
                break
        else:
            out.append(r("canvas", "pass", f"inside the canvas and the visible box {vis}"))
    else:
        out.append(r("canvas", "pass", "inside the canvas"))

    allowed = set(s.palette) | set(s.accents)
    foreign = {}
    for i, f in enumerate(frames):
        for y in range(f.height):
            for x in range(f.width):
                c = f[x, y]
                if c[3] and c not in allowed and c not in foreign:
                    foreign[c] = (i, x, y)
    if foreign:
        msg = ", ".join(f"{hexstr(c)} (frame {i} at {x},{y})" for c, (i, x, y) in list(foreign.items())[:5])
        out.append(r("palette", "fail", f"{len(foreign)} colour(s) not in the palette or accents: {msg}"))
    else:
        out.append(r("palette", "pass", f"{len(allowed)} allowed colours"))

    if not a.loop:
        for which, f in (("first", frames[0]), ("last", frames[-1])):
            d = _diff(f, base)
            if d:
                out.append(r("ends", "fail", f"one-shot: the {which} frame is not the base ({len(d)} pixels differ, first at {d[0]})"))
        if not any(x.check == "ends" for x in out):
            out.append(r("ends", "pass", "starts and ends on the base"))
    elif len(frames) > 1:
        steps = [len(_diff(frames[i], frames[i + 1])) for i in range(len(frames) - 1)]
        seam = len(_diff(frames[-1], frames[0]))
        if seam == 0:
            hold = a.frames[-1][1] + a.frames[0][1]
            out.append(r("loop", "note", f"the last frame equals the first: only the timing joins (that pose holds {hold} ms at the seam)"))
        elif seam <= max(steps):
            out.append(r("loop", "pass", f"last -> first changes {seam} px (largest step inside: {max(steps)} px)"))
        else:
            out.append(
                r("loop", "fail", f"last -> first changes {seam} px, more than any step inside the loop ({max(steps)} px): it jumps")
            )

    first = encode(a)
    again = encode(build(root, m, name))
    out.append(
        r("determinism", "pass", "two renders give identical bytes")
        if first == again
        else r("determinism", "fail", "two renders differ: use s.random(), not time, dict order of sets or global state")
    )

    entry = m["actions"].get(name)
    if entry is None:
        out.append(r("built", "note", "not rendered yet (run pixme render)"))
    else:
        pngs, order = first
        expect = [[f"frames/{name}/{i:02d}.png", ms] for i, ms in order]
        disk_ok = (
            entry["frames"] == expect
            and entry["loop"] == a.loop
            and all(
                (root / f"frames/{name}/{i:02d}.png").is_file() and (root / f"frames/{name}/{i:02d}.png").read_bytes() == png
                for i, png in enumerate(pngs)
            )
        )
        out.append(
            r("built", "pass", "frames on disk match the source")
            if disk_ok
            else r("built", "fail", "frames on disk are stale: run pixme render")
        )
    return out


def check(root: Path, names: list[str] | None = None) -> list[Result]:
    m = mf.load(root / "sprite.json")
    available = action_names(root)
    results = []
    for n in names or available:
        if n not in available:
            results.append(Result(n, "source", "fail", f"no actions/{n}.py"))
        else:
            results += check_action(root, m, n)
    return results
