"""Bored fidget: eyes glance left then right, lips press and the right cheek puffs in a 1 px shoulder shrug, a blink, back to idle."""

from _mood import P, play


def build(s):
    return play(s, "fidget", False, __doc__.strip(), [
        P(200),
        P(60, iris=-1), P(380, iris=-2),  # glance left, hold
        P(50, iris=-1), P(40), P(50, iris=1),  # eyes sweep across
        P(280, iris=2),  # glance right
        P(60, iris=1),
        P(110, by=-1, mouth="press"),  # eyes back, lips press, shoulders rise
        P(130, hy=-1, by=-1, mouth="puff", puff=True),  # cheek puffs, the head follows the shoulders up
        P(200, hy=-1, mouth="puff", puff=True),  # shoulders drop first...
        P(180, mouth="puff", puff=True),  # ...then the head; the hair lands last
        P(90, mouth="press"),  # let the air out
        P(140),
        P(50, lids="half"), P(90, lids="closed"), P(50, lids="half"),
        P(250),
    ], accent="#E5B6B0")
