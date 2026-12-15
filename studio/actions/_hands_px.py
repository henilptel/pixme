"""Arms and hands for thumbs-up and shush, drawn like hello, bye and yawn-hand.

The arm is hello's bent arm (_arm.capsule_arm): a sleeve from an elbow below the frame to the wrist, with a cuff. The hand is a template the size of hello's palm, in its colours: 'a' outline, 'f'/'b' lit, 'c' skin, 'e'/'g'
shade, 'd' the line between fingers. A hand is {(i, j): colour} with its wrist's bottom centre at (5.5, 13).
Hands always enter and leave as hello does: the forearm swings up from the bottom edge with the sleeve on.
Tags: the sleeve is "sleeve" with its shade role as extra (0 light, 1 mid, 2 dark, 3 outline or cuff); the hand is
"hand" (these arms come in from the bottom left: extra 0).
"""

from _arm import capsule_arm

INK = {"a": "#101B1C", "b": "#F3EAE4", "c": "#F0E6DD", "d": "#C7AB9D", "e": "#DFCEC7", "f": "#F9F4EE", "g": "#D9C7BF"}


def template(rows):
    """ASCII rows (wrist at the bottom) -> hand dict, bottom row = row 13."""
    off = 13 - (len(rows) - 1)
    return {(i, j + off): INK[ch] for j, r in enumerate(rows) for i, ch in enumerate(r) if ch != "."}


# Thumbs up: four curled fingers stacked as knuckle rows facing the viewer, the thumb a 2 px digit straight up.
THUMB = template(
    [
        "...aa.......",
        "..abfa......",
        "..abca......",
        "..abca......",
        "..abca......",
        ".aabcaaaaa..",
        "abbccbbbbba.",
        "abcccccccea.",
        "abcdddddddga",
        "abcccccccea.",
        "abcdddddddga",
        "abcccccccea.",
        ".abdddddga..",
        "..abcccea...",
        "...aceega...",
        "...aceega...",
    ]
)


def arm(f, w, elbow=(1.0, 61.0)):
    """The sleeve from elbow to the wrist w (the capsule arm of hello and bye), no hand."""
    capsule_arm(f, {}, w, elbow=elbow)
    return f


def arm_hand(f, h, w, elbow=(1.0, 61.0)):
    """The sleeve, then hand h with its wrist at w (as hello's arm)."""
    capsule_arm(f, h, w, elbow=elbow)
    return f
