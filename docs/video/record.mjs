// Record docs/video/index.html to docs/video/pixme.mp4 (the full video) and docs/video/pixme.gif (the 16 s README cut).
//
// Node 24, no npm packages: starts headless Chrome, drives it over the DevTools protocol with the built-in WebSocket,
// steps the page's record mode (?record=1) one frame at a time, saves each canvas as a PNG, then runs ffmpeg.
// Run: node docs/video/record.mjs [--frames DIR] [--only mp4|gif]
// Env: CHROME and FFMPEG override the binaries.
import { spawn, execFileSync } from 'node:child_process';
import { mkdirSync, rmSync, writeFileSync, statSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const FFMPEG = process.env.FFMPEG || 'ffmpeg';
const arg = (name, dflt) => { const i = process.argv.indexOf(name); return i > 0 ? process.argv[i + 1] : dflt; };
const FRAMES = arg('--frames', join(tmpdir(), 'pixme-video-frames'));
const ONLY = arg('--only', '');
const PORT = 9300 + Math.floor(Math.random() * 500);
// The README GIF: [scene, from s, to s] in each scene's own time; hard cuts between them.
const GIF_FPS = 30;
// start card, cold open, the eye close-up, the agent writes the blink, many animations, end card (loops to the start card)
const GIF_CUT = [[0, 0, 1.5], [1, 0, 2], [4, 0, 3.5], [6, 0.4, 5.6], [10, 0, 1.8], [12, 0, 2]];

const sleep = ms => new Promise(r => setTimeout(r, ms));

async function chrome() {
  const profile = join(FRAMES, 'profile');
  const proc = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`, '--no-first-run',
    '--hide-scrollbars', '--force-device-scale-factor=1', '--window-size=1400,900', 'about:blank'], { stdio: 'ignore' });
  for (let i = 0; i < 100; i++) {   // up to 10 s for the DevTools port
    try {
      const page = (await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json()).find(t => t.type === 'page');
      if (page) return { proc, url: page.webSocketDebuggerUrl };
    } catch { /* not up yet */ }
    await sleep(100);
  }
  proc.kill(); throw new Error('Chrome did not open its DevTools port');
}

function connect(url) {
  const ws = new WebSocket(url), waiting = new Map(), listeners = [];
  let id = 0;
  ws.onmessage = e => {
    const m = JSON.parse(e.data);
    if (m.id && waiting.has(m.id)) { const [res, rej] = waiting.get(m.id); waiting.delete(m.id); m.error ? rej(new Error(m.error.message)) : res(m.result); }
    else listeners.forEach(f => f(m));
  };
  const send = (method, params = {}) => new Promise((res, rej) => { waiting.set(++id, [res, rej]); ws.send(JSON.stringify({ id, method, params })); });
  const once = method => new Promise(res => { const f = m => { if (m.method === method) { listeners.splice(listeners.indexOf(f), 1); res(m.params); } }; listeners.push(f); });
  return new Promise((res, rej) => { ws.onopen = () => res({ send, once, close: () => ws.close() }); ws.onerror = rej; });
}

async function evaluate(cdp, expression) {
  const r = await cdp.send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
  return r.result.value;
}

// Load the page in record mode and save frames start..end (seconds) as dir/NNNNN.png, numbering from `first`.
async function record(cdp, { scale, fps, start = 0, end = 1e9, dir, first = 0 }) {
  const url = pathToFileURL(join(HERE, 'index.html')).href + `?record=1&scale=${scale}&fps=${fps}&start=${start}&end=${end}`;
  const loaded = cdp.once('Page.loadEventFired');
  await cdp.send('Page.navigate', { url });
  await loaded;
  const info = await evaluate(cdp, 'window.ready.then(() => ({ total: rec.total, scenes: rec.scenes }))');
  let n = first;
  for (;;) {
    const png = await evaluate(cdp, "rec.step() ? document.getElementById('cv').toDataURL('image/png') : null");
    if (!png) break;
    writeFileSync(join(dir, `${String(n++).padStart(5, '0')}.png`), Buffer.from(png.split(',')[1], 'base64'));
  }
  return { ...info, frames: n - first };
}

function ffmpeg(...args) { execFileSync(FFMPEG, ['-hide_banner', '-loglevel', 'error', '-y', ...args], { stdio: 'inherit' }); }
const size = f => `${(statSync(f).size / 1024 / 1024).toFixed(2)} MB`;

rmSync(FRAMES, { recursive: true, force: true });
const { proc, url } = await chrome();
try {
  const cdp = await connect(url);
  await cdp.send('Page.enable');
  if (ONLY !== 'gif') {
    const dir = join(FRAMES, 'mp4'); mkdirSync(dir, { recursive: true });
    const r = await record(cdp, { scale: 2, fps: 30, dir });
    console.log(`mp4: ${r.frames} frames, ${(r.total / 1000).toFixed(2)} s`);
    for (const s of r.scenes) console.log(`  ${(s.start / 1000).toFixed(2).padStart(6)} s  ${(s.dur / 1000).toFixed(1)} s  ${s.name}`);
    const out = join(HERE, 'pixme.mp4');
    ffmpeg('-framerate', '30', '-i', join(dir, '%05d.png'), '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-tune', 'animation',
      '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out);
    console.log(`${out}: ${size(out)}`);
  }
  if (ONLY !== 'mp4') {
    const dir = join(FRAMES, 'gif'); mkdirSync(dir, { recursive: true });
    const { scenes } = await record(cdp, { scale: 1, fps: GIF_FPS, end: 0, dir });   // end 0: only read the scene times
    let n = 0;
    for (const [i, a, b] of GIF_CUT) n += (await record(cdp, { scale: 1, fps: GIF_FPS, start: scenes[i].start / 1000 + a, end: scenes[i].start / 1000 + b, dir, first: n })).frames;
    const out = join(HERE, 'pixme.gif');
    ffmpeg('-framerate', String(GIF_FPS), '-i', join(dir, '%05d.png'), '-vf',
      'split[a][b];[a]palettegen=stats_mode=full:reserve_transparent=0[p];[b][p]paletteuse=dither=none:diff_mode=rectangle', '-loop', '0', out);
    console.log(`${out}: ${n} frames, ${(n / GIF_FPS).toFixed(1)} s, ${size(out)}`);
  }
  cdp.close();
} finally {
  proc.kill();
}
