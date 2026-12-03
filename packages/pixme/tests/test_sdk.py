import pytest

from pixme.sdk import CLEAR, Action, Frame, OutsideCanvas, Sprite, ease_in, ease_in_out, ease_out, hexstr, lag, linear, rgba, tween

RED, BLUE = rgba("#FF0000"), rgba("#0000FF")


def test_colours():
    assert rgba("#3FB950") == (0x3F, 0xB9, 0x50, 255)
    assert rgba("#3FB95080")[3] == 0x80
    assert hexstr(rgba("#3fb950")) == "#3FB950"
    with pytest.raises(ValueError):
        rgba("#123")


def test_pixels_and_canvas():
    f = Frame(4, 3)
    f[1, 2] = RED
    assert f[1, 2] == RED and f[0, 0] == CLEAR
    assert f[-1, 0] == CLEAR and f[9, 9] == CLEAR  # reads outside are CLEAR
    with pytest.raises(OutsideCanvas):
        f[4, 0] = RED
    g = f.copy()
    g[0, 0] = BLUE
    assert f[0, 0] == CLEAR and g != f and g.colors() == {RED, BLUE}


def test_fill_line_stamp():
    f = Frame(6, 6).fill((1, 1, 2, 3), RED)
    assert sum(f[x, y] == RED for y in range(6) for x in range(6)) == 6
    g = Frame(5, 5).line(0, 0, 4, 2, BLUE)
    assert g[0, 0] == g[4, 2] == BLUE and len([1 for y in range(5) for x in range(5) if g[x, y] == BLUE]) == 5
    h = Frame(5, 5).stamp(1, 1, ["#.", ".#"], {"#": RED})
    assert h[1, 1] == h[2, 2] == RED and h[2, 1] == CLEAR
    with pytest.raises(OutsideCanvas):
        Frame(5, 5).stamp(4, 4, ["##"], {"#": RED})


def test_paste_copies_a_region():
    src = Frame(5, 5).fill((0, 0, 2, 2), RED)
    f = Frame(5, 5).fill((0, 0, 5, 5), BLUE).paste(src, (0, 0, 2, 1), dx=3, dy=4)
    assert f[3, 4] == f[4, 4] == RED and f[0, 0] == BLUE


def test_split_shift_stack():
    f = Frame(4, 6).fill((0, 0, 4, 6), RED).fill((0, 0, 4, 3), BLUE)  # blue head rows 0-2, red body rows 3-5
    head, body = f.split((0, 0, 4, 3))
    assert head[0, 0] == BLUE and head[0, 3] == CLEAR and body[0, 0] == CLEAR and body[0, 3] == RED
    assert Frame.stack(body, head) == f
    up = body.shift(0, -1)
    assert up[0, 2] == RED and up[0, 5] == CLEAR  # plain shift leaves a gap
    up = body.shift(0, -1, fill=True)
    assert up[0, 5] == RED  # fill repeats the layer's bottom row
    right = head.shift(2, 0)
    assert right[0, 0] == CLEAR and right[3, 0] == BLUE  # content past the edge is cut, no error


def test_backfill():
    f = Frame(3, 4).fill((0, 3, 3, 1), RED)
    f.backfill((1, 1, 1, 2), from_row=3)
    assert f[1, 1] == f[1, 2] == RED and f[0, 1] == CLEAR


def test_easing_and_tween():
    for e in (linear, ease_in, ease_out, ease_in_out):
        assert e(0) == 0 and abs(e(1) - 1) < 1e-9
    assert tween(0, 3, 4, linear) == [0, 1, 2, 3]
    assert tween(0, -4, 5)[0] == 0 and tween(0, -4, 5)[-1] == -4
    assert tween(0, 10, 5, ease_in)[1] < tween(0, 10, 5, ease_out)[1]


def test_lag():
    assert lag([(0, -1), (0, 0), (0, 1), (0, 2)]) == [(0, 0), (0, -1), (0, 0), (0, 1)]
    assert lag([(0, 3), (0, 0)], loop=True) == [(0, 2), (0, 1)]  # loops follow the last frame; max 1 px off


def test_sprite_context():
    base = Frame(2, 2).fill((0, 0, 1, 1), RED)
    s = Sprite(base, [RED], [], {}, action="wave")
    assert s.color(0, 0, expect="#FF0000") == RED
    with pytest.raises(ValueError):
        s.color(0, 0, expect="#00FF00")
    assert s.rows(1, 2) == (0, 1, 2, 1)
    assert s.random(1).random() == Sprite(base, [], [], {}, action="wave").random(1).random()
    assert s.random(1).random() != s.random(2).random()


def test_action_holds_snapshots():
    f = Frame(2, 2)
    a = Action("x").hold(f, 100)
    f[0, 0] = RED
    assert a.frames[0][0][0, 0] == CLEAR and a.frames[0][1] == 100


def test_png_roundtrip_is_exact(tmp_path):
    f = Frame(3, 1)
    f[0, 0], f[1, 0] = rgba("#F0E6DD"), rgba("#03030480")
    (tmp_path / "f.png").write_bytes(f.png())
    assert Frame.open(tmp_path / "f.png") == f


def test_shift_fill_picks_an_axis():
    f = Frame(4, 4).fill((1, 1, 2, 2), RED)  # a 2 x 2 block at (1, 1)
    both = f.shift(1, -1, fill=True)
    assert both[1, 2] == RED and both[3, 1] == RED  # the column it left and the row it left both fill
    rows = f.shift(1, -1, fill="y")
    assert rows[1, 2] == CLEAR and rows[2, 2] == RED  # only the row fills
    cols = f.shift(1, -1, fill="x")
    assert cols[1, 0] == RED and cols[2, 2] == CLEAR  # only the column fills
    with pytest.raises(ValueError):
        f.shift(0, 1, fill="z")


def test_stamp_mirror_and_colour_functions():
    f = Frame(6, 1).stamp(0, 0, ["#."], {"#": RED}, mirror=2.5)  # flips around x 2.5: x 0 -> 5, x 1 -> 4
    assert f[5, 0] == RED and f[0, 0] == CLEAR
    base = Frame(6, 2).fill((0, 1, 3, 1), RED).fill((3, 1, 3, 1), BLUE)
    g = Frame(6, 2).stamp(1, 0, ["LLLL"], {"L": lambda x, y: base[x, 1]})  # each column's own colour from row 1
    assert [g[x, 0] for x in range(6)] == [CLEAR, RED, RED, BLUE, BLUE, CLEAR]
    h = Frame(6, 1).stamp(0, 0, ["L"], {"L": lambda x, y: base[x, 1]}, mirror=2.5)
    assert h[5, 0] == BLUE  # the function gets the mirrored x


def test_layers_split_head_body_crown():
    base = Frame(4, 6).fill((0, 0, 4, 2), BLUE).fill((0, 2, 4, 2), RED).fill((0, 5, 4, 1), rgba("#00FF00"))
    s = Sprite(base, [], [], {"head": [0, 0, 4, 4], "neck": [1, 4, 2, 1]})
    head, body, crown = s.layers(crown=2)
    assert crown[0, 0] == BLUE and crown[0, 2] == CLEAR
    assert head[0, 2] == RED and head[0, 0] == CLEAR and head[0, 5] == CLEAR
    assert body[1, 4] == body[1, 5] == rgba("#00FF00") and body[0, 4] == CLEAR  # the neck is backfilled from row 5
    assert Frame.stack(body, head, crown) == Frame.stack(base, body)
    s.hints["head"] = [[0, 0, 4, 2], [0, 2, 4, 1]]  # a list of boxes works too
    head, _, crown = s.layers(base.copy().fill((0, 0, 1, 1), RED))
    assert head[0, 0] == RED and head[0, 3] == CLEAR and crown == Frame(4, 6)
    with pytest.raises(ValueError, match="hints.head"):
        Sprite(base, [], [], {}).layers()


def test_action_after():
    assert Action("wake", after="sleep").after == "sleep" and Action("x").after == ""
