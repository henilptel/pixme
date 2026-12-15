"""sprite.json v1: load, validate (stdlib only), save. The JSON Schema in schema/sprite.schema.json says the same."""

from __future__ import annotations

import json
import re
from pathlib import Path

VERSION = 1
HEX = re.compile(r"^#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$")
TOP_KEYS = {"$schema", "version", "size", "base", "palette", "accents", "hints", "actions"}
ACTION_KEYS = {"loop", "frames", "notes", "after", "anchors", "outfits"}
NAME = re.compile(r"^[a-z0-9][a-z0-9_-]*$")


def new(width: int, height: int, base: str = "base.png") -> dict:
    return {"version": VERSION, "size": [width, height], "base": base, "palette": "auto", "accents": [], "actions": {}}


def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _is_box(v) -> bool:
    return isinstance(v, list) and len(v) == 4 and all(_is_int(n) for n in v) and v[2] > 0 and v[3] > 0


def validate(m) -> list[str]:
    """Every problem with the manifest, as readable messages. An empty list means it is valid."""
    if not isinstance(m, dict):
        return ["the manifest must be a JSON object"]
    errs = [f"unknown key {k!r}" for k in sorted(set(m) - TOP_KEYS)]
    errs += [f"missing key {k!r}" for k in ("version", "size", "base", "palette", "actions") if k not in m]
    if "version" in m and m["version"] != VERSION:
        errs.append(f"version must be {VERSION}, got {m['version']!r}")
    size = m.get("size")
    if "size" in m and not (isinstance(size, list) and len(size) == 2 and all(_is_int(n) and n > 0 for n in size)):
        errs.append("size must be [width, height], two positive integers")
    if "base" in m and not (isinstance(m["base"], str) and m["base"]):
        errs.append("base must be a file name")
    pal = m.get("palette")
    if "palette" in m and pal != "auto" and not (isinstance(pal, list) and all(isinstance(c, str) and HEX.match(c) for c in pal)):
        errs.append('palette must be "auto" or a list of "#RRGGBB" colours')
    acc = m.get("accents", [])
    if not (isinstance(acc, list) and all(isinstance(c, str) and HEX.match(c) for c in acc)):
        errs.append('accents must be a list of "#RRGGBB" colours')
    hints = m.get("hints", {})
    if not isinstance(hints, dict):
        errs.append("hints must be an object")
    else:
        for k, v in hints.items():
            if k == "visible" and not _is_box(v):
                errs.append("hints.visible must be a box [x, y, w, h]")
            if k in ("eyes", "mouth") and not (isinstance(v, list) and all(_is_box(b) for b in v)):
                errs.append(f"hints.{k} must be a list of boxes [x, y, w, h]")
            if k == "crown" and not (_is_int(v) and v >= 0):
                errs.append("hints.crown must be a row number: the head's rows above it are the hair that lands late")
            if k == "body" and not _is_box(v):
                errs.append("hints.body must be a box [x, y, w, h]")
    actions = m.get("actions", {})
    if not isinstance(actions, dict):
        return errs + ["actions must be an object"]
    for name, a in actions.items():
        where = f"actions.{name}"
        if not NAME.match(name):
            errs.append(f"{where}: names use a-z, 0-9, '-' and '_'")
        if not isinstance(a, dict):
            errs.append(f"{where} must be an object")
            continue
        errs += [f"{where}: unknown key {k!r}" for k in sorted(set(a) - ACTION_KEYS)]
        if not isinstance(a.get("loop"), bool):
            errs.append(f"{where}.loop must be true or false")
        if "notes" in a and not isinstance(a["notes"], str):
            errs.append(f"{where}.notes must be a string")
        if "after" in a and not (isinstance(a["after"], str) and NAME.match(a["after"]) and a["loop"] is False):
            errs.append(f"{where}.after must be the name of another action, on a one-shot")
        if "outfits" in a and not (isinstance(a["outfits"], list) and all(isinstance(o, str) and NAME.match(o) for o in a["outfits"])):
            errs.append(f"{where}.outfits must be a list of outfit names")
        frames = a.get("frames")
        if not (isinstance(frames, list) and frames):
            errs.append(f"{where}.frames must be a non-empty list")
            continue
        anchors = a.get("anchors")
        if anchors is not None and not (
            isinstance(anchors, list)
            and len(anchors) == len(frames)
            and all(isinstance(v, list) and len(v) == 6 and all(n is None or _is_int(n) for n in v) for v in anchors)
        ):
            errs.append(f"{where}.anchors must have one [head dx, dy, crown dx, dy, body dx, dy] per frame")
        for i, fr in enumerate(frames):
            if not (isinstance(fr, list) and len(fr) == 2 and isinstance(fr[0], str) and _is_int(fr[1]) and fr[1] > 0):
                errs.append(f"{where}.frames[{i}] must be [file, ms] with ms a positive integer")
    return errs


def load(path) -> dict:
    """Read and validate sprite.json; raises ValueError listing every problem."""
    m = json.loads(Path(path).read_text())
    errs = validate(m)
    if errs:
        raise ValueError(f"{path} is not a valid sprite.json:\n  " + "\n  ".join(errs))
    return m


def dumps(m: dict) -> str:
    """JSON with two-space indent and each [file, ms] pair on one line."""
    s = json.dumps(m, indent=2)
    s = re.sub(r"\[\s+(\"[^\"]*\"),\s+(\d+)\s+\]", r"[\1, \2]", s)  # frames
    s = re.sub(r"\[\s+(-?\d+),\s+(-?\d+)\s+\]", r"[\1, \2]", s)  # size
    s = re.sub(r"\[\s+(-?\d+),\s+(-?\d+),\s+(-?\d+),\s+(-?\d+)\s+\]", r"[\1, \2, \3, \4]", s)  # boxes
    six = r"\[\s+" + r",\s+".join([r"(-?\d+|null)"] * 6) + r"\s+\]"
    s = re.sub(six, lambda mt: "[" + ", ".join(mt.groups()) + "]", s)  # anchors: one frame per line
    return s + "\n"


def save(path, m: dict) -> None:
    errs = validate(m)
    if errs:
        raise ValueError("refusing to write an invalid sprite.json:\n  " + "\n  ".join(errs))
    Path(path).write_text(dumps(m))
