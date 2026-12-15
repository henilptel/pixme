"""Parts: what every pixel of a frame is, and which pixel of the rest pose it shows.

Every frame carries a tag per pixel, made where the pixel is drawn (never guessed afterwards):

    part   what it is: skin, hair, an eye, the garment, a sleeve, a hand, a prop, an effect, ... (``PARTS``)
    src    the rest pose's pixel it shows, for pixels copied from the base (moved, stretched or repeated), or
           none for pixels an action draws
    extra  a small number: for drawn pixels, left/right (eyes, hands) or a sleeve pixel's shade (0 light .. 3
           outline); for copied pixels, LIT when a light recoloured it (a screen's glow)

Outfits look parts and sources up; checks test them. Stored beside each frame as ``NN.map.png`` (RGBA: R part,
G src x + 1, B src y + 1, A 255 - extra), so canvases up to 254 px.
"""

from __future__ import annotations

PARTS = {
    "none": 0,
    "skin": 1,  # face skin
    "ear": 2,
    "neck": 3,
    "hair": 4,
    "outline": 5,  # the dark line round the face, ears and neck
    "feature": 6,  # nose, and eyes, brows and mouth as the base has them
    "eye": 7,  # an eye drawn by the action (extra: 0 left, 1 right)
    "brow": 8,
    "mouth": 9,
    "overlay": 10,  # on the face: blush, tears, shadows under the eyes
    "garment": 11,  # the clothes on the body
    "garment_back": 12,  # the clothes behind the neck and shoulders (a hood)
    "sleeve": 13,  # an arm's clothes (extra: shade 0 light .. 3 outline)
    "hand": 14,
    "prop": 15,  # a thing in front of the sprite (a laptop, a mug, a sign)
    "effect": 16,  # sparkles, marks, notes, drops: drawn in front, not attached to anything
    "worn": 17,  # on the head under a hat (headphones' band)
    "face_wear": 18,  # on the face (shades)
    "behind": 19,  # behind the sprite (confetti)
}
NAMES = {v: k for k, v in PARTS.items()}

# where the outfit engine takes each part from
HEAD = {"skin", "ear", "hair", "outline", "feature", "eye", "brow", "mouth", "overlay"}
BODY = {"neck", "garment", "garment_back"}
FRONT = {"hand", "prop", "effect", "face_wear"}

# colours for looking at parts (sheets/<action>.parts.png)
SHOW = {
    "none": (40, 40, 48, 255),
    "skin": (250, 200, 170, 255),
    "ear": (240, 170, 140, 255),
    "neck": (230, 185, 150, 255),
    "hair": (120, 70, 40, 255),
    "outline": (20, 20, 20, 255),
    "feature": (90, 140, 255, 255),
    "eye": (40, 100, 255, 255),
    "brow": (110, 90, 230, 255),
    "mouth": (230, 70, 90, 255),
    "overlay": (255, 140, 200, 255),
    "garment": (60, 180, 90, 255),
    "garment_back": (30, 120, 60, 255),
    "sleeve": (140, 230, 120, 255),
    "hand": (255, 170, 120, 255),
    "prop": (180, 180, 190, 255),
    "effect": (255, 220, 40, 255),
    "worn": (200, 60, 200, 255),
    "face_wear": (120, 230, 240, 255),
    "behind": (90, 90, 100, 255),
}

LIT = 1  # the extra of a copied pixel (one with a source) recoloured by a light: Frame.light
MAX_SIDE = 254  # src is stored as x + 1, y + 1 in 8 bits


def part_id(name: str) -> int:
    if name not in PARTS:
        raise ValueError(f"unknown part {name!r}; parts are: {', '.join(PARTS)}")
    return PARTS[name]
