# sending: he raises a folded paper plane in his left hand (viewer's right), eyes on it and a small smile, winds
# back, throws; the plane leaves the hand on an arc up past his ear, curls left over the hair and shrinks out of the
# top edge with a short trail; the eyes and head follow it up, then a pleased smile and a blink back to idle.
import copy, math
from common import *

# ---- the paper plane: a classic dart, rasterised from 4 points so it reads at every size and heading ------------
# local frame: u along the heading (nose at +a), v to the plane's right. Wing N-U-F (white, lit), keel N-F-K (grey),
# the fold line N-F one tone darker, a 1 px dark outline round the whole shape.
def plane_px(a, heading_deg, flip=False):
    """flip: the wing on the other side (a plane flying left keeps its wing on top)."""
    b = 0.62 * a
    pts = {'N': (a, 0), 'U': (-a, -b), 'F': (-0.45 * a, 0.12 * b), 'K': (-0.75 * a, 0.9 * b)}
    if flip:
        pts = {k: (u, -v) for k, (u, v) in pts.items()}
    th = math.radians(heading_deg)
    def rot(p):
        u, v = p
        return (u * math.cos(th) - v * math.sin(th), u * math.sin(th) + v * math.cos(th))
    P = {k: rot(p) for k, p in pts.items()}
    def inside(p, tri):
        (x1, y1), (x2, y2), (x3, y3) = tri
        d = lambda ax, ay, bx, by, cx, cy: (ax - cx) * (by - cy) - (bx - cx) * (ay - cy)
        s1, s2, s3 = d(*p, x1, y1, x2, y2), d(*p, x2, y2, x3, y3), d(*p, x3, y3, x1, y1)
        return not ((s1 < 0 or s2 < 0 or s3 < 0) and (s1 > 0 or s2 > 0 or s3 > 0))
    R = int(a) + 2
    px = {}
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            if inside((x, y), (P['N'], P['U'], P['F'])):
                px[(x, y)] = WHITE
            elif inside((x, y), (P['N'], P['F'], P['K'])):
                px[(x, y)] = SILVER_HI
    # fold line: from just behind the nose to the fold point
    (nx, ny), (fx, fy) = P['N'], P['F']
    n = int(max(abs(nx - fx), abs(ny - fy))) + 1
    for i in range(1, n):
        q = (round(nx + (fx - nx) * i / n), round(ny + (fy - ny) * i / n))
        if q in px:
            px[q] = SILVER
    out = {}
    for (x, y) in list(px):
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            q = (x + dx, y + dy)
            if q not in px:
                out[q] = OUTL
    return px, out


def plane(cx, cy, a, heading, flip=False):
    def f(o):
        px, out = plane_px(a, heading, flip)
        for d in (out, px):
            for (x, y), c in d.items():
                if 0 <= cx + x < N and 0 <= cy + y < N:
                    o[cy + y][cx + x] = c
    return f


def trail(points):
    """points: [(x, y, age)] behind the plane; age 0 = freshest."""
    def f(o):
        for x, y, age in points:
            if 0 <= x < N and 0 <= y < N:
                o[y][x] = [WHITE, SILVER_HI, SILVER][min(age, 2)]
    return f


HOLD = mirror(RELAXED)
THROWN = mirror(OPEN)
ELBOW = (56, 76)


def frame(head, hand=None, fx=()):
    o = copy.deepcopy(body)
    render_head(o, **head)
    if hand:
        h, cx, cy, t = hand
        arm(o, tilt(h, t) if t else h, cx, cy, ELBOW)
    for g in fx:
        g(o)
    return o


# flight (centre x, y, half-length, heading, flip): launched nose up-right, it climbs past his ear, banks over and
# glides left above the hair, shrinking, and leaves through the top-left; never over the eyes or mouth.
FLIGHT = [(50, 27, 5.5, -70, False), (49, 17, 5, -80, False), (43, 9, 4.5, -140, True), (35, 5, 4, -165, True),
          (26, 3, 3, -175, True), (17, 2, 2.5, -180, True)]


def fly(k):
    """the plane at flight step k with a trail of fading dots at the last two positions"""
    pts = []
    for j, age in ((k - 1, 0), (k - 2, 2)):
        if j >= 0:
            x, y = FLIGHT[j][:2]
            nx, ny = FLIGHT[j + 1][:2]
            pts += [((x + nx) // 2, (y + ny) // 2 + 1, age), (x, y + 1, age + 1)]
    return [trail(pts), plane(*FLIGHT[k])]


H = dict(eye='open', dx=1)
seq = [
    (220, dict(), None, []),
    (90,  H, (HOLD, 50, 58, 0), [plane(49, 44, 5.5, -40)]),
    (100, H, (HOLD, 50, 52, 0), [plane(49, 38, 5.5, -40)]),
    (260, dict(H, mouth='smile'), (HOLD, 50, 50, 0), [plane(49, 36, 5.5, -40)]),                 # look at it
    (180, dict(eye='down', dx=1, mouth='press'), (HOLD, 52, 52, 0.2), [plane(52, 38, 5.5, -30)]),   # wind back
    (60,  dict(eye='up', dx=1, mouth='press'), (THROWN, 49, 47, -0.25), fly(0)),                # throw
    (70,  dict(eye='up', dx=1, hy=-1), (THROWN, 50, 50, -0.15), fly(1)),
    (80,  dict(eye='up', dx=0, hy=-1), (THROWN, 52, 56, 0), fly(2)),
    (90,  dict(eye='up', dx=-1, mouth='smile', hy=-1), None, fly(3)),
    (100, dict(eye='up', dx=-1, mouth='smile', hy=-1), None, fly(4)),
    (110, dict(eye='up', dx=-1, mouth='smile', hy=-1), None, fly(5)),
    (110, dict(eye='open', dx=-1, mouth='smile'), None, [trail([(16, 3, 1), (21, 3, 2)])]),     # gone
    (320, dict(eye='open', mouth='smile', blush=True), None, []),                                # sent
    (80,  dict(eye='closed', mouth='smile', blush=True), None, []),
    (160, dict(eye='open', mouth='smile'), None, []),
]
heads = with_hair([s[1] for s in seq])
frames = [(frame(h, s[2], s[3]), s[0]) for s, h in zip(seq, heads)]
write('sending', frames, "Sending: he raises a folded paper plane, looks at it with a small smile, winds back and throws; it climbs past his ear, banks over and glides left above the hair, shrinking out of the top-left with a short dotted trail, his eyes and head follow, then a pleased smile and a blink.")
