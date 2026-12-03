# @pixme/player

`<pixel-sprite>`: a zero-dependency web component that plays a pixme sprite
(`sprite.json` v1 and its `frames/`) on one pixelated canvas. ESM only, no build step.

```html
<script type="module" src="node_modules/@pixme/player/index.js"></script>

<pixel-sprite src="me/sprite.json" scale="4" autoplay idle-levels="30s:look,8m:sleep"></pixel-sprite>
```

```js
const me = document.querySelector('pixel-sprite');
await me.ready;
me.actions;              // ['happy', 'idle', 'look', ...]
await me.play('happy');  // a one-shot: resolves when it ends; then it returns to idle
```

| Attribute | Meaning |
| --- | --- |
| `src` | The sprite's `sprite.json`. Frame paths resolve against it. |
| `action` | The first action (default: the `idle` action). Changing it plays that action. |
| `autoplay` | Start playing on load. Without it, the first frame shows until `play()`. |
| `scale` | A whole number, default 1. Pixels stay sharp (`image-rendering: pixelated`). |
| `crop` | `"visible"` shows only `hints.visible`. |
| `idle` | The action a one-shot returns to (default `"idle"`). |
| `idle-levels` | `"30s:fidget,2m:yawn,8m:sleep"`: plays each action after that long with no `play()` and no pointer on the sprite. Units `ms`, `s`, `m`, `h`. Unknown actions are left out. |
| `aria-label` | The accessible name. Without it, the name is the current action. |

Events: `actionstart` and `actionend`, with `event.detail.action`.

It honours `prefers-reduced-motion`, pauses off screen and in a hidden tab, and keeps a fixed size.
Full documentation: `docs/player.md` in the pixme repository.

Tests: `npm test` (the frame scheduler, `node --test`). The browser test is `test/browser.html`; it needs the
pixme repository around it, so it is not in the package.

MIT. A sprite you play keeps its own licence.
