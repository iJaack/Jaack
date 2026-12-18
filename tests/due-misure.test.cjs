// Pattern 17 «Due misure» (Designer spec 1.0, 2026-11-28) — written first, red until implemented.
//
// User stories (acceptance criteria are the assertions below; ids are in the test names):
//   US-1  As a reader of a long article, I see the title at 57/70 (43/56 below 600px), so the title is one stable size.
//   US-2  As a reader, I read the body at 21/28 (18/28 below 600px) on a 25.5em measure, so lines stay comfortable.
//   US-3  As a reader, I see h2 in true small caps at the text size, so sections are marked by white space, not by size.
//   US-4  As a reader, I see h3 (and any h4) in italic at the text size, so the hierarchy needs no third size.
//   US-5  As a reader, apparatus (date, reading time, captions, margin notes, rail, note meta) is 13/28 in the sans.
//   US-6  As the site owner, the small sizes 12.5/13/14 become one 13px through an override in jaack-site.css only;
//         the vendored jaack-design copy stays byte-identical to its MANIFEST.
//   US-7  As a reader of /notes/ entries, I get the same measures and the same h2/h3 as in articles.
//   US-8  As the site owner, the reading column has at most three computed font sizes (57/21/13, 43/18/13 below 600px).
//   US-10 As a reader on a laptop, wide story figures never run past the right edge of the viewport (1000-1300px, 1440, 1920, 2560),
//         with overlay or classic scrollbars, in Carta and Ombra.
//   US-9  Guards (green now, must stay green): code 14/22, related h2 24/28, headings stay headings with working
//         ToC anchors, ink colour on h2/h3 in both themes, no horizontal overflow.
//
// Fixtures are real published pages (no new content):
//   ARTICLE      long article with h2, h3, figcaptions, ToC and related block
//   ARTICLE_B    long article with h2, many h3, a blockquote and related block
//   CODE_ARTICLE article with a <pre> block and related block
//   NOTE_H2      /notes/ entry with h2 and a blockquote;  NOTE_H3  /notes/ entry with an h3
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const http = require('node:http');
const fs = require('node:fs/promises');
const crypto = require('node:crypto');
const path = require('node:path');
const { chromium } = require('playwright');

const root = path.resolve(__dirname, '../_site');
let server, browser, base;
before(async () => {
  server = http.createServer(async (req, res) => {
    try {
      let file = path.resolve(root, '.' + decodeURIComponent(new URL(req.url, 'http://local').pathname));
      if (!file.startsWith(root + path.sep) && file !== root) throw new Error('Outside site');
      if ((await fs.stat(file)).isDirectory()) file = path.join(file, 'index.html');
      const types = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.woff2': 'font/woff2', '.svg': 'image/svg+xml' };
      res.setHeader('Content-Type', types[path.extname(file)] || 'application/octet-stream');
      res.end(await fs.readFile(file));
    } catch { res.writeHead(404); res.end(); }
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  base = `http://127.0.0.1:${server.address().port}`;
  browser = await chromium.launch();
});
after(async () => {
  await browser?.close();
  await new Promise(resolve => server ? server.close(resolve) : resolve());
});

const ARTICLE = '/homescreen-2020-apple-watch-en/';
const ARTICLE_B = '/maintenance-layer/';
const CODE_ARTICLE = '/configurare-pinning-pinata-ipfs-en/';
const NOTE_H2 = '/banking-the-unbankable-how-to-make-crypto-really-go-mainstream/';
const NOTE_H3 = '/high-throughput-chains-with-low-infra-costs/';

// Breakpoint from the spec: max-width 599px is "small" (Duo closed 466, phones); 600 and up is "large".
const WIDTHS = [390, 466, 599, 600, 669, 1100, 1440, 1920, 2560];
const small = width => width <= 599;
const spec = width => small(width)
  ? { title: [43, 56], body: [18, 28], sizes: [13, 18, 43] }
  : { title: [57, 70], body: [21, 28], sizes: [13, 21, 57] };

// Device geometry from the spec: Duo closed 466x678, Duo open 669x951; everything else 900px tall.
const heightFor = width => (width === 466 ? 678 : width === 669 ? 951 : 900);
async function open(route, width, query = '?theme=light') {
  const page = await browser.newPage({ viewport: { width, height: heightFor(width) } });
  const response = await page.goto(base + route + query);
  assert.equal(response.status(), 200, `${route} must exist in the built site`);
  await page.evaluate(() => document.fonts.ready);
  return page;
}
const px = value => parseFloat(value);
const near = (a, b, eps = 0.5) => Math.abs(px(a) - b) <= eps;

// Computed facts about the visible elements that match a selector.
function facts(page, selector, limit = 50) {
  return page.locator(selector).evaluateAll((nodes, limit) => nodes
    .filter(node => node.getClientRects().length && getComputedStyle(node).visibility !== 'hidden')
    .slice(0, limit)
    .map(node => {
      const s = getComputedStyle(node);
      return { tag: node.tagName, cls: String(node.className || ''), text: node.textContent.trim().replace(/\s+/g, ' ').slice(0, 40),
        size: s.fontSize, leading: s.lineHeight, weight: s.fontWeight, style: s.fontStyle, family: s.fontFamily,
        caps: s.fontVariantCaps, features: s.fontFeatureSettings, synthesis: s.fontSynthesis, spacing: s.letterSpacing,
        transform: s.textTransform, color: s.color, top: s.marginTop, bottom: s.marginBottom, width: node.getBoundingClientRect().width };
    }), limit);
}
const label = (route, width, f) => `${route} @${width}px ${f.tag}${f.cls ? '.' + f.cls.split(' ')[0] : ''} "${f.text}"`;

// ---------------------------------------------------------------- US-1 title
for (const route of [ARTICLE, ARTICLE_B, CODE_ARTICLE]) {
  test(`US-1 article title is 57/70, and 43/56 up to 599px (${route})`, async () => {
    const failures = [];
    for (const width of WIDTHS) {
      const page = await open(route, width);
      try {
        const [title] = await facts(page, '.post > .title');
        assert.ok(title, `${route} @${width}px: title not found`);
        const [size, leading] = spec(width).title;
        if (!near(title.size, size, 0.01)) failures.push(`${route} @${width}px title font-size: expected ${size}px, got ${title.size}`);
        if (!near(title.leading, leading, 0.01)) failures.push(`${route} @${width}px title line-height: expected ${leading}px, got ${title.leading}`);
      } finally { await page.close(); }
    }
    assert.deepEqual(failures, []);
  });
}

// ---------------------------------------------------------------- US-2 body
for (const route of [ARTICLE, ARTICLE_B, CODE_ARTICLE]) {
  test(`US-2 article body, lists and quotes are 21/28, and 18/28 up to 599px (${route})`, async () => {
    const failures = [];
    for (const width of WIDTHS) {
      const page = await open(route, width);
      try {
        const [size, leading] = spec(width).body;
        const items = [
          ...await facts(page, '.story .prose'),
          ...await facts(page, '.story .prose > p', 6),
          ...await facts(page, '.story .prose li', 4),
          ...await facts(page, '.story .prose blockquote', 2)];
        assert.ok(items.length > 2, `${route} @${width}px: no body text found`);
        for (const f of items) {
          if (!near(f.size, size, 0.01)) failures.push(`${label(route, width, f)} font-size: expected ${size}px, got ${f.size}`);
          if (!near(f.leading, leading, 0.01)) failures.push(`${label(route, width, f)} line-height: expected ${leading}px, got ${f.leading}`);
        }
      } finally { await page.close(); }
    }
    assert.deepEqual(failures, []);
  });
}

// Spec section 4 table: "misura 25,5em" (= 535.5px at 21px). Checked only where the story grid applies (1100px and up);
// below that the column is the full page width by existing design, and from 1920px the story grid fixes a 640px track.
// See PR notes: this row is the one most open to waiver.
test('US-2 body measure is 25.5em of the 21px text at 1100 and 1440px', async () => {
  const failures = [];
  for (const width of [1100, 1440]) {
    const page = await open(ARTICLE, width);
    try {
      const paragraphs = (await facts(page, '.story .prose > p', 20)).filter(f => f.text).slice(0, 4);
      assert.ok(paragraphs.length, `@${width}px no paragraphs`);
      for (const f of paragraphs) {
        if (Math.abs(f.width - 25.5 * 21) > 1) failures.push(`${label(ARTICLE, width, f)} width: expected ${25.5 * 21}px (25.5em x 21px), got ${f.width}px`);
      }
    } finally { await page.close(); }
  }
  assert.deepEqual(failures, []);
});

// ---------------------------------------------------------------- US-3 / US-4 headings
function headingChecks(route, width, kind, items) {
  const failures = [];
  const [bodySize, bodyLeading] = spec(width).body;
  const em = bodySize;
  for (const f of items) {
    const where = label(route, width, f);
    if (!near(f.size, bodySize, 0.01)) failures.push(`${where} font-size: expected ${bodySize}px (text measure), got ${f.size}`);
    if (!near(f.leading, bodyLeading, 0.01)) failures.push(`${where} line-height: expected ${bodyLeading}px, got ${f.leading}`);
    if (f.style !== (kind === 'h2' ? 'normal' : 'italic')) failures.push(`${where} font-style: expected ${kind === 'h2' ? 'normal' : 'italic'}, got ${f.style}`);
    if (f.synthesis !== 'none') failures.push(`${where} font-synthesis: expected none, got ${f.synthesis}`);
    if (f.transform !== 'none') failures.push(`${where} text-transform: expected none, got ${f.transform}`);
    if (!near(f.bottom, 0, 0.01)) failures.push(`${where} margin-bottom: expected 0px, got ${f.bottom}`);
    if (kind === 'h2') {
      if (f.weight !== '500') failures.push(`${where} font-weight: expected 500, got ${f.weight}`);
      const smallCaps = f.caps === 'all-small-caps' || (/"smcp"/.test(f.features) && /"c2sc"/.test(f.features));
      if (!smallCaps) failures.push(`${where} small caps: expected font-variant-caps all-small-caps (or smcp+c2sc), got caps=${f.caps} features=${f.features}`);
      if (!near(f.spacing, 0.05 * em, 0.06)) failures.push(`${where} letter-spacing: expected ${0.05 * em}px (0.05em), got ${f.spacing}`);
      if (!near(f.top, 56, 0.01)) failures.push(`${where} margin-top: expected 56px (2 x 28), got ${f.top}`);
    } else {
      if (f.weight !== '400') failures.push(`${where} font-weight: expected 400 (the italic subset has no 500), got ${f.weight}`);
      if (f.spacing !== 'normal' && px(f.spacing) !== 0) failures.push(`${where} letter-spacing: expected normal, got ${f.spacing}`);
      if (!near(f.top, 28, 0.01)) failures.push(`${where} margin-top: expected 28px (1 x 28), got ${f.top}`);
    }
  }
  return failures;
}

const headingCases = [
  ['US-3', 'h2', ARTICLE, '.story .prose h2'], ['US-3', 'h2', ARTICLE_B, '.story .prose h2'], ['US-7', 'h2', NOTE_H2, '.note-body h2'],
  ['US-4', 'h3', ARTICLE, '.story .prose h3'], ['US-4', 'h3', ARTICLE_B, '.story .prose h3'], ['US-7', 'h3', NOTE_H3, '.note-body h3']];
for (const [story, kind, route, selector] of headingCases) {
  test(`${story} ${kind} is ${kind === 'h2' ? 'small caps 500, 0.05em tracking, 56px above' : 'italic 400, 28px above'}, at the text measure (${route})`, async () => {
    const failures = [];
    for (const width of [390, 466, 599, 600, 669, 1440, 2560]) {
      const page = await open(route, width);
      try {
        const items = await facts(page, selector, 2);
        assert.ok(items.length, `${route} @${width}px: no ${selector} found`);
        failures.push(...headingChecks(route, width, kind, items));
      } finally { await page.close(); }
    }
    assert.deepEqual(failures, []);
  });
}

for (const [route, selector] of [[ARTICLE, '.story .prose h3'], [NOTE_H3, '.note-body h3']]) {
  test(`US-4 h3 uses the reading serif, not the sans (${route})`, async () => {
    const failures = [];
    for (const width of [466, 1440]) {
      const page = await open(route, width);
      try {
        const [body] = await facts(page, route === ARTICLE ? '.story .prose > p' : '.note-body > p', 1);
        for (const h of await facts(page, selector, 3)) {
          if (h.family !== body.family) failures.push(`${label(route, width, h)} font-family: expected the body serif (${body.family}), got ${h.family}`);
        }
      } finally { await page.close(); }
    }
    assert.deepEqual(failures, []);
  });
}

// Spec section 4: there is no fourth measure; an h4 renders like an h3 (italic at the text measure).
test('US-4 an h4 in the reading column renders like an h3 (italic, text measure, no fourth size)', async () => {
  const failures = [];
  for (const width of [466, 1440]) {
    const page = await open(ARTICLE, width);
    try {
      const items = await facts(page, '.story .prose h4', 2);
      assert.ok(items.length, `${ARTICLE} @${width}px: fixture has no h4`);
      const [bodySize, bodyLeading] = spec(width).body;
      for (const f of items) {
        if (!near(f.size, bodySize, 0.01)) failures.push(`${label(ARTICLE, width, f)} font-size: expected ${bodySize}px, got ${f.size}`);
        if (!near(f.leading, bodyLeading, 0.01)) failures.push(`${label(ARTICLE, width, f)} line-height: expected ${bodyLeading}px, got ${f.leading}`);
        if (f.style !== 'italic') failures.push(`${label(ARTICLE, width, f)} font-style: expected italic, got ${f.style}`);
      }
    } finally { await page.close(); }
  }
  assert.deepEqual(failures, []);
});

// Spec: "h2 in maiuscoletto vero di Source Serif 4". Newsreader (the vendored face today) has no smcp/c2sc in its subset.
test('US-3 h2 is set in Source Serif 4, the face that ships smcp and c2sc', async () => {
  const page = await open(ARTICLE, 1440);
  try {
    const [h2] = await facts(page, '.story .prose h2', 1);
    assert.match(h2.family, /^"?Source Serif 4"?/, `h2 font-family: expected Source Serif 4 first, got ${h2.family}`);
    const loaded = await page.evaluate(() => document.fonts.check('500 21px "Source Serif 4"', 'Hxn') &&
      [...document.fonts].some(face => face.family.replace(/"/g, '') === 'Source Serif 4' && face.status === 'loaded' && face.style === 'normal'));
    assert.ok(loaded, 'the Source Serif 4 roman face must be declared and loaded on the page');
  } finally { await page.close(); }
});

// True small caps, not synthesised: with font-synthesis none a face without smcp/c2sc would render plain lowercase.
for (const width of [466, 1440]) {
  test(`US-3 h2 renders true small caps (smcp for lowercase, c2sc for capitals) at ${width}px`, async () => {
    const page = await open(ARTICLE, width);
    try {
      await page.evaluate(async () => {
        const s = getComputedStyle(document.querySelector('.story .prose h2'));
        await document.fonts.load(`${s.fontWeight} ${s.fontSize} ${s.fontFamily}`, 'Hxn');
        await document.fonts.ready;
      });
      const m = await page.evaluate(() => {
        const host = document.querySelector('.story .prose');
        const width = (text, plain) => {
          const h = document.createElement('h2');
          h.textContent = text;
          h.style.cssText = 'display:inline-block;position:absolute;visibility:hidden;white-space:nowrap;margin:0;' +
            (plain ? 'font-variant-caps:normal;font-feature-settings:normal;' : '');
          host.appendChild(h);
          const w = h.getBoundingClientRect().width;
          h.remove();
          return w;
        };
        return { lowerSc: width('hxnhxnhxn', false), lowerPlain: width('hxnhxnhxn', true),
          capsSc: width('HXNHXNHXN', false), capsPlain: width('HXNHXNHXN', true) };
      });
      assert.ok(m.lowerSc > m.lowerPlain * 1.05,
        `smcp: lowercase must render as small capitals, wider than lowercase; small-caps width ${m.lowerSc.toFixed(1)}px vs plain ${m.lowerPlain.toFixed(1)}px`);
      assert.ok(m.capsSc < m.capsPlain * 0.97,
        `c2sc: capitals must render as small capitals, narrower than capitals; small-caps width ${m.capsSc.toFixed(1)}px vs plain ${m.capsPlain.toFixed(1)}px`);
    } finally { await page.close(); }
  });
}

test('US-3/US-4 h2 and h3 use the ink colour, never the accent, in both themes', async () => {
  const failures = [];
  for (const theme of ['light', 'dark']) {
    for (const [route, selector] of [[ARTICLE, '.story .prose :is(h2, h3)'], [NOTE_H2, '.note-body h2'], [NOTE_H3, '.note-body h3']]) {
      const page = await open(route, 1440, `?theme=${theme}`);
      try {
        await page.waitForFunction(t => document.documentElement.dataset.theme === t, theme);
        const out = await page.evaluate(selector => {
          const probe = name => { const e = document.createElement('i'); e.style.color = `var(${name})`; document.body.appendChild(e); const c = getComputedStyle(e).color; e.remove(); return c; };
          const ink = probe('--jk-ink'), accent = probe('--jk-accent'), accentText = probe('--jk-accent-text');
          return { ink, accent, accentText, colors: [...document.querySelectorAll(selector)].map(n => getComputedStyle(n).color) };
        }, selector);
        assert.ok(out.colors.length, `${route}: no headings`);
        for (const c of out.colors) {
          if (c !== out.ink) failures.push(`${route} ${theme}: heading colour expected --jk-ink ${out.ink}, got ${c}`);
          if (c === out.accent || c === out.accentText) failures.push(`${route} ${theme}: heading must not use the accent`);
        }
      } finally { await page.close(); }
    }
  }
  assert.deepEqual(failures, []);
});

// ---------------------------------------------------------------- US-5 apparatus
test('US-5 article apparatus (date, rail, ToC, margin notes, captions) is 13/28 sans', async () => {
  const failures = [];
  const cases = [
    [466, ['.post > .date', '.story .prose figcaption']],
    [669, ['.post > .date', '.story .prose figcaption']],
    [1440, ['.story-rail .post-meta', '.story-toc p', '.story-toc a', '.story-notes', '.story .prose figcaption']]];
  for (const [width, selectors] of cases) {
    const page = await open(ARTICLE, width);
    try {
      for (const selector of selectors) {
        const items = await facts(page, selector, 3);
        if (!items.length) { failures.push(`${ARTICLE} @${width}px: nothing visible for ${selector}`); continue; }
        for (const f of items) {
          if (!near(f.size, 13, 0.01)) failures.push(`${label(ARTICLE, width, f)} [${selector}] font-size: expected 13px, got ${f.size}`);
          // ToC links keep their own row geometry (7px tap padding); only their size is pinned.
          if (selector !== '.story-toc a' && !near(f.leading, 28, 0.01)) failures.push(`${label(ARTICLE, width, f)} [${selector}] line-height: expected 28px, got ${f.leading}`);
        }
      }
    } finally { await page.close(); }
  }
  assert.deepEqual(failures, []);
});

test('US-5 apparatus uses the sans, the figure captions and notes included', async () => {
  const failures = [];
  const page1 = await open(ARTICLE, 1440);
  const page2 = await open(ARTICLE, 466);
  try {
    for (const [page, width, selectors] of [[page1, 1440, ['.story-rail .post-meta', '.story-toc a', '.story-notes']], [page2, 466, ['.post > .date']]]) {
      for (const selector of selectors) for (const f of await facts(page, selector, 2)) {
        if (/Newsreader|Source Serif|serif$/.test(f.family.split(',')[0])) failures.push(`${label(ARTICLE, width, f)} expected the sans (--jk-font), got ${f.family}`);
      }
    }
  } finally { await page1.close(); await page2.close(); }
  assert.deepEqual(failures, []);
});

test('US-5/US-7 note meta, tags and origin line are 13/28 (/notes/ entries)', async () => {
  const failures = [];
  for (const width of [466, 1440]) {
    for (const route of [NOTE_H2, NOTE_H3]) {
      const page = await open(route, width);
      try {
        for (const selector of ['.note-meta', '.note-tag', '.note-origin']) {
          const items = await facts(page, selector, 3);
          assert.ok(items.length, `${route} @${width}px: nothing visible for ${selector}`);
          for (const f of items) {
            if (!near(f.size, 13, 0.01)) failures.push(`${label(route, width, f)} [${selector}] font-size: expected 13px, got ${f.size}`);
            if (!near(f.leading, 28, 0.01)) failures.push(`${label(route, width, f)} [${selector}] line-height: expected 28px, got ${f.leading}`);
          }
        }
      } finally { await page.close(); }
    }
  }
  assert.deepEqual(failures, []);
});

// ---------------------------------------------------------------- US-7 notes body and title
for (const route of [NOTE_H2, NOTE_H3]) {
  test(`US-7 note title is 57/70 (43/56 up to 599px) and body is 21/28 (18/28) (${route})`, async () => {
    const failures = [];
    for (const width of WIDTHS) {
      const page = await open(route, width);
      try {
        const [title] = await facts(page, '.note .note-title');
        const [size, leading] = spec(width).title;
        if (!near(title.size, size, 0.01)) failures.push(`${route} @${width}px note-title font-size: expected ${size}px, got ${title.size}`);
        if (!near(title.leading, leading, 0.01)) failures.push(`${route} @${width}px note-title line-height: expected ${leading}px, got ${title.leading}`);
        const [bodySize, bodyLeading] = spec(width).body;
        const body = [...await facts(page, '.note-body', 1), ...await facts(page, '.note-body > p', 4), ...await facts(page, '.note-body li', 3), ...await facts(page, '.note-body blockquote', 2)];
        assert.ok(body.length > 2, `${route} @${width}px: no note body text`);
        for (const f of body) {
          if (!near(f.size, bodySize, 0.01)) failures.push(`${label(route, width, f)} font-size: expected ${bodySize}px, got ${f.size}`);
          if (!near(f.leading, bodyLeading, 0.01)) failures.push(`${label(route, width, f)} line-height: expected ${bodyLeading}px, got ${f.leading}`);
        }
      } finally { await page.close(); }
    }
    assert.deepEqual(failures, []);
  });
}

// ---------------------------------------------------------------- US-8 count of sizes in the reading column
async function readingColumnSizes(page, scopeSelectors) {
  return page.evaluate(scopeSelectors => {
    const skip = '.related, .donation, .author, nav, footer, header.site-header, .note-back, pre, code, kbd, samp, .highlight, svg, script, style';
    const seen = new Map();
    for (const scope of document.querySelectorAll(scopeSelectors.join(','))) {
      for (const el of [scope, ...scope.querySelectorAll('*')]) {
        if (el.closest(skip) || !el.getClientRects().length) continue;
        const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
        if (!own) continue;
        const s = getComputedStyle(el);
        if (s.visibility === 'hidden' || /mono/i.test(s.fontFamily)) continue;
        const size = s.fontSize;
        if (!seen.has(size)) seen.set(size, `${el.tagName.toLowerCase()}${el.className ? '.' + String(el.className).split(' ')[0] : ''} "${el.textContent.trim().replace(/\s+/g, ' ').slice(0, 30)}"`);
      }
    }
    return Object.fromEntries(seen);
  }, scopeSelectors);
}
for (const [route, scopes] of [[ARTICLE, ['.post > .title', '.post > .date', '.story']], [ARTICLE_B, ['.post > .title', '.post > .date', '.story']], [NOTE_H2, ['.note']], [NOTE_H3, ['.note']]]) {
  test(`US-8 reading column has exactly three font sizes (${route})`, async () => {
    const failures = [];
    for (const width of [390, 466, 599, 600, 669, 1100, 1440, 2560]) {
      const page = await open(route, width);
      try {
        const sizes = await readingColumnSizes(page, scopes);
        const got = Object.keys(sizes).map(px).sort((a, b) => a - b);
        const want = spec(width).sizes;
        if (JSON.stringify(got) !== JSON.stringify(want)) {
          failures.push(`${route} @${width}px computed font sizes: expected [${want.join(', ')}]px, got [${got.join(', ')}]px (${Object.entries(sizes).map(([k, v]) => `${k}: ${v}`).join('; ')})`);
        }
      } finally { await page.close(); }
    }
    assert.deepEqual(failures, []);
  });
}

// ---------------------------------------------------------------- US-6 small sizes unified to 13px
test('US-6 --jk-fs-xs, --jk-fs-sm and --jk-fs-note are 13px on every page', async () => {
  const failures = [];
  for (const route of ['/', '/blog/', '/projects/', '/notes/', '/about/', ARTICLE, NOTE_H2]) {
    const page = await open(route, 1280);
    try {
      const tokens = await page.evaluate(() => {
        const css = getComputedStyle(document.documentElement);
        return Object.fromEntries(['--jk-fs-xs', '--jk-fs-sm', '--jk-fs-note'].map(name => [name, css.getPropertyValue(name).trim()]));
      });
      for (const [name, value] of Object.entries(tokens)) if (value !== '13px') failures.push(`${route} ${name}: expected 13px, got ${value || '(unset)'}`);
    } finally { await page.close(); }
  }
  assert.deepEqual(failures, []);
});

test('US-6 no text on the site computes to 12.5px, and the small-size consumers are 13px', async () => {
  const failures = [];
  const consumers = ['.dated-rows > .dated-row', '.dated-row > time', '.row-meta', '.note-tag', '.work > .work-jumps a', '.family-label',
    '.coffee-link', '.post > .author .name', '.post > .author .bio', '.post > .date', '.story-rail', '.story-notes', '.work-meta'];
  const routes = ['/', '/blog/', '/projects/', '/notes/', '/about/', '/speaking/', ARTICLE, NOTE_H2, CODE_ARTICLE];
  const covered = new Set();
  for (const width of [390, 1280]) {
    for (const route of routes) {
      const page = await open(route, width);
      try {
        const out = await page.evaluate(consumers => {
          const vis = el => el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden';
          const odd = [];
          for (const el of document.querySelectorAll('body *')) {
            if (!vis(el) || ![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
            if (el.closest('svg, script, style, pre, code')) continue;
            if (getComputedStyle(el).fontSize === '12.5px') odd.push(`${el.tagName.toLowerCase()}.${String(el.className).split(' ')[0]} "${el.textContent.trim().slice(0, 25)}"`);
          }
          const sizes = consumers.map(selector => [selector, [...document.querySelectorAll(selector)].filter(vis).map(el => getComputedStyle(el).fontSize)]);
          return { odd, sizes };
        }, consumers);
        for (const o of out.odd.slice(0, 3)) failures.push(`${route} @${width}px: ${o} computes to 12.5px, expected 13px`);
        for (const [selector, sizes] of out.sizes) {
          if (sizes.length) covered.add(selector);
          for (const size of new Set(sizes)) if (size !== '13px') failures.push(`${route} @${width}px ${selector}: expected 13px, got ${size}`);
        }
      } finally { await page.close(); }
    }
  }
  for (const selector of ['.dated-rows > .dated-row', '.note-tag', '.work > .work-jumps a', '.story-rail', '.story-notes']) {
    assert.ok(covered.has(selector), `fixture coverage: ${selector} was not visible on any route, the test would be vacuous`);
  }
  assert.deepEqual([...new Set(failures)], []);
});

test('US-6 vendored jaack-design copy is untouched and still carries the shared 12.5 / 13 / 14 tokens', async () => {
  const dir = path.resolve(__dirname, '../assets/jaack-design-system');
  const manifest = (await fs.readFile(path.join(dir, 'MANIFEST.txt'), 'utf8')).split('\n').filter(Boolean);
  assert.ok(manifest.length >= 30, 'MANIFEST.txt lists the vendored files');
  const failures = [];
  for (const line of manifest) {
    const [hash, file] = line.trim().split(/\s+/);
    const actual = crypto.createHash('sha256').update(await fs.readFile(path.join(dir, file))).digest('hex');
    if (actual !== hash) failures.push(`${file}: sha256 differs from MANIFEST.txt`);
  }
  assert.deepEqual(failures, []);
  const tokens = await fs.readFile(path.join(dir, 'tokens.css'), 'utf8');
  for (const decl of ['--jk-fs-xs:12.5px', '--jk-fs-sm:13px', '--jk-fs-note:14px']) assert.ok(tokens.includes(decl), `tokens.css keeps ${decl}`);
  assert.equal((await fs.readFile(path.join(dir, 'VERSION'), 'utf8')).trim(), '2.1.0');
});

// ---------------------------------------------------------------- US-9 guards (green now)
test('US-9 code blocks stay 14/22 in monospace, at every width', async () => {
  const failures = [];
  for (const width of [390, 466, 669, 1440]) {
    const page = await open(CODE_ARTICLE, width);
    try {
      const blocks = await facts(page, 'pre, .highlight');
      assert.ok(blocks.length, `${CODE_ARTICLE} @${width}px: no code block`);
      for (const f of blocks) {
        if (f.size !== '14px') failures.push(`${label(CODE_ARTICLE, width, f)} font-size: expected 14px, got ${f.size}`);
        if (f.leading !== '22px') failures.push(`${label(CODE_ARTICLE, width, f)} line-height: expected 22px, got ${f.leading}`);
        if (!/mono|Menlo|Consolas|Courier/i.test(f.family)) failures.push(`${label(CODE_ARTICLE, width, f)} font-family: expected monospace, got ${f.family}`);
      }
    } finally { await page.close(); }
  }
  assert.deepEqual(failures, []);
});

for (const route of [ARTICLE, ARTICLE_B, CODE_ARTICLE]) {
  test(`US-9 the related block h2 stays 24/28 and keeps its own size (${route})`, async () => {
    const failures = [];
    for (const width of [390, 466, 669, 1440]) {
      const page = await open(route, width);
      try {
        const items = await facts(page, '.post > .related > h2');
        assert.equal(items.length, 1, `${route} @${width}px: related h2`);
        const [h] = items;
        if (h.size !== '24px') failures.push(`${route} @${width}px related h2 font-size: expected 24px, got ${h.size}`);
        if (h.leading !== '28px') failures.push(`${route} @${width}px related h2 line-height: expected 28px, got ${h.leading}`);
        if (h.caps !== 'normal') failures.push(`${route} @${width}px related h2 must not take the small caps, got ${h.caps}`);
        if (h.style !== 'normal') failures.push(`${route} @${width}px related h2 must not take the italic, got ${h.style}`);
      } finally { await page.close(); }
    }
    assert.deepEqual(failures, []);
  });
}

test('US-9 headings stay heading elements and the ToC still points at h2 ids', async () => {
  const page = await open(ARTICLE, 1440);
  try {
    const out = await page.evaluate(() => {
      const prose = document.querySelector('.story .prose');
      const h2 = [...prose.querySelectorAll('h2')];
      const links = [...document.querySelectorAll('.story-toc a')].map(a => a.getAttribute('href').slice(1));
      return { h1: document.querySelectorAll('.post > h1.title').length, h2: h2.length, h3: prose.querySelectorAll('h3').length,
        ids: h2.map(h => h.id), links, resolves: links.map(id => document.getElementById(id)?.tagName) };
    });
    assert.equal(out.h1, 1);
    assert.ok(out.h2 >= 2 && out.h3 >= 3, `h2=${out.h2} h3=${out.h3}`);
    assert.deepEqual(out.links, out.ids.filter(Boolean));
    assert.ok(out.resolves.every(tag => tag === 'H2'), `ToC targets: ${out.resolves}`);
  } finally { await page.close(); }
});

test('US-9 the two-measure heading scale does not leak to work, project or about pages', async () => {
  const failures = [];
  for (const route of ['/', '/projects/', '/about/']) {
    for (const width of [466, 1440]) {
      const page = await open(route, width);
      try {
        for (const f of await facts(page, 'main h2', 20)) {
          if (f.caps !== 'normal') failures.push(`${label(route, width, f)} must not take small caps, got ${f.caps}`);
          if (f.style !== 'normal') failures.push(`${label(route, width, f)} must not be italic, got ${f.style}`);
        }
        for (const f of await facts(page, 'main h3', 20)) {
          if (f.style !== 'normal') failures.push(`${label(route, width, f)} must not be italic, got ${f.style}`);
          if (/Newsreader|Source Serif/.test(f.family.split(',')[0])) failures.push(`${label(route, width, f)} must keep the sans, got ${f.family}`);
        }
      } finally { await page.close(); }
    }
  }
  assert.deepEqual(failures, []);
});

test('US-9 no horizontal overflow at 390, 466, 669 and 1440px', async () => {
  const failures = [];
  for (const route of [ARTICLE, ARTICLE_B, CODE_ARTICLE, NOTE_H2, NOTE_H3]) {
    for (const width of [390, 466, 669, 1440]) {
      const page = await open(route, width);
      try {
        if (await page.evaluate(() => document.documentElement.scrollWidth > innerWidth)) failures.push(`${route} @${width}px overflows horizontally`);
      } finally { await page.close(); }
    }
  }
  assert.deepEqual(failures, []);
});

// ---------------------------------------------------------------- US-10 wide figures stay inside the viewport
// Regression for Designer's P1: between 1100 and 1138px the full-width story media ran past the right edge.
// One page per (scrollbar mode, theme); the viewport is resized in place so every width from 1090 to 1150px is hit.
const SWEEP_WIDTHS = [];
for (let w = 1000; w < 1090; w += 10) SWEEP_WIDTHS.push(w);
for (let w = 1090; w <= 1150; w += 1) SWEEP_WIDTHS.push(w);
for (let w = 1160; w <= 1300; w += 10) SWEEP_WIDTHS.push(w);
SWEEP_WIDTHS.push(1440, 1844, 1920, 2560, 3440);

for (const route of [ARTICLE, '/the-loops-i-set-up-so-my-agent-system-doesnt-lie-to-me/', '/t3-teams/', '/t3-teams-it/']) {
  for (const mode of ['overlay', 'classic']) {
    test(`US-10 wide story media clear the ToC and viewport edges from 1000 to 3440px, ${mode} scrollbars, Carta and Ombra (${route})`, async () => {
      const failures = [];
      // Playwright hides scrollbars by default; classic mode keeps the real 15px bar.
      const engine = mode === 'classic' ? await chromium.launch({ ignoreDefaultArgs: ['--hide-scrollbars'] }) : browser;
      try {
        for (const theme of ['light', 'dark']) {
          const page = await engine.newPage({ viewport: { width: 1100, height: 900 } });
          try {
            const response = await page.goto(`${base}${route}?theme=${theme}`);
            assert.equal(response.status(), 200, route);
            await page.evaluate(() => document.fonts.ready);
            if (mode === 'classic') await page.addStyleTag({ content: 'html{overflow-y:scroll!important}' });
            let wideSeen = 0;
            for (const width of SWEEP_WIDTHS) {
              await page.setViewportSize({ width, height: 900 });
              const m = await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(() => {
                const doc = document.documentElement;
                const rail = document.querySelector('.story-rail').getBoundingClientRect();
                const media = [...document.querySelectorAll('.story .prose > :is(img, figure, table, p:has(img, video, iframe), .side-by-side), .story .prose img')];
                const visibleMedia = media.map(el => el.getBoundingClientRect()).filter(r => r.width > 0);
                const boxes = [...media, ...document.querySelectorAll('.story-rail, .story-notes, .story .prose > *')]
                  .map(el => el.getBoundingClientRect()).filter(r => r.width > 0);
                resolve({ client: doc.clientWidth, scroll: doc.scrollWidth,
                  right: Math.max(...boxes.map(r => r.right)), left: Math.min(...boxes.map(r => r.left)),
                  mediaLeft: Math.min(...visibleMedia.map(r => r.left)), railRight: rail.right,
                  wide: visibleMedia.filter(r => r.width > 700).length });
              }))));
              wideSeen += m.wide;
              if (m.right > m.client + 0.5) failures.push({ kind: 'right', theme, width, detail: `ends at ${m.right.toFixed(1)}px, ${(m.right - m.client).toFixed(1)}px past the ${m.client}px viewport edge` });
              if (m.left < -0.5) failures.push({ kind: 'left', theme, width, detail: `starts ${m.left.toFixed(1)}px left of the viewport` });
              if (m.railRight > 0 && m.mediaLeft < m.railRight - 0.5) failures.push({ kind: 'toc', theme, width, detail: `media overlap the ToC by ${(m.railRight - m.mediaLeft).toFixed(1)}px` });
              if (m.scroll > m.client) failures.push({ kind: 'hscroll', theme, width, detail: `page scrolls horizontally (scrollWidth ${m.scroll} > ${m.client})` });
            }
            if (route === ARTICLE) assert.ok(wideSeen > 0, `${route}: no wide media were exercised, the sweep would be vacuous`);
          } finally { await page.close(); }
        }
      } finally { if (engine !== browser) await engine.close(); }
      // One line per (theme, kind) with the failing width range, so the report stays short.
      const summary = [...new Set(failures.map(f => `${f.theme}/${f.kind}`))].map(key => {
        const hits = failures.filter(f => `${f.theme}/${f.kind}` === key);
        return `${mode} ${key}: ${hits.length} widths, ${hits[0].width}-${hits[hits.length - 1].width}px, first: ${hits[0].detail}`;
      });
      assert.deepEqual(summary, []);
    });
  }
}
