# Demo sprite

A 61 x 61 pixel portrait with 14 animations: idle, nod, look, happy, sad, surprised, sleep, wake, thinking,
celebrate, camera (a wink), approved, typing (on a laptop) and searching (with a magnifier).

- Each animation is an *action*: a small Python file in `actions/`. `actions/*.py` are the source. `frames/`,
  `sheets/` and `preview.html` are build output: `pixme render`, `pixme sheet` and `pixme preview` in this
  folder make them again, byte for byte.
- `base.png` came from the earlier pipeline that made this character, not from `pixme init`, so it is not
  byte-identical to what `pixme init` gives for the same picture. Every frame derives from it.
- The coordinates in the actions are this base's. `sprite.json` names the main areas as hints.
- Body motion (breathing, the hop) stops at row 48, the bottom of the visible box: the hoodie below it stays still.

The character is the author's, all rights reserved. It is not covered by the repository's MIT licence; see
[LICENSE](LICENSE).
