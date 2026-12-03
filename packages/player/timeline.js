// The frame scheduler: pure functions, no DOM and no clock, so node --test can run them.
// A timeline is the manifest's frame list: [[file, ms], ...] in play order.

// The frame to show `t` ms after the action started, and how long until the next change.
// A one-shot is done once t reaches its total time; it then holds its last frame.
export function frameAt(frames, t, loop) {
  const total = frames.reduce((sum, [, ms]) => sum + ms, 0);
  if (!loop && t >= total) return { index: frames.length - 1, wait: 0, done: true };
  let rest = loop ? t % total : t;
  for (let index = 0; ; index++) {
    const ms = frames[index][1];
    if (rest < ms) return { index, wait: ms - rest, done: false };
    rest -= ms;
  }
}

// The timeline for reduced motion: one still frame (the first). A one-shot keeps its real
// length, so play() still resolves on time; a loop holds the frame for ever (wait: Infinity).
export function still(frames, loop) {
  const total = frames.reduce((sum, [, ms]) => sum + ms, 0);
  return [[frames[0][0], loop ? Infinity : total]];
}

const UNIT = { ms: 1, s: 1000, m: 60_000, h: 3_600_000 };

// "30s:fidget,2m:yawn,8m:sleep" -> [{ ms, action }, ...], shortest first.
// Entries that do not parse, or that name an action the sprite lacks, are left out.
export function parseIdleLevels(text, actions) {
  const levels = [];
  for (const part of (text ?? '').split(',')) {
    const m = /^\s*(\d+(?:\.\d+)?)(ms|s|m|h)\s*:\s*([a-z0-9][a-z0-9_-]*)\s*$/.exec(part);
    if (m && actions.includes(m[3])) levels.push({ ms: m[1] * UNIT[m[2]], action: m[3] });
  }
  return levels.sort((a, b) => a.ms - b.ms);
}

// How many levels an idle time of `away` ms has reached.
export function levelsReached(levels, away) {
  return levels.filter((level) => level.ms <= away).length;
}
