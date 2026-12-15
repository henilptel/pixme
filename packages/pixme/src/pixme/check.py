"""The machine checks every action must pass (repo plan, section 4)."""

from __future__ import annotations

import ast
import os
from dataclasses import dataclass
from pathlib import Path

from . import manifest as mf
from .maps import BASE_PARTS, map_png
from .render import HELPER, ActionError, action_names, build, encode, same_pixels, sprite_for
from .sdk import Frame, OutsideCanvas, hexstr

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


def helper_imports(tree: ast.AST) -> set[str]:
    """The shared helpers a file imports: ``_face`` for ``from _face import ...`` (actions/_face.py)."""
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            mods.add(node.module)
    return {m for m in mods if HELPER.match(m)}


def check_imports(path: Path) -> list[str]:
    """Static (ast) check: imports only from ALLOWED_IMPORTS and actions/_*.py helpers, no dynamic-code builtins,
    no dunder attributes. Every helper the file imports, directly or through another helper, is checked the same way."""
    path = Path(path)
    problems, todo, seen = [], [path], {path}
    while todo:
        p = todo.pop(0)
        where = "" if p == path else f"{p.name} "
        try:
            tree = ast.parse(p.read_text(), filename=str(p))
        except SyntaxError as e:
            problems.append(f"{where}syntax error on line {e.lineno}: {e.msg}")
            continue
        problems += [f"{where}{msg}" for msg in _lint(tree)]
        for mod in sorted(helper_imports(tree)):
            helper = path.parent / f"{mod}.py"
            if not helper.is_file():
                problems.append(f"{where}imports {mod}, but there is no actions/{mod}.py")
            elif helper not in seen:
                seen.add(helper)
                todo.append(helper)
    return problems


def _lint(tree: ast.AST) -> list[str]:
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
            if mod not in ALLOWED_IMPORTS and not HELPER.match(mod):
                allowed = ", ".join(sorted(ALLOWED_IMPORTS - {"pixme.sdk"}))
                problems.append(
                    f"line {node.lineno}: imports {mod}; may import only pixme.sdk, {allowed} and actions/_*.py helpers "
                    "(a frame must come out the same on every machine and run: no files, clocks or system calls)"
                )
    return problems


def _diff(a: Frame, b: Frame) -> list[tuple[int, int]]:
    return [(x, y) for y in range(a.height) for x in range(a.width) if a[x, y] != b[x, y]]


def check_action(root: Path, m: dict, name: str) -> list[Result]:
    def r(check, status, message):
        return Result(name, check, status, message)

    problems = check_imports(root / "actions" / f"{name}.py")
    if problems:
        return [r("imports", "fail", p) for p in problems]
    out = [r("imports", "pass", "only pixme.sdk, allowed stdlib and actions/_*.py helpers")]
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
        # Effect pixels (a colour the base does not have: accents, new colours) must stay inside the visible box.
        # Sprite colours may go anywhere, so a moved body or a hop is fine.
        vx, vy, vw, vh = vis
        sprite_colors = base.colors()
        for i, f in enumerate(frames):
            stray = [
                (x, y)
                for y in range(f.height)
                for x in range(f.width)
                if f[x, y][3] and f[x, y] not in sprite_colors and not (vx <= x < vx + vw and vy <= y < vy + vh)
            ]
            if stray:
                c = hexstr(f[stray[0]])
                msg = f"frame {i}: effect pixel {c} at {stray[0]} is outside the visible box {vis} ({len(stray)} such pixels)"
                out.append(r("canvas", "fail", msg))
                break
        else:
            out.append(r("canvas", "pass", f"inside the canvas; effects inside the visible box {vis}"))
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
        start, start_name = base, "the base"
        if a.after:  # starts from another action's pose: its last frame
            start_name = f"the last frame of {a.after}"
            try:
                start = build(root, m, a.after).frames[-1][0]
            except Exception as e:  # a missing file, or that action's own bug
                start = None
                out.append(r("ends", "fail", f"after={a.after!r}, but that action does not build: {type(e).__name__}: {e}"))
        for which, f, want, want_name in (("first", frames[0], start, start_name), ("last", frames[-1], base, "the base")):
            d = _diff(f, want) if want is not None else []
            if d:
                out.append(r("ends", "fail", f"one-shot: the {which} frame is not {want_name} ({len(d)} pixels differ, first at {d[0]})"))
        if not any(x.check == "ends" for x in out):
            out.append(r("ends", "pass", f"starts on {start_name} and ends on the base"))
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
        if first[:2] == again[:2] and [f._tag for f in first[2]] == [f._tag for f in again[2]]
        else r("determinism", "fail", "two renders differ: use s.random(), not time, dict order of sets or global state")
    )

    entry = m["actions"].get(name)
    if entry is None:
        out.append(r("built", "note", "not rendered yet (run pixme render)"))
    else:
        pngs, order, uniq = first
        expect = [[f"frames/{name}/{i:02d}.png", ms] for i, ms in order]
        maps = (root / BASE_PARTS).is_file()
        disk_ok = (
            entry["frames"] == expect
            and entry["loop"] == a.loop
            and all(same_pixels(root / f"frames/{name}/{i:02d}.png", png) for i, png in enumerate(pngs))
            and (not maps or all(same_pixels(root / f"frames/{name}/{i:02d}.map.png", map_png(f)) for i, f in enumerate(uniq)))
        )
        out.append(
            r("built", "pass", "frames on disk match the source")
            if disk_ok
            else r("built", "fail", "frames (or their parts maps) on disk are stale: run pixme render")
        )
        if disk_ok and (root / BASE_PARTS).is_file():
            out += _check_parts(r, root, s, entry, name)
    return out


def _check_parts(r, root: Path, s, entry, name: str) -> list[Result]:
    """Every frame's parts map tells the truth (pixme.partcheck)."""
    from .outfit import tagged
    from .partcheck import check_frame

    notes, fails = [], []
    for f in dict.fromkeys(f for f, _ in entry["frames"]):
        problems, said = check_frame(tagged(root, f), s.base)
        if problems:
            fails.append(f"{f}: " + "; ".join(problems))
        notes += [f"{f}: {n}" for n in said]
    if fails:
        tail = f" (and {len(fails) - 1} more frames)" if len(fails) > 1 else ""
        return [r("parts", "fail", fails[0] + tail)]
    more = [r("parts", "note", f"... and {len(notes) - 5} more notes: pixme sheet {name} --parts")] if len(notes) > 5 else []
    return [r("parts", "pass", "every pixel's part and source check out")] + [r("parts", "note", n) for n in notes[:5]] + more


def check_hints(base: Frame, hints: dict) -> list[Result]:
    """A NOTE when ``hints.head`` misses opaque pixels above the top of ``hints.neck``: a moved head leaves them behind."""
    if "head" not in hints or "neck" not in hints:
        return []
    boxes = hints["head"] if isinstance(hints["head"][0], list) else [hints["head"]]
    missed = [
        (x, y)
        for y in range(min(hints["neck"][1], base.height))
        for x in range(base.width)
        if base[x, y][3] and not any(bx <= x < bx + bw and by <= y < by + bh for bx, by, bw, bh in boxes)
    ]
    if not missed:
        return []
    msg = f"hints.head misses {len(missed)} opaque pixel(s) above the neck (row {hints['neck'][1]}), first at {missed[0]}"
    return [Result("sprite.json", "hints", "note", msg + ": they stay behind when the head moves")]


def check(root: Path, names: list[str] | None = None) -> list[Result]:
    m = mf.load(root / "sprite.json")
    available = action_names(root)
    results = check_hints(Frame.open(root / m["base"]), m.get("hints", {}))
    todo = names or available
    for n in todo:
        if n not in available:
            results.append(Result(n, "source", "fail", f"no actions/{n}.py"))
    todo = [n for n in todo if n in available]
    # actions are independent: check them side by side (not inside a test worker that is already one of many)
    if len(todo) > 1 and (os.cpu_count() or 1) > 1 and not os.environ.get("PYTEST_XDIST_WORKER"):
        from concurrent.futures import ProcessPoolExecutor

        with ProcessPoolExecutor() as pool:
            for got in pool.map(check_action, [root] * len(todo), [m] * len(todo), todo):
                results += got
    else:
        for n in todo:
            results += check_action(root, m, n)
    if not names:  # every outfit too, when every action is checked
        from .outfit import check_outfit, outfit_names

        for o in outfit_names(root):
            results += [Result(f"outfit {o}", "outfit", st, msg) for st, msg in check_outfit(root, o)]
    return results
