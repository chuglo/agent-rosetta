import assert from 'node:assert/strict';
import { test } from 'node:test';
import { filterChanges, renderChangesView } from '../../js/views/changes.js';

const change = (id, date, overrides = {}) => ({
  id, date, harness: 'claude', signal: 'habit-shift', signalLabel: 'Habit Shift', title: `Title ${id}`,
  oldHabit: 'Old way', newHabit: 'New way', evidence: 'Release notes', sourceLabel: 'Changelog', sourceUrl: 'https://example.com', ...overrides
});

const DATA = {
  harnesses: { claude: { id: 'claude', name: 'Claude Code', short: 'Claude Code', badgeClass: '' }, codex: { id: 'codex', name: 'OpenAI Codex', short: 'Codex', badgeClass: '' } },
  commands: [{ harness: 'claude', cmd: '/effort [level]' }],
  changes: [
    change('older', '2026-06-18', { harness: 'codex', signal: 'watch-out' }),
    change('newest', '2026-12-23', { newHabit: 'Set the effort level again', jumpCmd: '/effort [level]' }),
    change('middle', '2026-12-01', { jumpCmd: '/missing' })
  ]
};
const STATE = { selectedHarness: 'all', selectedSignal: 'all', searchQuery: '', selectedChange: '' };
const ids = state => filterChanges(DATA, { ...STATE, ...state }).map(c => c.id);

test('newest changes come first', () => assert.deepEqual(ids({}), ['newest', 'middle', 'older']));

test('harness, signal and search filters combine', () => {
  assert.deepEqual(ids({ selectedHarness: 'claude' }), ['newest', 'middle']);
  assert.deepEqual(ids({ selectedSignal: 'watch-out' }), ['older']);
  assert.deepEqual(ids({ searchQuery: 'level effort' }), ['newest']);
  assert.deepEqual(ids({ searchQuery: 'effort', selectedHarness: 'codex' }), []);
});

test('the jump button appears only when the command exists for that harness', () => {
  const html = renderChangesView(DATA, STATE);
  assert.equal(html.match(/data-action="jump-cmd"/g).length, 1);
  assert.ok(html.includes('data-val="/effort [level]" data-harness="claude"'));
});

test('only the linked change is marked as the target', () => {
  const html = renderChangesView(DATA, { ...STATE, selectedChange: 'middle' });
  assert.equal(html.match(/data-target/g).length, 1);
  assert.ok(html.includes('data-change="middle" data-target'));
});
