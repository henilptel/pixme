"""Eyes dart 2 px toward the Claude and Screenshot buttons (right), the head turns 1 px a frame later and the crown of the hair drags, overshoots 1 px and settles; short hold, then back to idle."""

from _gaze import glance


def build(s):
    return glance(s, "glance-right", 1, __doc__.strip())
