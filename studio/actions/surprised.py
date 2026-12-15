"""A quick squint and 1 px dip, then the head pops up 1 px (hair a frame late), the eyes open round with small irises, the brows arch up and the mouth makes an O; a hold, then it eases back to idle."""

from _expr import compose, face

from pixme.sdk import Action


def build(s):
    # Anticipation: a quick squint, lips pressed, head dips 1 px (hair lags up). Reaction: the head pops up 1 px with
    # the hair a frame late, eyes open wide with brows up and a round O; hold on a smaller o; ease back through a half lid.
    a = Action("surprised", loop=False, notes=__doc__.strip())
    pop = face(s, "wide", "O")
    a.hold(s.base, 100)
    a.hold(compose(face(s, "half", "press"), head=(0, 1), hair=(0, -1)), 90)  # anticipation: dip, hair lags (stays up)
    a.hold(compose(pop, head=(0, -1), hair=(0, 1)), 60)  # pop: head up, hair still down
    a.hold(compose(pop, head=(0, -1)), 80)  # hair catches up
    a.hold(compose(face(s, "wide", "o"), head=(0, -1)), 650)  # hold
    a.hold(compose(face(s, mouth="oo"), hair=(0, -1)), 90)  # head back down, hair a frame late
    a.hold(compose(face(s, "half")), 70)  # a relaxed half blink as it settles
    a.hold(s.base, 200)
    return a
