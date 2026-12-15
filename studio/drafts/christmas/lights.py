"""lights: a string of Christmas lights drapes across his chest, from shoulder to shoulder, and twinkles in a chase
(red, gold, blue, green); he smiles and blinks. A loop."""

import math

from _react_px import WHITE, face, put
from _xmas import BLUE, GOLD, GREEN, RED
from pixme.sdk import Action

NOTES = (
    "Lights: a string of Christmas lights drapes across his chest from shoulder to shoulder and twinkles in a chase "
    "of red, gold, blue and green while he smiles and blinks."
)
WIRE, CAP = "#1E3F24", "#3A3A3A"
COLOURS = [(RED, "#6E2A22"), (GOLD, "#7A6228"), (BLUE, "#2D4E6B"), (GREEN, "#24502C")]  # lit, off
X0, X1, Y0, SAG = 5, 55, 48, 6  # the wire's ends and how far it dips in the middle
BULBS = list(range(9, X1 - 2, 6))  # a bulb every 6 px


def wire_y(x):
    return round(Y0 + SAG * math.sin(math.pi * (x - X0) / (X1 - X0)))


def garland(f, k):
    """The wire and its bulbs (a prop in front); in step k every third bulb, shifting, is lit."""
    f = f.copy()
    for x in range(X0, X1 + 1):
        put(f, [(x, wire_y(x)), (x, wire_y(x) + 1)], WIRE, "prop")
    for i, x in enumerate(BULBS):
        y = wire_y(x) + 2
        lit, dim = COLOURS[i % len(COLOURS)]
        on = (i + k) % 3 == 0
        put(f, [(x, y)], CAP, "prop")  # the socket
        bulb = [(x - 1, y + 1), (x, y + 1), (x + 1, y + 1), (x - 1, y + 2), (x, y + 2), (x + 1, y + 2), (x, y + 3)]
        put(f, bulb, lit if on else dim, "prop")
        if on:
            put(f, [(x - 1, y + 1)], WHITE, "prop")  # a shine on the lit ones
    return f


def build(s):
    a = Action("lights", loop=True, notes=NOTES)
    smile = face(s, mouth=("celebrate", 12))
    blink = face(s, eyes=("idle", 2), mouth=("celebrate", 12))
    for k in range(12):
        a.hold(garland(blink if k == 7 else smile, k), 90 if k == 7 else 230)
    return a
