"""Tired: heavy lids and faint shading under the eyes, a slow breath, the eyes sink shut and the head droops 2 px, then catches itself."""

from _mood import P, play


def build(s):
    return play(s, "tired", True, __doc__.strip(), [
        P(500, lids="heavy", under=True),
        P(800, by=-1, lids="heavy", under=True),  # slow inhale
        P(400, lids="heavy", under=True),
        P(300, lids="slit", under=True),  # slow blink: lids sink...
        P(250, lids="closed", under=True),
        P(450, hy=1, lids="closed", mouth="slack", under=True),  # ...the head droops
        P(120, hy=2, lids="closed", mouth="slack", under=True),  # and starts to fall
        P(100, under=True),  # catch: head snaps up, eyes open
        P(150, lids="half", under=True),  # hair lands, lids get heavy again
        P(300, lids="heavy", under=True),
    ])
