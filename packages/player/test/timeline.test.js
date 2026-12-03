import assert from 'node:assert/strict';
import { test } from 'node:test';
import { frameAt, levelsReached, parseIdleLevels, still } from '../timeline.js';

const frames = [
  ['a.png', 100],
  ['b.png', 50],
  ['a.png', 200],
];

test('frameAt walks the frames at their own times', () => {
  assert.deepEqual(frameAt(frames, 0, false), { index: 0, wait: 100, done: false });
  assert.deepEqual(frameAt(frames, 99, false), { index: 0, wait: 1, done: false });
  assert.deepEqual(frameAt(frames, 100, false), { index: 1, wait: 50, done: false });
  assert.deepEqual(frameAt(frames, 160, false), { index: 2, wait: 190, done: false });
});

test('a one-shot is done at its total time and holds its last frame', () => {
  assert.deepEqual(frameAt(frames, 350, false), { index: 2, wait: 0, done: true });
  assert.deepEqual(frameAt(frames, 9999, false), { index: 2, wait: 0, done: true });
});

test('a loop wraps around and is never done', () => {
  assert.deepEqual(frameAt(frames, 350, true), { index: 0, wait: 100, done: false });
  assert.deepEqual(frameAt(frames, 350 * 3 + 120, true), { index: 1, wait: 30, done: false });
});

test('a late timer skips the frames it missed', () => {
  assert.equal(frameAt(frames, 151, false).index, 2);
});

test('still keeps the first frame, the one-shot length, and holds a loop for ever', () => {
  assert.deepEqual(still(frames, false), [['a.png', 350]]);
  assert.deepEqual(still(frames, true), [['a.png', Infinity]]);
  assert.deepEqual(frameAt(still(frames, true), 1e9, true), { index: 0, wait: Infinity, done: false });
  assert.equal(frameAt(still(frames, false), 350, false).done, true);
});

test('parseIdleLevels reads units, sorts, and keeps only actions that exist', () => {
  const actions = ['fidget', 'sleep', 'idle'];
  assert.deepEqual(parseIdleLevels('8m:sleep, 30s:fidget, 2m:yawn', actions), [
    { ms: 30_000, action: 'fidget' },
    { ms: 480_000, action: 'sleep' },
  ]);
  assert.deepEqual(parseIdleLevels('500ms:idle,1.5h:sleep', actions), [
    { ms: 500, action: 'idle' },
    { ms: 5_400_000, action: 'sleep' },
  ]);
  assert.deepEqual(parseIdleLevels('soon:sleep,30:fidget,,', actions), []);
  assert.deepEqual(parseIdleLevels(null, actions), []);
});

test('levelsReached counts the levels an idle time has passed', () => {
  const levels = parseIdleLevels('30s:fidget,8m:sleep', ['fidget', 'sleep']);
  assert.equal(levelsReached(levels, 29_999), 0);
  assert.equal(levelsReached(levels, 30_000), 1);
  assert.equal(levelsReached(levels, 600_000), 2);
});
