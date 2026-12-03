import json
import random
from pathlib import Path

import pytest
from PIL import Image

from pixme import manifest
from pixme.cli import main
from pixme.grid import detect_grid, merge_colors, picture_to_base
from pixme.sdk import Frame

FIX = Path(__file__).parent / "fixtures"
PICTURE = FIX / "original-github-avatar.png"


def _inv_mac_gamma(c):
    # The reference PNGs came out of macOS with a ~1.8 -> 2.2 gamma conversion; pixme copies raw bytes.
    # Undo that conversion before comparing colours.
    return tuple(round(255 * (v / 255) ** (2.2 / 1.8)) for v in c[:3])


def _compare(f, ref):
    assert (f.width, f.height) == (ref.width, ref.height) == (61, 61)
    mask = sum((f[x, y][3] > 0) != (ref[x, y][3] > 0) for y in range(61) for x in range(61))
    off = [
        (x, y)
        for y in range(61)
        for x in range(61)
        if f[x, y][3] and ref[x, y][3] and max(abs(a - b) for a, b in zip(f[x, y][:3], _inv_mac_gamma(ref[x, y]), strict=True)) > 16
    ]
    return mask, off


def test_init_given_grid_matches_reference():
    f, used = picture_to_base(PICTURE, cell=7.5, offset=(2, 0.5))  # the grid tools/remake.swift measured
    mask, off = _compare(f, Frame.open(FIX / "me-native-transparent.png"))
    print(f"given grid {used}: transparency differs at {mask} px, colour off by >16 at {len(off)} px {off}")
    assert mask == 0
    assert len(off) <= 10  # median of the cell's middle vs. Swift's single centre pixel


def test_init_with_background_reference_has_same_colours():
    ref = Frame.open(FIX / "me-native.png")  # the version with the plum background
    f, _ = picture_to_base(PICTURE, cell=7.5, offset=(2, 0.5))
    opaque = [(x, y) for y in range(61) for x in range(61) if f[x, y][3]]
    off = [p for p in opaque if max(abs(a - b) for a, b in zip(f[p][:3], _inv_mac_gamma(ref[p]), strict=True)) > 16]
    assert len(off) <= 10


def test_detect_grid_on_demo():
    with Image.open(PICTURE) as im:
        cell, ox, oy = detect_grid(im)
    assert abs(cell - 7.5) < 0.02
    assert abs(ox - 2) < 0.5 and abs(oy - 0.5) < 0.5
    f, _ = picture_to_base(PICTURE)
    mask, off = _compare(f, Frame.open(FIX / "me-native-transparent.png"))
    print(f"detected grid ({cell}, {ox}, {oy}): transparency differs at {mask} px, colour off at {len(off)} px")
    assert mask == 0 and len(off) <= 10


def test_raise_matches_demo_base():
    f, _ = picture_to_base(PICTURE, raise_by=3)
    ref = Frame.open(FIX / "me-raised.png")
    assert all((f[x, y][3] > 0) == (ref[x, y][3] > 0) for y in range(61) for x in range(61))


def test_cli_init_writes_base_and_manifest(tmp_path, capsys):
    assert main(["init", str(PICTURE), "--cell", "7.5", "--offset", "2,0.5", "--out", str(tmp_path)]) == 0
    assert "cell 7.5" in capsys.readouterr().out
    assert Frame.open(tmp_path / "base.png").width == 61
    m = json.loads((tmp_path / "sprite.json").read_text())
    assert manifest.validate(m) == [] and m["size"] == [61, 61] and m["actions"] == {}
    assert main(["init", str(PICTURE), "--out", str(tmp_path)]) == 1  # refuses to overwrite without --force


# A simple original face (not the demo character): outline, hair, two eyes, a nose and a smile on a flat background.
FACE = [
    "....................",
    "......oooooooo......",
    "....oohhhhhhhhoo....",
    "...ohhhhhhhhhhhho...",
    "..ohhhhhhhhhhhhhho..",
    "..ohssssssssssssho..",
    ".ohsssssssssssssssho",
    ".osssssssssssssssso.",
    ".osssEEsssssEEsssso.",
    ".osssEwsssssEwsssso.",
    ".ossssssssssssssssso",
    ".osssssssnnsssssssso",
    ".osssssssssssssssso.",
    ".ossmssssssssssmsso.",
    "..ossmmmmmmmmmmsso..",
    "..osssssssssssssso..",
    "...osssssssssssso...",
    "....oossssssssoo....",
    "......oooooooo......",
    "....................",
]
FACE_COLORS = {
    ".": (40, 60, 120),
    "o": (30, 20, 20),
    "h": (90, 50, 30),
    "s": (240, 200, 170),
    "E": (20, 20, 40),
    "w": (250, 250, 250),
    "n": (200, 150, 130),
    "m": (150, 40, 50),
}


def _face(scale, noise=0):
    """FACE upscaled by nearest neighbour; with noise, every cell's colour moves by up to +-noise per channel."""
    rnd = random.Random(7)
    im = Image.new("RGB", (len(FACE[0]), len(FACE)))
    for y, row in enumerate(FACE):
        for x, ch in enumerate(row):
            im.putpixel((x, y), tuple(min(255, max(0, v + rnd.randint(-noise, noise))) for v in FACE_COLORS[ch]))
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


@pytest.mark.parametrize("noise", [0, 4])
@pytest.mark.parametrize("scale", [4, 8, 10])
def test_detect_grid_on_clean_upscale(tmp_path, scale, noise):
    # A divisor of the cell (2 or 4 for 8x) lines up with every edge as well; the cell itself must win.
    im = _face(scale, noise)
    cell, ox, oy = detect_grid(im)
    assert cell == scale
    im.save(tmp_path / "face.png")
    f, _ = picture_to_base(tmp_path / "face.png")
    assert (f.width, f.height) == (20, 20)
    assert f[0, 0][3] == 0 and f[10, 10][3] == 255  # background cleared, the face kept
    assert len(f.colors()) == len(FACE_COLORS) - 1  # +-4 noise merged: every face colour once, no speckles


def test_cli_init_prints_the_opaque_box(tmp_path, capsys):
    _face(4).save(tmp_path / "face.png")
    assert main(["init", str(tmp_path / "face.png"), "--out", str(tmp_path / "me")]) == 0
    assert "opaque pixels: x 1..19, y 1..18 (box [1, 1, 19, 18])" in capsys.readouterr().out


def test_merge_noisy_upscale_gives_the_exact_clean_palette(tmp_path):
    # +-4 per channel, balanced so each colour's cells average back to it; two noisy cells are up to 24 apart.
    clean = {"b": (40, 60, 120), "s": (240, 200, 170), "h": (90, 50, 30)}
    noise = [(4, -4, 4), (-4, 4, -4), (4, 4, -4), (-4, -4, 4)]
    seen = dict.fromkeys(clean, 0)
    im = Image.new("RGB", (10, 10))
    for y in range(10):
        for x in range(10):
            ch = "b" if x in (0, 9) or y in (0, 9) else "s" if y < 5 else "h"
            im.putpixel((x, y), tuple(v + d for v, d in zip(clean[ch], noise[seen[ch] % 4], strict=True)))
            seen[ch] += 1
    im.resize((60, 60), Image.NEAREST).save(tmp_path / "noisy.png")
    f, _ = picture_to_base(tmp_path / "noisy.png", cell=6)
    assert {c[:3] for c in f.colors()} == {clean["s"], clean["h"]}
    assert f[0, 0][3] == 0


def test_merge_keeps_clearly_different_colours():
    grid = [[(10, 10, 10), (20, 20, 20), (100, 10, 10)]]  # 30 and 180 apart: three real colours
    assert merge_colors(grid) == grid


def test_merge_takes_the_group_average_not_the_first_seen():
    assert merge_colors([[(104, 100, 100), (100, 100, 100), (96, 100, 100)]]) == [[(100, 100, 100)] * 3]


def test_demo_picture_keeps_its_real_colours():
    f, _ = picture_to_base(PICTURE)
    assert len(f.colors()) >= 20  # 47 with the old first-seen merge at 16, 25 now; the reference has 61


@pytest.mark.parametrize(("noise", "hint"), [(4, False), (12, True)])
def test_cli_init_hints_when_noise_is_left(tmp_path, capsys, noise, hint):
    _face(8, noise).save(tmp_path / "face.png")
    assert main(["init", str(tmp_path / "face.png"), "--out", str(tmp_path / "me")]) == 0
    assert ("hint:" in capsys.readouterr().out) == hint


DEMO_BASE = Path(__file__).parents[3] / "examples" / "demo" / "base.png"


def test_native_size_picture_keeps_every_pixel():
    # 61 x 61 pixel art at one pixel per cell: no grid to find, nothing to merge, its own transparency kept.
    f, (cell, ox, oy, merge) = picture_to_base(DEMO_BASE)
    assert (cell, ox, oy, merge) == (1, 0, 0, 0)
    ref = Frame.open(DEMO_BASE)
    assert all(f[x, y] == ref[x, y] for y in range(61) for x in range(61))


def test_native_size_picture_on_a_flat_background_loses_the_background():
    f, (cell, *_rest) = picture_to_base(FIX / "me-native.png")  # opaque, plum background
    assert cell == 1 and (f.width, f.height) == (61, 61)
    assert f[0, 0][3] == 0 and f[30, 30][3] == 255
