import io
import json
import math
import random

import pytest
from PIL import Image, ImageSequence

from pixme.cli import main
from pixme.export import _opaque_colours, cut_colours, export, fit_gif, gif_bytes, merge_near
from pixme.render import render

TARGETS = ("gif", "slack", "discord", "sheet", "apng")


@pytest.fixture
def root(sprite, blink_src):
    """blink (a one-shot, 5 frames, 3 pictures) and idle (the same frames as a loop), visible box 48x48."""
    idle = blink_src.replace('Action("blink", loop=False', 'Action("idle", loop=True')
    r = sprite({"blink": blink_src, "idle": idle}, hints={"visible": [6, 0, 48, 48]})
    render(r)
    return r


def _play(path):
    im = Image.open(path)
    frames = [(fr.size, fr.info["duration"]) for fr in ImageSequence.Iterator(im)]
    return frames, im.info.get("loop")


def test_animated_targets(root):
    for target in ("gif", "slack", "discord", "apng"):
        assert main(["export", target, "--dir", str(root)]) == 0
    ext = {"apng": "png"}
    size = {"gif": (244, 244), "apng": (244, 244), "slack": (128, 128), "discord": (128, 128)}
    for target in size:
        blink, loop = _play(root / "export" / target / f"blink.{ext.get(target, 'gif')}")
        assert loop == 0  # loops forever
        assert blink == [(size[target], ms) for ms in (120, 50, 90, 60, 200 + 1200)]  # the one-shot holds its end
        idle, _ = _play(root / "export" / target / f"idle.{ext.get(target, 'gif')}")
        assert [ms for _, ms in idle] == [120, 50, 90, 60, 200]


def test_slack_crops_to_visible_and_centres(root):
    export(root, "slack", ["blink"])
    im = Image.open(root / "export" / "slack" / "blink.gif").convert("RGBA")
    assert im.getbbox()[0] >= 16 and im.getbbox()[2] <= 112  # 48 px at 2x, centred in 128


def test_bg_fills_every_pixel(root):
    export(root, "gif", ["blink"], bg="#102030", scale=1)
    im = Image.open(root / "export" / "gif" / "blink.gif").convert("RGBA")
    assert im.getpixel((0, 0)) == (16, 32, 48, 255)


def test_sheet_json_shape(root):
    export(root, "sheet")
    data = json.loads((root / "export" / "sheet" / "sheet.json").read_text())
    png = Image.open(root / "export" / "sheet" / "sheet.png")
    frames, meta = data["frames"], data["meta"]
    assert len(frames) == 10
    assert set(frames[0]) == {"filename", "frame", "rotated", "trimmed", "spriteSourceSize", "sourceSize", "duration"}
    assert set(frames[0]["frame"]) == {"x", "y", "w", "h"}
    assert [f["duration"] for f in frames[:5]] == [120, 50, 90, 60, 200]
    assert frames[0]["frame"] == frames[4]["frame"] == frames[5]["frame"]  # same picture, packed once
    assert len({json.dumps(f["frame"]) for f in frames}) == 3
    assert meta["size"] == {"w": png.width, "h": png.height}
    assert meta["image"] == "sheet.png"
    assert meta["frameTags"] == [
        {"name": "blink", "from": 0, "to": 4, "direction": "forward", "repeat": "1"},
        {"name": "idle", "from": 5, "to": 9, "direction": "forward"},
    ]


def test_budget_shrinks_when_over(root, capsys):
    export(root, "slack", ["blink"])
    full = (root / "export" / "slack" / "blink.gif").stat().st_size
    budget = math.ceil(full / 1024) - 1  # just under what 2x needs
    assert main(["export", "slack", "blink", "--dir", str(root), "--max-kb", str(budget)]) == 0
    assert "over" in capsys.readouterr().out
    assert (root / "export" / "slack" / "blink.gif").stat().st_size <= budget * 1024


def test_budget_fails_when_nothing_fits(root, capsys):
    assert main(["export", "discord", "--dir", str(root), "--max-kb", "1"]) == 1
    assert "after every step, over the 1 KiB budget" in capsys.readouterr().err


def _noisy(n_frames=6, colours=200):
    """Near-identical frames (one pixel apart) of noise in ``colours`` colours: costly, and easy to merge."""
    rnd = random.Random(0)
    pal = [(rnd.randrange(256), rnd.randrange(256), rnd.randrange(256), 255) for _ in range(colours)]
    base = Image.new("RGBA", (32, 32))
    base.putdata([rnd.choice(pal) for _ in range(32 * 32)])
    frames = []
    for i in range(n_frames):
        im = base.copy()
        im.putpixel((i, 0), (0, 0, 0, 255))
        frames.append((im, 100))
    return frames


def _kb(data):
    return math.ceil(len(data) / 1024)


def test_budget_merge_alone_keeps_the_scale():
    frames = _noisy()
    budget = _kb(gif_bytes(merge_near(frames), 4))
    assert len(gif_bytes(frames, 4)) > budget * 1024  # over before the merge, so the merge is needed
    data, steps = fit_gif(frames, 4, None, None, budget)
    assert steps == [f"over {budget} KiB, merged near-identical frames to 1: {len(data) / 1024:.1f} KiB"]
    assert Image.open(io.BytesIO(data)).size == (128, 128)  # still 4x


def test_budget_order_merge_colours_then_scale():
    frames = _noisy()
    budget = _kb(gif_bytes(cut_colours(merge_near(frames), 16), 1))
    data, steps = fit_gif(frames, 4, None, None, budget)
    kinds = [s.split(", ")[1].split(":")[0] for s in steps]
    assert kinds == ["merged near-identical frames to 1", "64 colours", "32 colours", "16 colours", "scale 3x", "scale 2x", "scale 1x"]
    assert len(data) <= budget * 1024
    assert Image.open(io.BytesIO(data)).size == (32, 32)


def test_budget_colours_before_scale():
    frames = _noisy(n_frames=1)  # nothing to merge
    budget = _kb(gif_bytes(cut_colours(frames, 32), 4))
    data, steps = fit_gif(frames, 4, None, None, budget)
    assert [s.split(", ")[1].split(":")[0] for s in steps] == ["64 colours", "32 colours"]
    assert Image.open(io.BytesIO(data)).size == (128, 128)


def test_merge_and_colour_cut():
    a = Image.new("RGBA", (4, 4), (255, 0, 0, 255))
    b = a.copy()
    b.putpixel((0, 0), (0, 0, 255, 255))
    c = Image.new("RGBA", (4, 4), (0, 255, 0, 255))
    merged = merge_near([(a, 100), (b, 50), (c, 70)])
    assert [(im, ms) for im, ms in merged] == [(b, 150), (c, 70)]  # the later picture, both times
    grad = Image.new("RGBA", (32, 1))
    for x in range(32):
        grad.putpixel((x, 0), (x * 8, 0, 0, 255))
    assert len(_opaque_colours(cut_colours([(grad, 100)], 8))) <= 8
    assert gif_bytes([(grad, 100)], 1) == gif_bytes([(grad, 100)], 1)


def test_same_input_same_bytes(root, tmp_path_factory):
    outs = []
    for _ in range(2):
        out = tmp_path_factory.mktemp("out")
        for t in TARGETS:
            export(root, t, out=out / t)
        outs.append({p.relative_to(out).as_posix(): p.read_bytes() for p in sorted(out.rglob("*.*"))})
    assert len(outs[0]) == 2 * 4 + 2  # 2 actions x 4 animated targets, plus sheet.png and sheet.json
    assert outs[0] == outs[1]
