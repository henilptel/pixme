"""Headphones on, eyes closed with a small smile; the head dips 1 px on every beat (100 bpm) swaying left and right, the hair held by the band, eighth notes rise and fade on each side."""

from _mood import P, play

WOBBLE = [0, 1, 1, 0, 0, 1, 1, 0, 0, 1]


def note(k, right):
    """k = 0..9: a note rises 2 px a frame beside the cup, then fades."""
    return (50 + WOBBLE[k] if right else 7 - WOBBLE[k], 19 - 2 * k, 0 if k < 6 else 1 if k < 8 else 2)


def build(s):
    poses = []
    for t in range(16):  # 4 beats of 4 frames, the head dipping to alternate sides
        side = -1 if t // 4 % 2 == 0 else 1
        hx, hy, ms = [(side, 1, 100), (side, 1, 140), (side, 0, 120), (0, 0, 240)][t % 4]
        k = (t + 8) % 16  # the left note runs half a loop behind the right one
        notes = ([note(t, True)] if t <= 9 else []) + ([note(k, False)] if k <= 9 else [])
        poses.append(P(ms, hx, hy, lids="closed", mouth="smile", phones=True, notes=notes))
    return play(s, "music", True, __doc__.strip(), poses, accent="#D97757")
