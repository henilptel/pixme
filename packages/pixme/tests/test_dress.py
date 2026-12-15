"""Dressing one frame through its parts (pixme.dress), on a 10x10 sprite: rows 0-2 hair, 3-5 face skin (x 2..7),
rows 6-9 the old garment (full width). The crown is row 0."""

from pixme.dress import dress
from pixme.sdk import CLEAR, Frame, Outfit

HAIR, SKIN, OLD = (90, 50, 20, 255), (250, 200, 170, 255), (100, 100, 100, 255)
HAT, UNDER, HAND = (0, 0, 200, 255), (240, 190, 160, 255), (255, 170, 120, 255)
CROWN = 1


def base():
    f = Frame(10, 10)
    for y in range(10):
        for x in range(10):
            if y >= 6:
                f.put(x, y, OLD, "garment", src=(x, y))
            elif 2 <= x <= 7:
                f.put(x, y, HAIR if y < 3 else SKIN, "hair" if y < 3 else "skin", src=(x, y))
    return f


def under():
    return Frame(10, 10).fill((3, 6, 4, 4), UNDER)  # the neck under the clothes


def garment():
    """Each pixel its own colour, so a test can tell which rest pixel it came from; clear right of x 3."""
    g = Frame(10, 10)
    for y in range(6, 10):
        for x in range(4):
            g[x, y] = (10 * x, 10 * y, 50, 255)
    return g


def moved(head=(0, 0), crown=None, body=(0, 0)):
    b = base()
    top, rest_ = b.split((0, 0, 10, 1))
    head_l, body_l = rest_.split((0, 0, 10, 6))
    return Frame.stack(body_l.shift(*body), head_l.shift(*head), top.shift(*(crown or head)))


def cap():
    return Frame(10, 10).fill((2, 0, 6, 2), HAT)  # covers hair rows 0-1


def test_a_garment_replaces_body_pixels_through_their_sources():
    f = moved(body=(1, 0))
    out = dress(f, base(), under(), Outfit("x", garment=garment()), CROWN)
    for y in range(6, 10):
        for x in range(10):
            part, r, _ = f.tag(x, y)
            if part != "garment":
                continue
            want = garment()[r] if garment()[r][3] else under()[r]
            assert out[x, y] == want and out.tag(x, y)[1] == (r if want[3] else None)
    assert out.tag(1, 7)[0] == "garment" and out.tag(5, 7)[0] == "neck"  # src (4, 7): garment clear, the neck shows
    assert out[9, 7] == CLEAR  # garment and under-layer both clear there
    assert out[4, 4] == SKIN  # the head is untouched


def test_light_on_the_body_carries_onto_the_garment():
    f = base().light(2, 7, (OLD[0] + 20, OLD[1], OLD[2] - 10, 255))
    out = dress(f, base(), under(), Outfit("x", garment=garment()), CROWN)
    g = garment()[2, 7]
    assert out[2, 7] == (g[0] + 20, g[1], g[2] - 10, 255)


def test_hat_goes_over_hair_and_skin_not_over_what_is_in_front():
    f = moved(head=(0, 2))
    for x, part in ((2, "hand"), (3, "prop"), (4, "effect"), (5, "face_wear")):
        f.put(x, 3, HAND, part)
    out = dress(f, base(), None, Outfit("x", hat=cap()), CROWN)
    assert out[6, 2] == out[6, 3] == HAT  # the hat moved down with the head, over the hair
    assert out[2, 3] == out[3, 3] == out[4, 3] == out[5, 3] == HAND
    assert out[6, 1] == CLEAR and out[6, 4] == HAIR  # above it nothing; below it the hair it leaves


def test_hair_under_the_hat_at_rest_stays_hidden_when_the_crown_lags():
    out = dress(moved(head=(0, 2), crown=(0, 1)), base(), None, Outfit("x", hat=cap()), CROWN)
    assert all(out[x, 1] == CLEAR for x in range(2, 8))  # the lagging crown row stays under the hat
    assert out[4, 2] == out[4, 3] == HAT and out[4, 4] == HAIR


def test_hide_hair_hides_hair_beside_a_narrow_hat():
    narrow = Frame(10, 10).fill((4, 0, 2, 2), HAT)
    out = dress(base(), base(), None, Outfit("x", hat=narrow, hide_hair=2), CROWN)
    assert out[2, 0] == out[7, 1] == CLEAR and out[2, 2] == HAIR and out[4, 0] == HAT


def test_worn_goes_under_or_over_the_hat():
    f = base().put(4, 1, HAND, "worn")
    assert dress(f, base(), None, Outfit("x", hat=cap()), CROWN)[4, 1] == HAT
    assert dress(f, base(), None, Outfit("x", hat=cap(), worn="over"), CROWN)[4, 1] == HAND


def sleeves():
    f = base()
    for shade in range(4):
        f.put(shade, 8, (shade, shade, shade, 255), "sleeve", extra=shade)
    return f


def test_sleeves_as_four_shades_a_function_or_a_map():
    ramp = [(i * 50, 0, 0, 255) for i in range(4)]
    out = dress(sleeves(), base(), None, Outfit("x", sleeves=ramp), CROWN)
    assert [out[s, 8] for s in range(4)] == ramp
    assert [out.tag(s, 8) for s in range(4)] == [("sleeve", None, s) for s in range(4)]
    out = dress(sleeves(), base(), None, Outfit("x", sleeves=lambda x, y, shade: (x, y, shade * 10)), CROWN)
    assert out[3, 8] == (3, 8, 30, 255)
    out = dress(sleeves(), base(), None, Outfit("x", sleeves={(1, 1, 1, 255): "#FF0000"}), CROWN)
    assert out[1, 8] == (255, 0, 0, 255) and out[2, 8] == (2, 2, 2, 255)  # unmapped colours stay


def test_dressing_is_deterministic():
    o = Outfit("x", garment=garment(), hat=cap(), sleeves=[HAT, HAT, HAT, HAT])
    a = dress(moved(head=(1, 1), crown=(0, 1)), base(), under(), o, CROWN)
    b = dress(moved(head=(1, 1), crown=(0, 1)), base(), under(), o, CROWN)
    assert a == b and a._tag == b._tag


def test_a_hat_only_outfit_leaves_the_body_even_with_an_under_layer():
    base = Frame(4, 4).fill((0, 2, 4, 2), "#555555", part="garment")
    for y in (2, 3):
        for x in range(4):
            base.put(x, y, "#555555", "garment", src=(x, y))
    under = Frame(4, 4).fill((0, 2, 4, 2), "#EEDDCC", part="neck")
    hat = Frame(4, 4).put(1, 0, "#FF0000", "worn")
    out = dress(base.copy(), base, under, Outfit("cap", hat=hat), crown=0)
    assert all(out[x, y] == (0x55, 0x55, 0x55, 255) for y in (2, 3) for x in range(4))
