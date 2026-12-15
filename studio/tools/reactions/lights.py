"""lights: a string of Christmas lights drapes across his chest, from shoulder to shoulder, and twinkles in a chase
(red, gold, blue, green); he smiles and blinks. A loop."""

import math

from _px import WHITE, face, put, rgb, write
from _xmas import BLUE, GOLD, GREEN, RED

WIRE = rgb(0x1E3F24)
CAP = rgb(0x3A3A3A)
COLOURS = [(RED, rgb(0x6E2A22)), (GOLD, rgb(0x7A6228)), (BLUE, rgb(0x2D4E6B)), (GREEN, rgb(0x24502C))]  # lit, off
X0, X1, Y0, SAG = 5, 55, 48, 6  # the wire's ends and how far it dips in the middle


def wire_y(x):
    t = (x - X0) / (X1 - X0)
    return round(Y0 + SAG * math.sin(math.pi * t))


BULBS = list(range(9, X1 - 2, 6))  # a bulb every 6 px


def garland(img, k):
    """The wire and its bulbs; in step k every third bulb, shifting, is lit."""
    for x in range(X0, X1 + 1):
        put(img, [(x, wire_y(x)), (x, wire_y(x) + 1)], WIRE)
    for i, x in enumerate(BULBS):
        y = wire_y(x) + 2
        lit, dim = COLOURS[i % len(COLOURS)]
        on = (i + k) % 3 == 0
        c = lit if on else dim
        put(img, [(x, y)], CAP)  # the socket
        put(img, [(x - 1, y + 1), (x, y + 1), (x + 1, y + 1), (x - 1, y + 2), (x, y + 2), (x + 1, y + 2), (x, y + 3)], c)
        if on:
            put(img, [(x - 1, y + 1)], WHITE)  # a shine on the lit ones
    return img


SMILE = face(mouth=("celebrate", 12))
BLINK = face(eyes=("idle", 2), mouth=("celebrate", 12))

frames = [(garland((BLINK if k == 7 else SMILE).copy(), k), 90 if k == 7 else 230) for k in range(12)]

write(
    "lights",
    frames,
    "Lights: a string of Christmas lights drapes across his chest from shoulder to shoulder and twinkles in a chase "
    "of red, gold, blue and green while he smiles and blinks.",
    loop=True,
)
