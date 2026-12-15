"""Shoulders dip then rise 2 px, the head sinks into them with a small tilt, brows arch, eyes look aside, wavy mouth; settles to idle."""

from _react import P, play

SHRUG = ("00111100", "01111110")  # brows: left, right (outer to inner)
ATTENTIVE = ("00111100", "00111100")


def build(s):
    return play(s, "shrug", __doc__.strip(), [
        P(60),
        P(100, by=1, dx=1),  # anticipation: shoulders dip, eyes start aside
        P(60, by=-1, dx=2, brows=SHRUG, mouth="flat"),
        P(90, hy=1, by=-2, tilt=True, dx=2, brows=SHRUG, mouth="wavy"),  # key pose; crown lags
        P(480, hy=1, by=-2, tilt=True, dx=2, brows=SHRUG, mouth="wavy"),
        P(90, hy=1, by=-1, tilt=True, dx=1, brows=SHRUG, mouth="wavy"),
        P(100, dx=1, brows=ATTENTIVE, mouth="flat"),  # settle, crown follows
        P(70, lids="half"),
        P(200),
    ])
