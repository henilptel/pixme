"""yawn-hand: the same yawn, but the hand comes up and covers the mouth at the peak (a polite yawn)."""
import importlib.util
import json
import sys
from pathlib import Path

from PIL import Image

S = Path(__file__).parent
OUT = Path(sys.argv[1])


def load(name, out):
    sys.argv = [name, str(out)]
    spec = importlib.util.spec_from_file_location(name, S / f'{name}.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


Y = load('yawn', S / 'tmp-import')
W = load('wave2', S / 'tmp-import')
W.ELBOW = (12.0, 64.0)  # the elbow sits low in front of the body; the forearm crosses to the mouth


def frame(eye, mo, wrist=None, tear=False):
    img = Y.frame(eye, mo, tear)
    if wrist:
        W.draw_arm(img, wrist, 0)
    return img


COVER = (29, 46)  # palm over the mouth, fingers stop under the nose
SPEC = [
    ('open', 'line', None, False, 300),
    ('half', 'small', None, False, 160),       # inhale
    ('closed', 'mid', (24, 58), False, 100),   # the hand starts up
    ('closed', 'big', (27, 51), False, 90),
    ('squeeze', 'big', (29, 47), False, 90),   # a touch high, then settle
    ('squeeze', 'big', COVER, False, 600),     # the yawn, behind the hand
    ('squeeze', 'big', (29, 45), True, 220),   # the hand lifts 1 px with the breath
    ('closed', 'mid', COVER, True, 160),
    ('closed', 'small', (27, 53), True, 110),  # the hand drops away
    ('closed', 'line', None, True, 300),
    ('half', 'line', None, False, 260),
    ('closed', 'line', None, False, 180),      # slow blink
    ('half', 'line', None, False, 300),
    ('open', 'line', None, False, 300),
]

d = OUT / 'yawn-hand'
d.mkdir(parents=True, exist_ok=True)
for f in d.glob('frame-*.png'):
    f.unlink()
frames = [frame(e, m, w, t) for e, m, w, t, _ in SPEC]
for i, im in enumerate(frames):
    im.save(d / f'frame-{i:02}.png')
json.dump({'action': 'yawn-hand', 'loop': False, 'frames': [{'file': f'frame-{i:02}.png', 'ms': s[4]} for i, s in enumerate(SPEC)],
           'notes': 'Yawn with a hand: lids drop on the inhale, the hand comes up and covers the mouth for the yawn, lifts with the breath, drops, then a sleepy blink.'},
          open(d / 'anim.json', 'w'), indent=2)
Wd = 61 * 5
sheet = Image.new('RGBA', (Wd * 7 + 48, (Wd + 8) * 2), (235, 235, 235, 255))
for i, im in enumerate(frames):
    bg = Image.new('RGBA', (Wd, Wd), (200, 200, 210, 255))
    bg.alpha_composite(im.resize((Wd, Wd), Image.NEAREST))
    sheet.paste(bg, ((i % 7) * (Wd + 8), (i // 7) * (Wd + 8)))
sheet.save(OUT / 'yawn-hand-sheet.png')
print('ok')
