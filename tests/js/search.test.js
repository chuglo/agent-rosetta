import assert from 'node:assert/strict';
import { test } from 'node:test';
import { matchesAllWords, searchCommands } from '../../js/search.js';

const command = (harness, cmd, cat, desc, keywords = [], tip = '') =>
  ({ harness, cmd, cat, desc, tip, keywords, surface: 'CLI', tier: 'All plans' });

const COMMANDS = [
  command('claude', '/context [all]', 'context', 'Shows what fills the context window.', ['context full'], 'Run /clear or /compact when it is near the limit.'),
  command('claude', '/compact [instructions]', 'context', 'Summarises the conversation.', ['save tokens', 'context full']),
  command('claude', '/clear', 'context', 'Starts a new conversation.', ['reset']),
  command('claude', '/rewind', 'context', 'Restores code and chat to an earlier point.', ['undo', 'roll back']),
  command('claude', '/resume [session]', 'context', 'Reopens an earlier conversation.', ['continue']),
  command('claude', '/plan [open|desc]', 'planning', 'Writes a plan before editing.'),
  command('claude', '/code-review [effort]', 'planning', 'Checks the current diff for bugs.'),
  command('claude', '/model [name]', 'config-updates', 'Changes the active model.', ['switch model']),
  command('antigravity', '/plan', 'planning', 'Drafts a plan.'),
  command('antigravity', '/grill-me', 'planning', 'Asks clarifying questions.', ['interview me']),
  command('antigravity', '/swarm', 'multi-agent', 'Splits a task across parallel workers.', ['run in parallel']),
  command('antigravity', '/boost', 'multi-agent', 'Works on one hard problem.', ['hard bug'])
];

const options = {
  harnesses: { claude: { name: 'Claude Code', short: 'Claude Code' }, antigravity: { name: 'Google Antigravity', short: 'Antigravity' } },
  categoryLabels: { context: 'Context & Session' }
};
const find = query => searchCommands(COMMANDS, query, options).map(c => `${c.harness} ${c.cmd.split(' ')[0]}`);

for (const [query, expected] of [
  ['roll back', 'claude /rewind'],
  ['run in parallel', 'antigravity /swarm'],
  ['code review', 'claude /code-review'],
  ['save tokens', 'claude /compact'],
  ['context full', 'claude /context'],
  ['switch model', 'claude /model'],
  ['hard bug', 'antigravity /boost'],
  ['interview me', 'antigravity /grill-me'],
  ['resume session', 'claude /resume'],
  ['plan claude', 'claude /plan']
]) {
  test(`"${query}" finds ${expected} first`, () => assert.equal(find(query)[0], expected));
}

test('a name match ranks above commands that only mention the word', () => {
  assert.deepEqual(find('/clear'), ['claude /clear', 'claude /context']);
});

test('every query word has to match', () => assert.deepEqual(find('plan zebra'), []));

test('related word forms match', () => {
  assert.equal(find('sessions')[0], 'claude /resume');
  assert.equal(find('compacting')[0], 'claude /compact');
});

test('an empty or punctuation-only query keeps every command in its original order', () => {
  assert.deepEqual(searchCommands(COMMANDS, '  ', options), COMMANDS);
  assert.deepEqual(searchCommands(COMMANDS, '/', options), COMMANDS);
});

test('commands without keywords can still be searched', () => {
  const { keywords, ...bare } = COMMANDS[3];
  assert.equal(searchCommands([bare], 'earlier point', options).length, 1);
});

test('matchesAllWords matches words in any order', () => {
  assert.ok(matchesAllWords('Verification-First Research & Decision Brief', 'research verification'));
  assert.ok(!matchesAllWords('Verification-First Research', 'research swarm'));
});
