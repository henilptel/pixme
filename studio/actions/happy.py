"""Eyes curve into happy arcs and the mouth smiles after a small squint; settles back to neutral."""

from _face import face

from pixme.sdk import Action

# press (anticipation) -> grin with arc eyes (overshoot) -> smile hold -> eyes reopen -> neutral
# (eye, mouth, strong blush, ms)
POSES = [("", "", False, 120), ("half", "press", False, 100), ("happy", "grin", True, 110),
         ("happy", "smile", True, 900), ("half", "smile", True, 90), ("", "smile", True, 450), ("", "smile", False, 150),
         ("", "", False, 200)]


def build(s):
    a = Action("happy", loop=False, notes=__doc__.strip())
    for eye, mouth, blush, ms in POSES:
        a.hold(face(s, eye=eye, mouth=mouth, strong_blush=blush), ms)
    return a
