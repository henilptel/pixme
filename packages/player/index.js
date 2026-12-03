// <pixel-sprite>: plays a pixme sprite (sprite.json v1) on one canvas. No dependencies.
import { frameAt, levelsReached, parseIdleLevels, still } from './timeline.js';

const CSS = ':host{display:inline-block;line-height:0}:host([hidden]){display:none}canvas{image-rendering:pixelated}';
const noop = () => {};

export class PixelSprite extends HTMLElement {
  static observedAttributes = ['src', 'action', 'scale', 'crop', 'idle-levels'];

  ready;
  #resolveFirst; // ready is pending until the first src arrives
  #internals = this.attachInternals();
  #canvas;
  #ctx;
  #reducedQuery = matchMedia('(prefers-reduced-motion: reduce)');
  #io = new IntersectionObserver(([entry]) => {
    this.#onScreen = entry.isIntersecting;
    this.#sync();
  });

  #manifest = null;
  #loads = 0; // which src load is current
  #images = new Map(); // absolute url -> Image
  #decoding = new Map(); // absolute url -> its decode() promise
  #box = [0, 0, 0, 0]; // the source area drawn: the whole frame or hints.visible
  #file = null; // the frame on the canvas

  #name = null; // the current action
  #frames = null; // its timeline; null when nothing plays
  #loop = false;
  #seq = 0; // which #go call is current
  #settle = noop; // resolves the pending play() of a one-shot

  #paused = true;
  #onScreen = false;
  #t0 = 0; // performance.now() when the action started, pauses left out
  #elapsed = 0; // the action's time when it paused
  #timer = 0;

  #levels = [];
  #level = 0; // idle levels played since the last activity
  #lastActive = performance.now();
  #idleTimer = 0;

  constructor() {
    super();
    this.ready = new Promise((resolve) => (this.#resolveFirst = resolve));
    this.ready.catch(noop);
    const root = this.attachShadow({ mode: 'open' });
    root.innerHTML = `<style>${CSS}</style><canvas></canvas>`;
    this.#canvas = root.querySelector('canvas');
    this.#ctx = this.#canvas.getContext('2d');
    this.#internals.role = 'img';
    for (const type of ['pointerdown', 'pointermove']) this.addEventListener(type, () => this.#activity());
  }

  get actions() {
    return Object.keys(this.#manifest?.actions ?? {});
  }

  // Plays an action. Resolves when a one-shot ends (or is cut off by another play), or when a loop starts.
  async play(name) {
    await this.ready;
    if (!this.#manifest.actions[name]) throw new Error(`pixel-sprite: no action "${name}"`);
    this.#lastActive = performance.now();
    this.#level = 0;
    return this.#go(name);
  }

  connectedCallback() {
    this.#io.observe(this);
    document.addEventListener('visibilitychange', this.#sync);
    this.#reducedQuery.addEventListener('change', this.#reducedChanged);
  }

  disconnectedCallback() {
    this.#io.disconnect();
    document.removeEventListener('visibilitychange', this.#sync);
    this.#reducedQuery.removeEventListener('change', this.#reducedChanged);
    this.#onScreen = false;
    this.#sync();
  }

  attributeChangedCallback(attr, old, value) {
    if (old === value) return;
    if (attr === 'src') {
      if (value) this.#load();
    } else if (!this.#manifest) return; // the load reads the other attributes itself
    else if (attr === 'action') this.play(value).catch(noop);
    else if (attr === 'idle-levels') {
      this.#levels = parseIdleLevels(value, this.actions);
      this.#level = 0;
      this.#scheduleIdle();
    } else this.#resize();
  }

  get #idle() {
    return this.getAttribute('idle') || 'idle';
  }

  get #reduced() {
    return this.#reducedQuery.matches;
  }

  #load() {
    const load = ++this.#loads;
    this.#stop();
    this.#manifest = null;
    this.ready = (async () => {
      const url = new URL(this.getAttribute('src'), document.baseURI).href;
      const res = await fetch(url);
      if (!res.ok) throw new Error(`pixel-sprite: HTTP ${res.status} for ${url}`);
      const m = await res.json();
      if (m?.version !== 1 || !Array.isArray(m.size) || typeof m.actions !== 'object') {
        throw new Error(`pixel-sprite: ${url} is not a sprite.json v1`);
      }
      for (const a of Object.values(m.actions)) a.frames = a.frames.map(([f, ms]) => [new URL(f, url).href, ms]);
      const names = Object.keys(m.actions);
      const asked = this.getAttribute('action');
      if (asked && !m.actions[asked]) throw new Error(`pixel-sprite: no action "${asked}"`);
      const first = asked || (m.actions[this.#idle] ? this.#idle : names[0]);
      await this.#preload(m.actions[first].frames);
      if (load !== this.#loads) return; // a newer src won
      this.#manifest = m;
      this.#levels = parseIdleLevels(this.getAttribute('idle-levels'), names);
      this.#resize();
      if (this.hasAttribute('autoplay')) this.#go(first).catch(noop);
      else this.#show(first);
    })();
    this.ready.catch(noop);
    this.#resolveFirst?.(this.ready);
    this.#resolveFirst = null;
  }

  #preload(frames) {
    return Promise.all(
      frames.map(([url]) => {
        if (!this.#images.has(url)) {
          const img = new Image();
          img.src = url;
          this.#images.set(url, img);
          this.#decoding.set(url, img.decode());
        }
        return this.#decoding.get(url);
      }),
    );
  }


  // Fixed size from the manifest x scale; it does not change while actions play.
  #resize() {
    const [w, h] = this.#manifest.size;
    const visible = this.getAttribute('crop') === 'visible' && this.#manifest.hints?.visible;
    this.#box = visible || [0, 0, w, h];
    const scale = Math.max(1, parseInt(this.getAttribute('scale'), 10) || 1);
    const [, , bw, bh] = this.#box;
    Object.assign(this.#canvas, { width: bw, height: bh });
    Object.assign(this.#canvas.style, { width: `${bw * scale}px`, height: `${bh * scale}px` });
    if (this.#file) this.#draw(this.#file);
  }

  #draw(file) {
    const [x, y, w, h] = this.#box;
    this.#file = file;
    this.#ctx.clearRect(0, 0, w, h);
    this.#ctx.drawImage(this.#images.get(file), x, y, w, h, 0, 0, w, h);
  }

  // Shows the first frame of an action without playing it (no autoplay).
  #show(name) {
    this.#name = name;
    this.#internals.ariaLabel = name;
    this.#draw(this.#manifest.actions[name].frames[0][0]);
  }

  // Preloads, then starts the action. Resolves like play().
  async #go(name) {
    const seq = ++this.#seq;
    await this.#preload(this.#manifest.actions[name].frames);
    if (seq !== this.#seq) return; // a later call won
    this.#settle(); // a one-shot cut off still resolves
    this.#settle = noop;
    this.#start(name);
    if (!this.#loop) return new Promise((resolve) => (this.#settle = resolve));
  }

  #start(name) {
    const { frames, loop } = this.#manifest.actions[name];
    this.#name = name;
    this.#loop = loop;
    this.#frames = this.#reduced ? still(frames, loop) : frames;
    this.#elapsed = 0;
    this.#t0 = performance.now();
    this.#internals.ariaLabel = name;
    this.dispatchEvent(new CustomEvent('actionstart', { detail: { action: name } }));
    this.#tick();
    this.#scheduleIdle();
  }

  #tick = () => {
    clearTimeout(this.#timer);
    if (!this.#frames) return;
    const t = this.#paused ? this.#elapsed : performance.now() - this.#t0;
    const { index, wait, done } = frameAt(this.#frames, t, this.#loop);
    this.#draw(this.#frames[index][0]);
    if (done) this.#end();
    else if (!this.#paused && wait !== Infinity) this.#timer = setTimeout(this.#tick, wait);
  };

  #end() {
    const name = this.#name;
    this.#frames = null;
    this.#settle();
    this.#settle = noop;
    this.dispatchEvent(new CustomEvent('actionend', { detail: { action: name } }));
    // ponytail: with no idle action the last frame stays on the canvas.
    if (this.#manifest.actions[this.#idle]) this.#go(this.#idle).catch(noop);
  }

  #stop() {
    this.#seq++;
    this.#frames = null;
    clearTimeout(this.#timer);
    clearTimeout(this.#idleTimer);
  }

  // Runs only while on screen and the tab is visible; no timers run while paused.
  #sync = () => {
    const run = this.#onScreen && !document.hidden;
    if (run === !this.#paused) return;
    this.#paused = !run;
    if (run) {
      this.#t0 = performance.now() - this.#elapsed;
      this.#tick();
      this.#scheduleIdle();
    } else {
      this.#elapsed = performance.now() - this.#t0;
      clearTimeout(this.#timer);
      clearTimeout(this.#idleTimer);
    }
  };

  // A live change of the setting keeps the action's time and swaps its timeline.
  #reducedChanged = () => {
    if (!this.#frames) return;
    const { frames, loop } = this.#manifest.actions[this.#name];
    this.#frames = this.#reduced ? still(frames, loop) : frames;
    this.#tick();
    this.#scheduleIdle();
  };

  // Idle levels count from the last play() or pointer event, and only start from the idle action.
  #scheduleIdle() {
    clearTimeout(this.#idleTimer);
    const next = this.#levels[this.#level];
    if (!next || this.#paused || this.#reduced || !this.#frames || this.#name !== this.#idle) return;
    this.#idleTimer = setTimeout(() => {
      const away = performance.now() - this.#lastActive;
      this.#level = Math.max(this.#level + 1, levelsReached(this.#levels, away));
      this.#go(this.#levels[this.#level - 1].action).catch(noop);
    }, this.#lastActive + next.ms - performance.now());
  }

  #activity() {
    this.#lastActive = performance.now();
    // A looping idle level (sleep) lasts until the next activity.
    const wake = this.#level > 0 && this.#loop && this.#frames && this.#name !== this.#idle;
    this.#level = 0;
    if (wake) this.#go(this.#idle).catch(noop);
    else this.#scheduleIdle();
  }
}

if (!customElements.get('pixel-sprite')) customElements.define('pixel-sprite', PixelSprite);
