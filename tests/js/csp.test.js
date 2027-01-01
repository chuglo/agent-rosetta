import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

const html = readFileSync(new URL('../../index.html', import.meta.url), 'utf8');
const policy = html.match(/http-equiv="Content-Security-Policy" content="([^"]+)"/)[1];
const directives = Object.fromEntries(policy.split('; ').map(d => [d.split(' ')[0], d.split(' ').slice(1)]));
const hashesOf = tag => [...html.matchAll(new RegExp(`<${tag}>([\\s\\S]*?)</${tag}>`, 'g'))]
  .map(([, text]) => `'sha256-${createHash('sha256').update(text).digest('base64')}'`);

test('the policy allows exactly the inline script and style in the page', () => {
  assert.deepEqual(directives['script-src'], ["'self'", ...hashesOf('script')]);
  assert.deepEqual(directives['style-src'], ["'self'", ...hashesOf('style')]);
});

test('the page loads scripts and styles only from this site', () => {
  for (const [, url] of html.matchAll(/<(?:script[^>]* src|link rel="stylesheet" href)="([^"]+)"/g)) assert.match(url, /^\.\//);
});
