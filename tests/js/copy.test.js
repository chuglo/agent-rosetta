import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { renderCommandsView } from '../../js/views/commands.js';
import { renderRecommender } from '../../js/views/recommender.js';

const read = name => JSON.parse(readFileSync(new URL(`../../data/${name}.json`, import.meta.url), 'utf8'));
const harnesses = read('harnesses');
const commands = read('commands');
const taskShapes = read('task_shapes');

const leads = (shown, copied) => shown === copied || shown.startsWith(`${copied} `);

// Every copy button with the command displayed for it: its own label, or the nearest <code> before it.
function copyButtons(html) {
  return [...html.matchAll(/<button[^>]*data-action="copy"[^>]*data-copy="([^"]*)"[^>]*>([\s\S]*?)<\/button>/g)].map(match => {
    const label = match[2].match(/<span>([^<]*)<\/span>/)?.[1];
    const before = [...html.slice(0, match.index).matchAll(/<code[^>]*>([^<]*)<\/code>/g)].at(-1)?.[1];
    return { copied: match[1], shown: label ?? before };
  });
}

test('a command card copies the leading part of the command it shows', () => {
  const buttons = copyButtons(renderCommandsView({ harnesses, commands }, { selectedHarness: 'all', selectedCategory: 'all', searchQuery: '' }, 0));
  assert.equal(buttons.length, commands.length);
  for (const { copied, shown } of buttons) assert.ok(leads(shown, copied), `${shown} copies ${copied}`);
});

test('a task pick copies the leading part of the command shown next to the button', () => {
  for (const shape of taskShapes) {
    const html = renderRecommender({ harnesses, taskShapes }, { selectedTaskShape: shape.id });
    for (const { copied, shown } of copyButtons(html)) assert.ok(leads(shown, copied), `${shape.id}: ${shown} copies ${copied}`);
  }
});

test('a pick that says there is no command offers nothing to copy', () => {
  for (const shape of taskShapes) {
    for (const [id, pick] of Object.entries(shape.picks)) {
      if (/^no /i.test(pick.cmd)) assert.deepEqual(pick.commands, [], `${shape.id}.${id}`);
    }
  }
});
