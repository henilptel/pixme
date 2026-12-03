# The web player: `<pixel-sprite>`

`@pixme/player` (in `packages/player/`) is a web component that plays a sprite folder in a browser:
`sprite.json` (format v1, see [format.md](format.md)) and its `frames/<action>/NN.png`. It has no dependencies
and no build step: plain ES modules, one canvas in a shadow root.

## Usage

```html
<script type="module" src="node_modules/@pixme/player/index.js"></script>

<pixel-sprite src="me/sprite.json" action="idle" scale="4" autoplay></pixel-sprite>
```

Or from a bundler: `import '@pixme/player';` (the import defines the element; `PixelSprite` is the exported class).

Serve the page over http(s): browsers do not let a `file://` page fetch `sprite.json`.

```js
const me = document.querySelector('pixel-sprite');
await me.ready;                       // the manifest is loaded and the first frame is drawn
console.log(me.actions);              // ['approved', 'camera', ..., 'idle', ...]
await me.play('happy');               // a one-shot: resolves when it ends, then idle plays again
me.play('look');                      // a loop: resolves when it starts and plays until the next play()
```

## Attributes

| Attribute | Default | Meaning |
| --- | --- | --- |
| `src` | | The sprite's `sprite.json`. Frame paths resolve against it. A new `src` loads the new sprite. |
| `action` | the `idle` action, else the first | The first action. Changing it later plays that action. |
| `autoplay` | off | Play the first action on load. Without it, its first frame shows until `play()`. |
| `scale` | `1` | A whole number. Each sprite pixel is `scale` CSS pixels, drawn with `image-rendering: pixelated`. |
| `crop` | | `"visible"` shows only the `hints.visible` box of the manifest. |
| `idle` | `"idle"` | The action a one-shot returns to. |
| `idle-levels` | | `"30s:fidget,2m:yawn,8m:sleep"`. See below. |
| `aria-label` | the action name | The accessible name. |

### Idle levels

`idle-levels` is a comma-separated list of `<time>:<action>`, with the units `ms`, `s`, `m` and `h`. When there has
been no `play()` call and no pointer event (`pointermove`, `pointerdown`) on the sprite for that long, and the idle
action is playing, the level's action plays. Actions the sprite lacks are left out, so one list can serve many
sprites.

- A one-shot level (a fidget) plays once, returns to idle, and the next level waits for its own time.
- A loop level (sleep) plays until the next pointer event or `play()`; a pointer event then returns to idle.
- The clock is wall time from the last activity, so a page that comes back after a long time off screen goes
  straight to the deepest level it has reached.
- Idle levels do not play under reduced motion.

## API

| Member | Meaning |
| --- | --- |
| `play(name)` | Preloads the action's frames, then plays it. Returns a Promise that resolves when a one-shot ends (also when another `play()` cuts it off) or when a loop starts. Rejects for a name the sprite lacks. |
| `actions` | The action names, in manifest order. Empty before `ready`. |
| `ready` | A Promise that resolves when the manifest is loaded and the first frame is drawn. It rejects when the load fails (HTTP error, not a v1 manifest, an `action` the sprite lacks, a frame that does not decode). A new `src` gives a new `ready`. |

## Events

| Event | When | `event.detail` |
| --- | --- | --- |
| `actionstart` | An action starts (from `autoplay`, `play()`, `action`, an idle level or the return to idle). | `{ action }` |
| `actionend` | A one-shot plays to its end, just before the return to idle. Not fired for a one-shot that another `play()` cuts off. | `{ action }` |

The events do not bubble.

## Timing

Each frame shows for its own `ms` from the manifest. The scheduler (`timeline.js`, pure functions with unit tests)
computes the frame from the time since the action started, so a late timer skips frames instead of slowing the
action down. One `setTimeout` waits for the next frame change; there is no `requestAnimationFrame` loop.

## Accessibility

- The element has the `img` role and an accessible name (`aria-label`, else the current action's name), set
  through `ElementInternals`, so an `aria-label` you set always wins and the element adds no attributes of its own.
- `prefers-reduced-motion: reduce` shows a still frame: the first frame of the action. Nothing changes except on
  `play()`, which shows the played action's first frame for the one-shot's real length (so `play()` still resolves
  on time and the events still fire), then the idle still. A change of the setting applies at once.

## Performance

- Pauses while off screen (`IntersectionObserver`) and while the tab is hidden (`visibilitychange`). No timers run
  while paused; the action continues from the same point when it comes back.
- An action's frames are fetched and decoded before it starts. Decoded frames are kept for the element's life.
- The size is fixed: the manifest's `size` (or the `hints.visible` box) times `scale`. Playing never changes it.

## Limits

- The size is known only after the manifest loads, so the element is empty (0 × 0) until then. To reserve the space,
  give it a CSS `width` and `height`.
- With `scale` and a fractional `devicePixelRatio` (for example 1.25 or 1.5), sprite pixels can be one device pixel
  different in width.
- A sprite with no `idle` action (and no `idle` attribute that names one) keeps the last frame of a one-shot.
- Only the frame list is read; `base.png`, `palette`, `accents` and the other hints are not used.
- A frame that fails to decode stays failed for the element's life; reload the page.
- Needs a browser with custom elements, `ElementInternals` ARIA, `IntersectionObserver` and `Image.decode()`
  (Chrome/Edge 90+, Safari 16.4+, Firefox 119+).

## Licence

The player is MIT. A sprite you play keeps its own licence: the demo sprite in `examples/demo/` is all rights
reserved and is not part of the npm package.
