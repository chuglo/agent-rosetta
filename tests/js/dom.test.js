import assert from 'node:assert/strict';
import { test } from 'node:test';
import { commandOnly, externalLink, httpsUrl, rich } from '../../js/dom.js';

test('commandOnly drops argument placeholders', () => {
  for (const [input, expected] of [
    ['/btw <question>', '/btw'],
    ['/plan [open|desc]', '/plan'],
    ['/memory show|reload', '/memory'],
    ['/chat save|resume <tag>', '/chat'],
    ['/commands reload', '/commands reload'],
    ['/rewind', '/rewind']
  ]) assert.equal(commandOnly(input), expected);
});

test('only https links are allowed', () => {
  for (const url of ['javascript:alert(1)', 'http://example.com', 'data:text/html,x', '//example.com', '', undefined]) assert.equal(httpsUrl(url), null);
  assert.equal(httpsUrl('https://example.com/a'), 'https://example.com/a');
  assert.ok(!externalLink('javascript:alert(1)', 'x').includes('href'));
});

test('links that disguise their host are not rendered', () => {
  for (const url of ["https://cursor.com'@evil.example/x", 'https://cursor.com@evil.example/', 'https://:pw@evil.example/', 'https://cursor.com:8443/']) {
    assert.equal(httpsUrl(url), null, url);
    assert.ok(!externalLink(url, 'x').includes('href'), url);
  }
});

test('rich renders inline markup and escapes everything else', () => {
  assert.equal(rich('Use `/a <b>` **now** or *later*'), 'Use <code class="mono">/a &lt;b&gt;</code> <strong>now</strong> or <em>later</em>');
  assert.equal(rich('<img src=x> `.cursor/rules/*.mdc`'), '&lt;img src=x&gt; <code class="mono">.cursor/rules/*.mdc</code>');
});
