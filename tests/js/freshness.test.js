import assert from 'node:assert/strict';
import { test } from 'node:test';
import { harnessUpstream, oldestReview, reviewAge, upstreamCheck } from '../../js/freshness.js';

const NOW = Date.parse('2026-12-31T18:00:00Z');
const product = overrides => ({ product: 'cli', label: 'CLI', latestVersion: '2.0', reviewedVersion: '2.0', behind: false, error: null, ...overrides });
const upstream = entry => ({ checkedAt: '2026-12-31T06:00:00Z', harnesses: { claude: { products: [product()], newCommands: [], removedCommands: [], commandsError: null, ...entry } } });
const stateOf = entry => harnessUpstream(upstream(entry), 'claude').state;

test('the overall date is the oldest harness date', () => {
  const harnesses = { a: { lastVerified: '2026-12-31' }, b: { lastVerified: '2025-01-01' }, c: { lastVerified: '2026-12-30' } };
  assert.deepEqual(oldestReview(harnesses, NOW), { date: '2025-01-01', days: 729, stale: true });
});

test('one missing or invalid date makes the overall date unknown', () => {
  for (const lastVerified of [undefined, 'last tuesday', '2099-01-01']) {
    assert.deepEqual(oldestReview({ a: { lastVerified: '2026-12-31' }, b: { lastVerified } }, NOW), { date: null, days: null, stale: true });
  }
});

test('a review becomes stale after 30 days', () => {
  assert.equal(reviewAge('2026-12-01', NOW).stale, false);
  assert.equal(reviewAge('2026-11-30', NOW).stale, true);
});

test('a reviewer one timezone ahead of UTC is not treated as an error', () => {
  assert.deepEqual(reviewAge('2027-01-01', NOW), { date: '2027-01-01', days: 0, stale: false });
});

test('harness state', () => {
  assert.equal(stateOf({}), 'current');
  assert.equal(stateOf({ products: [product(), product({ behind: true })] }), 'behind');
  assert.equal(stateOf({ newCommands: ['/x'] }), 'behind');
  assert.equal(stateOf({ removedCommands: ['/x'] }), 'behind');
  assert.equal(stateOf({ products: [product({ latestVersion: null, behind: null, error: 'HTTP 500' })] }), 'failed');
  assert.equal(stateOf({ products: [] }), 'failed');
  assert.equal(stateOf({ products: [product({ behind: null })] }), 'unknown');
});

test('a failed command list check is never reported as current', () => {
  assert.equal(stateOf({ commandsError: 'HTTP 500' }), 'failed');
});

test('a version that differs from the reviewed one is not current, even if it is not newer', () => {
  assert.equal(stateOf({ products: [product({ latestVersion: '1.0' })] }), 'unknown');
  assert.equal(stateOf({ products: [product({ latestVersion: '1.0', behind: null, error: 'older than reviewed' })] }), 'failed');
});

test('missing or malformed command lists are never reported as current', () => {
  assert.equal(stateOf({ newCommands: undefined }), 'unknown');
  assert.equal(stateOf({ removedCommands: 'none' }), 'unknown');
});

test('a missing file or harness is unavailable, not current', () => {
  assert.equal(harnessUpstream(null, 'claude').state, 'unavailable');
  assert.equal(harnessUpstream(upstream({}), 'codex').state, 'unavailable');
});

test('malformed command lists are ignored', () => {
  assert.deepEqual(harnessUpstream(upstream({ newCommands: 'x', removedCommands: [1, '/y'] }), 'claude').removedCommands, ['/y']);
});

test('the upstream check goes stale after three days', () => {
  assert.equal(upstreamCheck({ checkedAt: '2026-12-28T00:00:00Z' }, NOW).stale, false);
  assert.equal(upstreamCheck({ checkedAt: '2026-12-27T00:00:00Z' }, NOW).stale, true);
  assert.equal(upstreamCheck(null, NOW).available, false);
});
