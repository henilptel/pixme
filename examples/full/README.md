# Full set

The same 61 x 61 character as [the demo](../demo/), with every animation drawn for it: 33 in all.

| Group | Animations |
| --- | --- |
| Greetings and reactions | hello, bye, happy, sad, surprised, celebrate, approved, alert, facepalm, shrug, poke, nod |
| Idle and mood | idle, fidget, look, glance-left, glance-right, yawn, yawn-hand, tired, sleep, wake, coffee, music |
| Work | thinking, searching, working, working-typing, working-coding, working-building, working-reviewing, sending, camera |

Open `preview.html` to see them all play at their real timing.

These were drawn with earlier scripts, frame by frame, and then baked into actions with
[`tools/bake_frames.py`](../../tools/bake_frames.py): each `actions/*.py` stores its frames as differences from
`base.png`. So they play, pass `pixme check` and export like any other action, but they are data, not readable
animation code. For actions written the pixme way, see [the demo](../demo/) and
[writing animations](../../docs/writing-actions.md).

The visible box here is the whole canvas, because some animations (a waving arm, a laptop) use the edges.

The character is the author's, all rights reserved. It is not covered by the repository's MIT licence; see
[LICENSE](LICENSE). The laptop lid shows a small apple logo and working-coding shows a small orange mascot in the
style of Claude Code's; both marks belong to their owners and are shown only as part of the scene.
