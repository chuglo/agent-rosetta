import assert from 'node:assert/strict';
import { test } from 'node:test';
import { fromHash, ROUTE_DEFAULTS, toHash } from '../../js/route.js';

const allowed = {
  activeTab: ['commands', 'changes', 'matrix'],
  selectedHarness: ['all', 'claude'],
  selectedTaskShape: ['hard-problem'],
  selectedCommand: ['/plan [open|desc]'],
  selectedChange: ['chg-one']
};

test('the default view has an empty hash', () => assert.equal(toHash(ROUTE_DEFAULTS), ''));

test('state survives a round trip', () => {
  const state = {
    activeTab: 'matrix',
    selectedHarness: 'claude',
    selectedTaskShape: 'hard-problem',
    selectedCommand: '/plan [open|desc]',
    selectedChange: 'chg-one',
    searchQuery: '/plan & <b>'
  };
  assert.deepEqual(fromHash(toHash(state), allowed), state);
});

test('unknown values fall back to the defaults', () => {
  assert.deepEqual(fromHash('#tab=nope&harness=nope&task=nope', allowed), ROUTE_DEFAULTS);
});

test('the link format published in feed.xml opens that change', () => {
  assert.deepEqual(fromHash('#tab=changes&change=chg-one', allowed), { ...ROUTE_DEFAULTS, activeTab: 'changes', selectedChange: 'chg-one' });
});
