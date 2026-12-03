"""Picture -> native pixel grid: find the cell size, take one colour per cell, merge near colours,
clear the background from the edges, optionally raise the sprite."""

from __future__ import annotations

import cmath
import math
from collections import Counter
from statistics import median

from PIL import Image

from .sdk import Frame

RGB = tuple[int, int, int]


def _dist(a: RGB, b: RGB) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])


def _edge_profiles(im: Image.Image) -> tuple[list[float], list[float]]:
    """Colour change between neighbouring columns (and rows), summed: index x = the edge left of column x."""
    w, h = im.size
    px = im.load()
    cols, rows = [0.0] * w, [0.0] * h
    for y in range(h):
        for x in range(w):
            p = px[x, y]
            if x:
                cols[x] += _dist(p, px[x - 1, y])
            if y:
                rows[y] += _dist(p, px[x, y - 1])
    return cols, rows


def _coherence(profile: list[float], period: float) -> tuple[float, float]:
    """How strongly the edges line up on a grid of this period (0..1), and that grid's offset."""
    total = sum(profile)
    if not total:
        return 0.0, 0.0
    k = 2j * math.pi / period
    z = sum(w * cmath.exp(k * x) for x, w in enumerate(profile) if w)
    return abs(z) / total, (cmath.phase(z) / (2 * math.pi) * period) % period


def detect_grid(im: Image.Image, min_cell: float = 2.0) -> tuple[float, float, float]:
    """(cell, offset_x, offset_y) of an upscaled pixel-art picture, from the periodicity of its colour edges.

    The edges of an upscaled sprite sit on a regular grid; the period whose phases agree best wins.
    Multiples of the true period score low (their phases cancel). Divisors of it (4 for a cell of 8) line up
    with every edge too and score the same, so among the periods within 2% of the best score the largest wins.
    """
    # ponytail: pure-Python scan, about a second for 460 px; numpy FFT if pictures get big.
    im = im.convert("RGB")
    cols, rows = _edge_profiles(im)
    n = max(len(cols), len(rows))
    both = [(cols[i] if i < len(cols) else 0) + (rows[i] if i < len(rows) else 0) for i in range(n)]
    max_cell = min(im.size) / 8  # at least 8 cells per side
    scan = []  # coarse pass, 0.05 steps
    for i in range(int((max_cell - min_cell) / 0.05) + 1):
        p = round(min_cell + i * 0.05, 2)
        scan.append((_coherence(both, p)[0], p))
    best = max(r for r, _ in scan)
    top = max(p for r, p in scan if r >= 0.98 * best)
    # The peak's own maximum: within 2% the peak is flat, so its largest period sits off the true cell.
    best, cell = max((r, p) for r, p in scan if 0.9 * top <= p <= top)
    lo = cell - 0.05
    for i in range(11):  # fine pass, 0.01 steps
        p = round(lo + i * 0.01, 2)
        r, _ = _coherence(both, p)
        if r > best:
            best, cell = r, p
    cell = round(cell, 2)
    # A phase of -0.0 wraps to a whole cell, which would drop the first row: fold it back to 0.
    return cell, round(_coherence(cols, cell)[1], 2) % cell, round(_coherence(rows, cell)[1], 2) % cell


def _cells(im: Image.Image, cell: float, offset_x: float, offset_y: float) -> list[list[list[RGB]]]:
    """The pixels of each cell's middle half (edges blur, the middle does not), row by row."""
    im = im.convert("RGB")
    w, h = im.size
    px = im.load()
    nx, ny = int((w - offset_x) / cell), int((h - offset_y) / cell)
    half = max(cell / 4, 0.5)
    rows = []
    for j in range(ny):
        row = []
        cy = offset_y + (j + 0.5) * cell
        for i in range(nx):
            cx = offset_x + (i + 0.5) * cell
            xs = range(max(int(cx - half + 0.5), 0), min(int(cx + half + 0.5), w)) or [min(int(cx), w - 1)]
            ys = range(max(int(cy - half + 0.5), 0), min(int(cy + half + 0.5), h)) or [min(int(cy), h - 1)]
            row.append([px[x, y] for y in ys for x in xs])
        rows.append(row)
    return rows


def to_grid(im: Image.Image, cell: float, offset_x: float, offset_y: float) -> list[list[RGB]]:
    """One colour per cell: the per-channel median of the cell's middle half."""
    return [[tuple(int(median(p[c] for p in ps)) for c in range(3)) for ps in row] for row in _cells(im, cell, offset_x, offset_y)]


def _flat(cells: list[list[list[RGB]]], limit: int) -> float:
    """The share of cells whose middle is one colour, give or take ``limit`` (sum of RGB differences)."""
    flat = [max(_dist(ps[0], p) for p in ps) <= limit for row in cells for ps in row]
    return sum(flat) / len(flat)


def _average(colours: list[RGB], counts: Counter) -> RGB:
    n = sum(counts[p] for p in colours)
    return tuple(round(sum(p[c] * counts[p] for p in colours) / n) for c in range(3))


def merge_colors(grid: list[list[RGB]], threshold: int = 25) -> list[list[RGB]]:
    """Snap near colours together (keeps the artist's flat colours, drops noise).

    The most common colours seed the groups; every other colour joins the nearest seed closer than
    ``threshold`` (sum of RGB differences), and each group becomes its average colour. Then every colour
    moves to its nearest average and the groups average again, so a group does not drift onto its
    neighbour. Two cells of one colour with +-4 noise per channel are at most 24 apart, so they merge.
    """
    counts = Counter(p for row in grid for p in row)
    groups: dict[RGB, list[RGB]] = {}
    for p, _ in counts.most_common():
        seed = min(groups, key=lambda q: _dist(q, p), default=None)
        if seed is None or _dist(seed, p) >= threshold:
            seed = p
            groups[p] = []
        groups[seed].append(p)
    centres = [_average(m, counts) for m in groups.values()]
    nearest: dict[RGB, list[RGB]] = {}
    for p in counts:
        nearest.setdefault(min(centres, key=lambda q: _dist(q, p)), []).append(p)
    centres = [_average(m, counts) for m in nearest.values()]
    colour = {p: min(centres, key=lambda q: _dist(q, p)) for p in counts}
    return [[colour[p] for p in row] for row in grid]


def near_pairs(colors, limit: int) -> int:
    """How many pairs of colours are closer than ``limit``: many means noise the merge left behind."""
    cs = sorted({c[:3] for c in colors})
    return sum(_dist(a, b) < limit for i, a in enumerate(cs) for b in cs[i + 1 :])


def clear_background(grid: list[list[RGB]], tolerance: int = 40) -> Frame:
    """An RGBA frame: cells connected to the edges and close to the corner colour become CLEAR."""
    ny, nx = len(grid), len(grid[0])
    bg = grid[0][0]
    clear = [[False] * nx for _ in range(ny)]
    stack = [(i, 0) for i in range(nx)] + [(i, ny - 1) for i in range(nx)]
    stack += [(0, j) for j in range(ny)] + [(nx - 1, j) for j in range(ny)]
    while stack:
        i, j = stack.pop()
        if 0 <= i < nx and 0 <= j < ny and not clear[j][i] and _dist(grid[j][i], bg) <= tolerance:
            clear[j][i] = True
            stack += [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)]
    f = Frame(nx, ny)
    for j in range(ny):
        for i in range(nx):
            if not clear[j][i]:
                f[i, j] = (*grid[j][i], 255)
    return f


def raise_rows(f: Frame, n: int) -> Frame:
    """Move the sprite up n rows; the bottom row repeats into the gap."""
    out = Frame(f.width, f.height)
    for y in range(f.height):
        for x in range(f.width):
            out[x, y] = f[x, min(y + n, f.height - 1)]
    return out


NATIVE = 0.8  # below this share of flat cells the "grid" is noise: the picture is already one pixel per cell


def picture_to_base(
    path,
    cell: float | None = None,
    offset: tuple[float, float] | None = None,
    merge: int | None = None,
    bg_tolerance: int = 40,
    raise_by: int = 0,
) -> tuple[Frame, tuple[float, float, float, int]]:
    """The whole init pipeline. Returns (base frame, (cell, offset_x, offset_y, merge) used).

    With no cell given, a detected grid whose cells are not flat colour means the picture is native size
    (40-80 px pixel art): every pixel is a cell. With no merge given, a native picture keeps every colour
    (merge 0); an upscaled one merges scaling and JPEG noise at 25. A picture with transparent pixels keeps
    its own background; one without has the background found from the corner colour.
    """
    with Image.open(path) as im:
        alpha = im.convert("RGBA").getchannel("A")
        alpha = alpha if alpha.getextrema()[0] < 128 else None  # no transparent pixel: find the background by colour
        im = im.convert("RGB")
        if cell is None:
            cell, ox, oy = detect_grid(im)
            if _flat(_cells(im, cell, ox, oy), 24) < NATIVE:
                cell, ox, oy = 1.0, 0.0, 0.0
            if offset is not None:
                ox, oy = offset
        else:
            ox, oy = offset if offset is not None else (0.0, 0.0)
        cells = _cells(im, cell, ox, oy)
        # A picture with its own transparency already says where the background is: no colour guess needed.
        seen = [[median(p[0] for p in ps) >= 128 for ps in row] for row in _cells(alpha, cell, ox, oy)] if alpha else None
    if merge is None:
        merge = 0 if cell == 1 else 25
    grid = [[tuple(int(median(p[c] for p in ps)) for c in range(3)) for ps in row] for row in cells]
    if merge:
        grid = merge_colors(grid, merge)
    if seen:
        f = Frame(len(grid[0]), len(grid))
        for j, row in enumerate(grid):
            for i, c in enumerate(row):
                if seen[j][i]:
                    f[i, j] = (*c, 255)
    else:
        f = clear_background(grid, bg_tolerance)
    if raise_by:
        f = raise_rows(f, raise_by)
    return f, (cell, ox, oy, merge)
