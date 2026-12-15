"""Outfits: dress every action of a sprite without redrawing it.

An outfit is ``outfits/<name>.py`` in the sprite folder with one function, ``build(s)``, that returns an
:class:`pixme.sdk.Outfit`: a hat (or any head piece) drawn on the base, clothes drawn on the base, and a few facts
about the sprite's colours. ``pixme outfit`` applies it to every frame of every action, using the frame's anchors
(sprite.json), and writes ``outfits/<name>/frames/`` and ``outfits/<name>/outfit.json``. The same frames and the same
outfit always give the same pixels.

How a frame is dressed:
- The head piece moves with the head's anchor (the pompom-like ``swing`` variants follow the head's motion). Anything
  in front of the head where it goes (a hand, an effect) stays in front: a pixel counts as in front when it is not
  what the moved head would show there and is not a hair colour. Hair that lags a frame and would poke out above the
  head piece is hidden under it.
- The clothes replace the base's body wherever the frame still shows it (moved with the body's anchor). Where a frame
  shows the body tinted (``tinted`` colours, such as a screen's glow), the clothes get the same tint. Anything else
  there (a hand, a laptop) stays. The clothes are not drawn over skin within 2 px of something in front of the body.
- Areas of the old clothes' colours (``recolor`` keys) that reach the body but are mostly not where the base's
  clothes are (a raised sleeve) are recoloured. A pixel of a ``props`` colour is a prop's: an old-clothes pixel
  touching one is the prop's edge, and a lone one inside a sleeve is a sleeve detail (recoloured if listed).
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from . import manifest as mf
from .anchors import part_rows, unflat
from .render import ActionError, _load, same_pixels
from .sdk import CLEAR, Frame, Outfit

FORMAT = 1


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


def _boxes(v):
    return v if v and isinstance(v[0], list | tuple) else [v]


class Dresser:
    """One outfit on one sprite: everything that does not change from frame to frame, worked out once."""

    def __init__(self, base: Frame, hints: dict, o: Outfit):
        if "head" not in hints or "neck" not in hints:
            raise ActionError("outfits need hints.head and hints.neck in sprite.json")
        self.o, self.b = o, base
        self.w, self.h = base.width, base.height
        self.skin = {tuple(c) for c in o.skin}
        heads = _boxes(hints["head"])
        self.in_head = {(x, y) for bx, by, bw, bh in heads for y in range(by, by + bh) for x in range(bx, bx + bw)}
        crown = int(hints.get("crown", 0))
        rows = part_rows(hints, self.h)
        head_end = rows["head"][1] if rows["head"] else self.h
        self.crown_rows, self.head_rows = Frame(self.w, self.h), Frame(self.w, self.h)
        for x, y in self.in_head:
            if 0 <= x < self.w and 0 <= y < self.h:
                (self.crown_rows if y < crown else self.head_rows)[x, y] = base[x, y]
        self.hair = {base[x, y] for x, y in self.in_head if 0 <= x < self.w and y < head_end and base[x, y][3]} - self.skin
        self.band_row = crown + 1  # above it, only the head piece: hair there would poke out of it
        self.body = {(x, y) for y in range(self.h) for x in range(self.w) if base[x, y][3] and (x, y) not in self.in_head}
        self.clothes = o.clothes
        self.clothes_at = set(self.body) | (
            {(x, y) for y in range(self.h) for x in range(self.w) if self.clothes[x, y][3]} if self.clothes else set()
        )
        self.neck_top = hints["neck"][1] + hints["neck"][3] - 2  # the body's top: a sleeve area reaches below it
        self.palette = base.colors()
        self.remove_at = {(x, y) for y in range(self.h) for x in range(self.w) if o.remove is not None and o.remove[x, y][3]}
        self.near_body = hints["neck"][1] - 2  # from here down, a change is something in front of the body

    # ---- the head piece ----
    def _put_hat(self, out: Frame, frame: Frame, head, crown, sway, behind) -> dict:
        hat = self.o.hat_for(sway).shift(*head)
        expected = Frame.stack(self.head_rows.shift(*head), self.crown_rows.shift(*crown))
        rigid = Frame.stack(self.crown_rows.shift(*head), self.head_rows.shift(*head))
        front = []
        for y in range(self.h):
            for x in range(self.w):
                if hat[x, y][3]:
                    f = frame[x, y]
                    if f[3] and f != expected[x, y] and f not in self.hair and f not in behind:
                        front.append((x, y))
        squash = -1 if self.o.hide_hair is None else self.o.hide_hair + head[1]
        for y in range(max(0, self.band_row + head[1], squash)):
            for x in range(self.w):
                if not hat[x, y][3] and frame[x, y] in self.hair and (y < squash or not rigid[x, y][3]):
                    out[x, y] = CLEAR  # hair under the head piece, or lagging hair that would poke out of it
        stacked = Frame.stack(out, hat)
        for q in front:
            stacked[q] = frame[q]
        out.paste(stacked)
        return {"in_front": len(front)}

    # ---- the clothes ----
    def _components(self, frame: Frame, colours, blocked):
        seen, comps = set(blocked), []
        for y in range(self.h):
            for x in range(self.w):
                if (x, y) in seen or frame[x, y] not in colours:
                    continue
                comp, stack = [], [(x, y)]
                seen.add((x, y))
                while stack:
                    q = stack.pop()
                    comp.append(q)
                    for r in ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)):
                        if 0 <= r[0] < self.w and 0 <= r[1] < self.h and r not in seen and frame[r] in colours:
                            seen.add(r)
                            stack.append(r)
                comps.append(comp)
        return comps

    def _put_clothes(self, out: Frame, frame: Frame, body) -> dict:
        o, b, w, h = self.o, self.b, self.w, self.h
        recolor, props = o.recolor, o.props
        old = {c for c in recolor if c not in props}  # the old clothes' own colours
        bx, by = body
        top = self.neck_top + by

        def base_at(x, y):
            p = (x - bx, min(h - 1, y - by))  # a body moved up repeats its bottom row
            return p if 0 <= p[0] < w and 0 <= p[1] < h else None

        near4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
        edge = {
            (x, y)
            for y in range(h)
            for x in range(w)
            if frame[x, y] in old and any(0 <= x + i < w and 0 <= y + j < h and frame[x + i, y + j] in props for i, j in near4)
        }

        def at_base(q):
            p = base_at(*q)
            return p is not None and frame[q] == b[p]

        # A sleeve: an area of old-clothes colours (outlines split areas) that reaches the body's rows but is mostly not
        # where the base's body shows it (a raised arm, an arm across the chest). Only its pixels that are not where the
        # base shows them count: so a prop drawn in the old colours on the chest, which joins the chest into one area,
        # never turns the whole top into a "sleeve"; the chest stays the body and gets the new clothes.
        moved = {(x, y) for y in range(h) for x in range(w) if frame[x, y] in old and not at_base((x, y))}
        sleeve = set()
        for comp in self._components(frame, old, edge):
            if not any(q[1] >= top for q in comp):
                continue
            here = [q for q in comp if q in moved]
            if len(here) <= 0.1 * len(comp):
                continue
            sleeve.update(here)
            # pixels in it that happen to match the base: a small patch is still the sleeve, a big one is the body
            rest, seen = {q for q in comp if q not in moved}, set()
            for q0 in rest:
                if q0 in seen:
                    continue
                patch, stack = [], [q0]
                seen.add(q0)
                while stack:
                    q = stack.pop()
                    patch.append(q)
                    for r in ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)):
                        if r in rest and r not in seen:
                            seen.add(r)
                            stack.append(r)
                if len(patch) < 12:
                    sleeve.update(patch)
        for q in sleeve:
            out[q] = o.sleeve(frame[q], *q)
        for y in range(h):  # a sleeve's lone detail pixels of a prop colour
            for x in range(w):
                c = frame[x, y]
                if c in props:
                    near = [(x + i, y + j) for i, j in near4]
                    inside = sum(q in sleeve for q in near) >= 2
                    lone = sum(0 <= q[0] < w and 0 <= q[1] < h and frame[q] in props for q in near) <= 1
                    if inside and lone and c in recolor:
                        out[x, y] = o.sleeve(c, x, y)
                        sleeve.add((x, y))
        if self.clothes is None:
            return {"sleeve_px": len(sleeve)}

        differ, changed = set(), set()
        for y in range(h):
            for x in range(w):
                p = base_at(x, y)
                if p and p[1] >= self.near_body and (frame[x, y] != b[p] or (x, y) in sleeve):
                    differ.add((x, y))
                    changed.update((x + i, y + j) for i in range(-2, 3) for j in range(-2, 3))

        def inside_prop(x, y):  # a prop's pixel that happens to have the base's colour: most neighbours differ.
            # An old-clothes pixel that touches no prop colour is the clothes showing between things in front.
            if frame[x, y] in old and (x, y) not in edge:
                return False
            return sum((x + i, y + j) in differ for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j) >= 6

        g = self.clothes
        for y in range(h):
            for x in range(w):
                p = base_at(x, y)
                if not p or p not in self.clothes_at or (x, y) in sleeve:
                    continue
                f, b0, gc = frame[x, y], b[p], g[p]
                if f == b0:
                    if f in old and self._in_sleeve(frame, (x, y), sleeve, old):
                        out[x, y] = o.sleeve(f, x, y)  # an old-clothes pixel surrounded by a sleeve: part of the sleeve
                    elif p in self.remove_at and not inside_prop(x, y):
                        out[x, y] = CLEAR  # the old clothes' shape that the new ones do not have
                    elif gc[3] and not (b0 in self.skin and gc != b0 and (x, y) in changed) and not inside_prop(x, y):
                        out[x, y] = gc
                elif f in old and p[1] <= self.neck_top + 2 and (g2 := self._lifted(f, p)) is not None:
                    if g2[3]:
                        out[x, y] = g2  # a head moved up: the action filled the gap under the chin from the body below
                elif b0[3] and gc[3] and (f in o.tinted if o.tinted != "auto" else self._auto_tint(f, b0)):
                    out[x, y] = tuple(max(0, min(255, gc[i] + f[i] - b0[i])) for i in range(3)) + (255,)
        return {"sleeve_px": len(sleeve), "left": self._left(out, frame, sleeve, base_at, old, edge), "holes": self._holes(out, frame)}

    def _holes(self, out: Frame, frame: Frame) -> list:
        """Pixels the outfit made clear between opaque ones (left and right, or above and below): a gap that shows the
        background through the sprite, such as a neck cut off from the jaw by ``remove``."""

        def solid(x, y):
            return 0 <= x < self.w and 0 <= y < self.h and out[x, y][3] > 0

        return [
            (x, y)
            for y in range(self.h)
            for x in range(self.w)
            if frame[x, y][3] and not out[x, y][3] and (solid(x - 1, y) and solid(x + 1, y) or solid(x, y - 1) and solid(x, y + 1))
        ]

    def _lifted(self, f, p):
        """The clothes for a gap under the chin that the action filled with the body one or two rows below, or None."""
        for k in (1, 2):
            q = (p[0], p[1] + k)
            if q[1] < self.h and self.b[q] == f and q in self.clothes_at:
                return self.clothes[q]
        return None

    def _left(self, out: Frame, frame: Frame, sleeve, base_at, old, edge) -> list:
        """Where old-clothes pixels the dressing missed are: where the frame shows the base and the new clothes have a
        pixel (moved with the body), or right next to a sleeve. A prop's edge, and a prop drawn in the old colours
        elsewhere, do not count."""
        left = []
        for y in range(self.h):
            for x in range(self.w):
                if out[x, y] not in old or (x, y) in edge:
                    continue
                p = base_at(x, y)
                on_body = p is not None and self.clothes is not None and self.clothes[p][3] and frame[x, y] == self.b[p]
                if on_body or any((x + i, y + j) in sleeve for i in (-1, 0, 1) for j in (-1, 0, 1)):
                    left.append((x, y))
        return left

    def _in_sleeve(self, frame: Frame, q, sleeve, old) -> bool:
        """An old-clothes pixel that matches the base but sits in a sleeve: next to the sleeve, and with at most two
        neighbours of the old clothes that are not the sleeve (the body it would belong to otherwise)."""
        near = [(q[0] + i, q[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
        inside = [r for r in near if 0 <= r[0] < self.w and 0 <= r[1] < self.h]
        in_sleeve = sum(r in sleeve for r in inside)
        body = sum(r not in sleeve and frame[r] in old for r in inside)
        return in_sleeve >= 2 and body <= 2

    def _auto_tint(self, f, b0) -> bool:
        """A colour the base does not have, close to the base's colour there: the body seen through a tint."""
        return f not in self.palette and f not in self.o.props and max(abs(f[i] - b0[i]) for i in range(3)) <= 40

    def dress(self, frame: Frame, a: dict, prev: dict, action: str) -> tuple[Frame, dict]:
        """(the dressed frame, notes). ``a`` and ``prev``: this and the previous frame's anchors."""
        out, notes = frame.copy(), {}
        if a["body"] is not None:
            notes.update(self._put_clothes(out, frame, a["body"]))
        head = a["head"] or a["crown"]
        if head is not None and self.o.hat is not None:
            crown = a["crown"] or head
            ph = prev["head"] or prev["crown"] or head
            sway = max(-2, min(2, 2 * (ph[0] - head[0]) + (ph[1] - head[1])))  # the swing lags the move
            notes.update(self._put_hat(out, frame, head, crown, sway, self.o.behind_hat.get(action, set())))
        return out, notes


def dress_action(root: Path, entry: dict, d: Dresser, action: str, notes: list | None = None) -> list[tuple[Frame, int]]:
    """Every frame of one action, dressed, with its ms. ``notes`` collects each frame's notes."""
    anchors = [unflat(v) for v in entry["anchors"]]
    frames = [(Frame.open(root / f), ms) for f, ms in entry["frames"]]
    prev = anchors[-1] if entry["loop"] else anchors[0]
    out = []
    for (f, ms), a in zip(frames, anchors, strict=True):
        dressed, note = d.dress(f, a, prev, action)
        out.append((dressed, ms))
        if notes is not None:
            notes.append(note)
        prev = a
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


def render_outfit(root: Path, name: str) -> str:
    """Write outfits/<name>/frames/<action>/NN.png and outfits/<name>/outfit.json. Returns a line to print."""
    m = mf.load(root / "sprite.json")
    missing = [n for n, a in m["actions"].items() if "anchors" not in a]
    if missing:
        raise ActionError(f"no anchors for {', '.join(missing[:5])}: run pixme render (and give sprite.json hints.head and hints.neck)")
    o = build_outfit(root, m, name)
    d = Dresser(Frame.open(root / m["base"]), m.get("hints", {}), o)
    shown, hidden = plan(m, o)
    out = root / "outfits" / name
    entries, left, holes = {}, {}, {}
    for n in shown:
        a = m["actions"][n]
        notes = []
        frames = [(Frame.open(root / f), ms) for f, ms in a["frames"]] if a.get("outfits") else dress_action(root, a, d, n, notes)
        left[n] = [(f, x.get("left", [])) for (f, _), x in zip(a["frames"], notes, strict=False)]
        holes[n] = [(f, x.get("holes", [])) for (f, _), x in zip(a["frames"], notes, strict=False)]
        folder = out / "frames" / n
        folder.mkdir(parents=True, exist_ok=True)
        files, order = [], []
        for f, ms in frames:
            if f not in files:
                files.append(f)
            order.append([f"outfits/{name}/frames/{n}/{files.index(f):02d}.png", ms])
        keep = {f"{i:02d}.png" for i in range(len(files))}
        for p in folder.glob("*.png"):
            if p.name not in keep:
                p.unlink()
        for i, f in enumerate(files):
            data = f.png()
            path = folder / f"{i:02d}.png"
            if not same_pixels(path, data):
                path.write_bytes(data)
        entries[n] = {"loop": a["loop"], "frames": order, **({"notes": a["notes"]} if a.get("notes") else {})}
    for p in (out / "frames").glob("*"):
        if p.name not in entries:
            shutil.rmtree(p)
    doc = {"version": FORMAT, "name": name, "notes": o.notes, "actions": entries, "left_out": dict(sorted(hidden.items()))}
    (out / "outfit.json").write_text(mf.dumps(doc))
    left, holes = leftover_report(left), leftover_report(holes)
    line = f"{name}: {len(entries)} actions dressed, {len(hidden)} not shown -> outfits/{name}/"
    if holes:
        line += f"\nnote: holes the outfit made, where the background shows through (x,y as in the frame):{holes}"
    return line + (f"\nnote: old clothes' colours left (look at these; x,y as in the frame):{left}" if left else "")


def check_outfit(root: Path, name: str) -> list[tuple[str, str]]:
    """[(status, message)] for one outfit: it builds, and its frames on disk are what dressing gives now."""
    m = mf.load(root / "sprite.json")
    try:
        o = build_outfit(root, m, name)
        d = Dresser(Frame.open(root / m["base"]), m.get("hints", {}), o)
    except Exception as e:
        return [("fail", f"{type(e).__name__}: {e}")]
    doc_path = root / "outfits" / name / "outfit.json"
    if not doc_path.is_file():
        return [("fail", "not rendered yet: run pixme outfit")]
    doc = json.loads(doc_path.read_text())
    shown, hidden = plan(m, o)
    if sorted(doc.get("actions", {})) != sorted(shown):
        return [("fail", "the outfit's actions changed: run pixme outfit")]
    stale, left, holes = [], {}, {}
    for n in shown:
        a = m["actions"][n]
        if "anchors" not in a:
            return [("fail", f"{n} has no anchors: run pixme render")]
        notes = []
        want = [(Frame.open(root / f), ms) for f, ms in a["frames"]] if a.get("outfits") else dress_action(root, a, d, n, notes)
        left[n] = [(f, x.get("left", [])) for (f, _), x in zip(a["frames"], notes, strict=False)]
        holes[n] = [(f, x.get("holes", [])) for (f, _), x in zip(a["frames"], notes, strict=False)]
        have = doc["actions"][n]["frames"]
        if len(have) != len(want) or any(ms != hm or Frame.open(root / hf) != f for (f, ms), (hf, hm) in zip(want, have, strict=False)):
            stale.append(n)
    if stale:
        return [("fail", f"frames are stale for {', '.join(stale[:5])}: run pixme outfit")]
    out = [("pass", f"{len(shown)} actions dressed, {len(hidden)} not shown")]
    left, holes = leftover_report(left), leftover_report(holes)
    if holes:
        out.append(("note", "holes the outfit made, where the background shows through (x,y as in the frame):" + holes))
    if left:
        out.append(("note", "old clothes' colours left (look at these; x,y as in the frame):" + left))
    return out


def leftover_report(left: dict) -> str:
    """One line per action with pixels to look at (missed old clothes, holes): in how many frames, where the most are."""
    rows = []
    for n, frames in left.items():
        hit = [(f, q) for f, q in dict(frames).items() if q]
        if hit:
            f, q = max(hit, key=lambda t: len(t[1]))
            where = " ".join(f"{x},{y}" for x, y in q[:6]) + (" ..." if len(q) > 6 else "")
            rows.append(f"\n  {n}: {len(hit)} frame(s); most in {f}: {len(q)} px at {where}")
    return "".join(rows)
