const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const read = file => fs.readFileSync(file, 'utf8');
const markup = read('_includes/nav.html');
const css = read('assets/css/jaack-site.css').replace(/\/\*[\s\S]*?\*\//g, '');
const pkg = JSON.parse(read('package.json'));
const supported = String.raw`@supports selector\(:popover-open\)`;
const fallback = String.raw`@supports not selector\(:popover-open\)`;
const compact = String.raw`@media \(max-width: 979\.98px\)`;

function* files(dir) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const file = path.join(dir, entry.name);
    if (entry.isDirectory()) yield* files(file);
    else if (entry.isFile()) yield file;
  }
}

const menu = () => markup.match(/<button\b[^>]*class="nav-menu-toggle"[^>]*>/)?.[0] ?? '';

test('US-1: the compact Menu invokes the auto popover natively', () => {
  assert.match(markup, /<div\b[^>]*id="site-menu"[^>]*\bpopover(?=\s|>)[^>]*>/);
  assert.match(menu(), /\bpopovertarget="site-menu"/);
});

test('US-2: compact rules share one measured CSS breakpoint and require support', () => {
  assert.equal((css.match(new RegExp(compact, 'g')) ?? []).length, 1);
  assert.match(css, new RegExp(`${compact}\\s*\\{\\s*${supported}\\s*\\{`));
});

test('US-3: desktop renders the row contents inline and hides the Menu button', () => {
  assert.match(css, /nav\.site-nav \.nav-row\[popover\]\s*\{[^}]*display:\s*contents;[^}]*position:\s*static;[^}]*inset:\s*auto;/);
  assert.match(css, /nav\.site-nav \.nav-menu-toggle\s*\{\s*display:\s*none;\s*\}/);
  assert.match(css, /nav\.site-nav \.nav-row\[popover\]:where\(:popover-open\)\s*\{[^}]*position:\s*fixed;[^}]*background:\s*transparent;[^}]*pointer-events:\s*none;/);
});

test('US-4: the named Menu button relies on browser-owned accessibility state', () => {
  assert.match(menu(), /\bpopovertarget="site-menu"/);
  assert.doesNotMatch(menu(), /\baria-(?:expanded|controls)=/);
  assert.match(markup, /<span class="lang-en" lang="en">Menu<\/span><span class="lang-it" lang="it">Menu<\/span>/);
});

test('US-5: entry and exit get a discrete 200ms fade with a reduced-motion override', () => {
  assert.match(css, /@starting-style\s*\{\s*nav\.site-nav \.nav-row\[popover\]:popover-open\s*\{\s*opacity:\s*0;/);
  assert.match(css, /transition:\s*opacity var\(--jk-d-2\) var\(--jk-ease-out\),\s*overlay var\(--jk-d-2\) allow-discrete,\s*display var\(--jk-d-2\) allow-discrete;/);
  assert.match(css, /@media \(prefers-reduced-motion: reduce\)\s*\{\s*nav\.site-nav \.nav-row\[popover\]\s*\{\s*transition(?:-duration)?:\s*(?:none|0ms);/);
});

test('US-6: the unsupported browser keeps a wrapping fallback', () => {
  assert.match(css, new RegExp(`${fallback}\\s*\\{\\s*:root\\s*\\{\\s*--jk-bar-h:\\s*104px;`));
  assert.match(css, new RegExp(`${fallback}\\s*\\{\\s*@media \\(max-width: 480px\\)\\s*\\{\\s*:root\\s*\\{\\s*--jk-bar-h:\\s*192px;`));
  assert.match(css, /nav\.site-nav \.nav-row\[popover\]\s*\{\s*align-items:\s*flex-start;\s*flex-wrap:\s*wrap;/);
});

test('US-7: the old site-menu JS and all entry points are gone', () => {
  assert.ok(!fs.existsSync('assets/js/nav-menu.js'));
  assert.doesNotMatch(pkg.scripts.check, /assets\/js\/nav-menu\.js/);
  assert.match(pkg.scripts.check, /node --check moxie\/nav-menu\.js/);
  assert.match(pkg.scripts.test, /tests\/popover-menu\.test\.cjs/);
  for (const dir of ['_layouts', '_includes', 'assets']) {
    for (const file of files(dir)) assert.ok(!fs.readFileSync(file).includes('assets/js/nav-menu.js'), file);
  }
  assert.doesNotMatch(css, /nav\.site-nav[^{}]*\.(?:is-compact|has-menu|is-menu-open|is-menu-closing|is-measuring)\b/);
});
