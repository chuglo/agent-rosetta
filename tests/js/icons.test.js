import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import { test } from 'node:test';
import vm from 'node:vm';

const root = new URL('../../', import.meta.url);
const read = path => readFileSync(new URL(path, root), 'utf8');
const filesIn = (folder, extension) => readdirSync(new URL(folder, root)).filter(f => f.endsWith(extension)).map(f => folder + f);

function vendoredIcons() {
  const page = {};
  page.self = page;
  vm.runInNewContext(read('js/vendor/lucide.min.js'), page);
  return page.lucide.icons;
}

const sources = ['index.html', ...filesIn('js/', '.js'), ...filesIn('js/views/', '.js')].map(read);
const literals = sources.flatMap(s => [...s.matchAll(/data-lucide="([a-z0-9-]+)"/g)].map(m => m[1]));
const expressions = sources.flatMap(s => [...s.matchAll(/data-lucide="\$\{([^}]*)\}"|(?<!function )\bicon\(([^,)]*),/g)].map(m => m[1] ?? m[2]));
const quoted = expression => [...expression.matchAll(/'([^']*)'/g)].map(m => m[1]);

function iconsInData(value) {
  if (value === null || typeof value !== 'object') return [];
  return Object.entries(value).flatMap(([key, child]) => (key === 'icon' ? [child] : iconsInData(child)));
}

const used = new Set([
  ...literals,
  ...expressions.flatMap(quoted),
  ...filesIn('data/', '.json').flatMap(f => iconsInData(JSON.parse(read(f))))
]);

// A name passed through a variable would escape the next test. `esc(name)` is inside icon() itself.
test('every icon name is written where it is used, or comes from an icon field in data/', () => {
  assert.deepEqual(expressions.filter(e => !quoted(e).length && !e.endsWith('.icon') && e !== 'esc(name)'), []);
});

// Lucide only logs a warning for an unknown name, so the page would quietly lose the icon.
test('every icon the site uses exists in the vendored Lucide', () => {
  const icons = vendoredIcons();
  const exists = name => name.split('-').map(part => part[0].toUpperCase() + part.slice(1)).join('') in icons;
  for (const known of ['moon', 'search', 'copy', 'compass']) assert.ok(used.has(known), `${known} was not collected`);
  assert.deepEqual([...used].filter(name => !exists(name)), []);
});
