const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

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

const closeScript = 'assets/js/popover-close-on-link.js';

test('P1-a: only the site nav layout loads the deferred link-close script', () => {
  assert.ok(fs.existsSync(closeScript), closeScript);
  assert.ok(!fs.existsSync('assets/js/nav-menu.js'));
  assert.ok(pkg.scripts.check.split(' && ').includes(`node --check ${closeScript}`));
  for (const file of files('_layouts')) {
    const layout = read(file);
    const includesNav = /{%\s*include nav\.html\s*%}/.test(layout);
    const deferredScript = /<script src="\{\{ '\/assets\/js\/popover-close-on-link\.js' \| relative_url \}\}" defer><\/script>/;
    assert.equal(layout.includes(closeScript), includesNav, file);
    assert.equal(deferredScript.test(layout), includesNav, file);
  }
});

function closeOnLink({ open = true, supported = true, menuExists = true } = {}) {
  let handler;
  let closeCount = 0;
  const row = {
    addEventListener(type, callback) {
      assert.equal(type, 'click');
      handler = callback;
    },
    matches(selector) {
      assert.equal(selector, ':popover-open');
      assert.ok(supported, 'unsupported browsers must not evaluate :popover-open');
      return open;
    },
    ...(supported && { hidePopover() { closeCount++; } })
  };
  const document = { getElementById(id) {
    assert.equal(id, 'site-menu');
    return menuExists ? row : null;
  } };
  vm.runInNewContext(read(closeScript), { document });
  return {
    click(link) {
      handler.call(row, { target: { closest(selector) {
        assert.equal(selector, 'a[href]');
        return link;
      } } });
    },
    closed: () => closeCount
  };
}

test('P1-a: a nested link click closes the open popover, but a language button does not', () => {
  const menu = closeOnLink();
  menu.click(null);
  assert.equal(menu.closed(), 0);
  menu.click({ href: '/#contact' });
  assert.equal(menu.closed(), 1);
});

test('P1-a: desktop, missing menu and browsers without hidePopover are harmless', () => {
  const link = { href: '/#contact' };
  const desktop = closeOnLink({ open: false });
  desktop.click(link);
  assert.equal(desktop.closed(), 0);
  const fallback = closeOnLink({ supported: false });
  assert.doesNotThrow(() => fallback.click(link));
  assert.doesNotThrow(() => closeOnLink({ menuExists: false }));
});

const narrowPopoverCss = () => css.match(
  /@media \(max-width: 359\.98px\)\s*\{\s*@supports selector\(:popover-open\)\s*\{([\s\S]*?)\n  \}\s*\n\}/
)?.[1] ?? '';

test('P1-b: native popover bar uses the approved two rows below 360px', () => {
  const narrow = narrowPopoverCss().replace(/\s+/g, ' ');
  for (const rule of [
    'nav.site-nav.jk-top { flex-wrap: wrap; row-gap: var(--jk-s1); column-gap: var(--jk-s2); padding-left: var(--jk-s5); padding-right: var(--jk-s5); --r: var(--jk-r-l); }',
    'nav.site-nav .jk-mark { order: 1; }',
    'nav.site-nav .nav-menu-toggle { order: 2; margin-left: auto; }',
    'nav.site-nav [data-jk-theme-switch] { order: 3; flex: 0 0 100%; display: flex; justify-content: center; margin: 0; }',
    'nav.site-nav [data-jk-theme-switch] .jk-thsw { width: auto; }'
  ]) assert.ok(narrow.includes(rule), rule);
});

test('P1-b: only below 360px without CSS anchors does the sheet use the two-row fixed offset', () => {
  assert.match(narrowPopoverCss(), /@supports not \(\(anchor-name: --site-nav\) and \(top: anchor\(--site-nav bottom\)\)\)\s*\{\s*nav\.site-nav \.nav-row\[popover\]\s*\{\s*top: calc\(max\(8px, env\(safe-area-inset-top\)\) \+ 112px\);\s*\}\s*\}/);
});

test('P2: the sheet leaves bottom clearance below 360px with or without CSS anchors', () => {
  const narrow = narrowPopoverCss();
  const cap = 'max-height: calc(100dvh - max(8px, env(safe-area-inset-top)) - 120px);';
  const shared = narrow.split('@supports not')[0];
  assert.match(shared, /nav\.site-nav \.nav-row\[popover\]\s*\{\s*max-height: calc\(100dvh - max\(8px, env\(safe-area-inset-top\)\) - 120px\);\s*\}/);
  assert.equal(css.split(cap).length - 1, 1);

  const baseCap = 'max-height: calc(100dvh - 90px);';
  assert.equal(css.split(baseCap).length - 1, 1);
  assert.ok(!narrow.includes(baseCap));
  const baseCompact = css.slice(css.indexOf('@media (max-width: 979.98px)'), css.indexOf('@media (max-width: 359.98px)'));
  assert.match(baseCompact, /nav\.site-nav \.nav-row\[popover\]\s*\{[^}]*max-height: calc\(100dvh - 90px\);/);
});
