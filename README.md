# Jaack

Personal website for Giacomo Barbieri, published at https://jaack.me.
Jekyll builds the site from GitHub's `master` branch for Cloudflare Pages.

## Local development

Use Ruby 3.3 and Bundler, plus Node.js 18 or later for the JavaScript checks.
The computed typography and layout checks use Playwright with Chromium.

```sh
bundle install
npm ci
npx playwright install chromium
npm run check
bundle exec jekyll serve --config _config.yml,_config-dev.yml --host 127.0.0.1
```

On macOS with Homebrew's Ruby 3.3, add its bin directory to your shell's PATH
before running these commands.

## Content

- Homepage: index.html
- Work entries: _data/projects.yml (English and Italian, with role and stage)
- Project pages: projects/*/index.md, _layouts/project.html, and _data/project_notes.yml
- Curated reading paths: _data/reading_paths.yml; the full archive remains in blog.html
- Current focus: now.md and the homepage summary
- Biography: _includes/about-body.html, shared by both existing About URLs
- Writing: _posts; homepage selections use their existing slugs
- Navigation: _data/ui_text.yml

Keep release claims grounded in the relevant public product or release system.
A development entry does not imply an App Store release or protocol launch.
Older articles retain their original dates and describe the system at that time.
Review the current profile and initiative registry before changing roles or
project status. Current public title: DevRel at Team1 (started 5 October 2026),
working with builders across Avalanche while continuing Team1 Italy coordination.
Use DevRel publicly; the Lead title is deferred. The personal portfolio and advisory
work remain distinct from Team1. Routescan is a former role, ending in May 2026; its older
articles are historical context. The shared author biography describes the
current role and is separate from those article bodies.

## Checks

`npm run check` validates JavaScript syntax, builds the full site, runs
language-switch unit tests, and checks the generated pages for navigation,
local links and anchors, metadata, content states, and retained special pages.

Inspect English and Italian at desktop and phone widths after layout changes.
The existing wide research articles have their own styles and scripts.

All shared pages use a fluid shell capped at 1440px. Layouts in
`_sass/pages/wide-layout.sass` stay stacked under 640px, use two columns from 640px, and use three-column collections from 900px. Article prose stays
within 720px while figures and tables can expand to 1120px. Custom research
components retain their own layouts, with margin notes kept inside the page.

### Published design checks

The design workflow keeps the source and palette tests, then checks the
production Jekyll and Moxie builds. To reproduce the additional checks with
the Ruby bundle installed, use a Python 3.11+ virtual environment outside
the site source and run the following from the repository root.

```sh
python3 -m pip install -r .github/design/requirements.txt
python3 tests/test_published.py
bash scripts/build-pages.sh
npm run build:moxie
python3 .github/design/check_published.py _site moxie/dist
```

The scanner walks both output trees, including minified files.
The only exclusion is third-party code at `assets/beeline/beeline-button.min.js`
relative to the output root. This also skips its white-on-blue button text
(3.92:1 contrast).
Diagnostics use **output paths and lines**. HTML contributes style blocks,
style attributes, executable inline scripts and event handlers. Inline and
standalone SVG contribute explicit paint attributes, styles and SMIL `dur`
values. The scanner cannot infer a default black fill when `fill` is absent.
No page code runs during the scan.

- Explicit black includes named, hex, RGB, HSL and HWB colors, including
  alpha values in shadows and masks. It also covers neutral black in Lab,
  LCH, OKLab, OKLCH and zero coordinates in supported `color()` spaces.
  JavaScript checks include whole color literals, CSS values and static
  stylesheets or declarations in strings (`textContent`, `cssText`). This can
  include styles used only for console output. The existing source checks
  can flag “black” in a CSS comment.
- Text needs **4.5:1** when a rule or style attribute sets both a literal
  `color` and a solid, opaque `background` or `background-color`. Foreground
  alpha is composited first. This uses the last declaration of each kind
  in that block. It cannot infer the cascade, inheritance, variables, images,
  gradients, opacity on ancestors, or colors applied at runtime. It can flag
  unused rules or large text. Keep checking rendered themes and states.
- The **280 ms** cap applies to durations, separate from delays. CSS timing
  tokens are pooled per output tree. The check evaluates arithmetic,
  `calc`, `min`, `max` and `clamp`, and inspects Web Animations arguments,
  duration properties and style assignments. Unresolved timings fail.
  Static analysis cannot follow arbitrary wrappers, generated styles or
  runtime code. It reads numeric JavaScript durations as milliseconds, so
  libraries using seconds such as `gsap.to(el, {duration: 0.9})` can escape
  the cap. Unrelated duration fields may also fail, including the
  existing source check for `const videoDuration = 600`.

## Hosting

Cloudflare Pages serves the canonical site at https://jaack.me. The Pages
project is `jaack-me`. Keep the apex and www proxied. The www redirect
preserves the path and query string. Leave the separate Moxie deployment alone.

Build from a clean, up-to-date `master` checkout with Ruby 3.3 and Bundler.
The production build includes the Markdown plugins that used to run on
GitHub Pages. It also writes the Pages rules for Google verification and the
Apple app association. Upload only `_site`.

```sh
bundle install
npm ci
npx playwright install chromium
npm run check
bash scripts/build-pages.sh
npm test
```

Pushing to `master` triggers the Cloudflare Pages production build.
Automatic preview branches are off. Pages runs
`bundle install && bash scripts/build-pages.sh` from the repository root
and publishes `_site`. Keep `Gemfile.lock` up to date for Linux and macOS.
Production uses Ruby 3.3.14, `SKIP_DEPENDENCY_INSTALL=true`,
`BUNDLE_FROZEN=true` and `BUNDLE_PATH=vendor/bundle`. The build script
sets `JEKYLL_ENV=production`.

Check the deployment URL, both public hostnames, the sitemap, and the
verification files over HTTPS. For rollback, select the last verified
production deployment in Cloudflare Pages. The repository's `CNAME` is for
the legacy GitHub Pages site and is excluded from the Cloudflare build.
Check GitHub's origin certificate before using it as a fallback.

Homepage visuals use the existing GMS brand cover, Eva interface preview, app icons, and a
Pommidoro iPhone screenshot. Hundred uses a text monogram. The Pommidoro preview
uses the timer capture from the iPhone 17 Pro Max simulator in Pommidoro
`8286bf0`, framed in Silver with Frames CLI 2.0.4. The homepage and project page
share the same 800 × 1658 WebP.

Eva's featured cover is an unaltered screenshot of the public
[Eva Protocol homepage](https://eva.jaack.me/), captured on 19 October 2026
(1425 × 748 image). Both featured covers use a 40:21 aspect ratio. The proof record and market
signals visible inside it are a dated interface preview, not live portfolio data.
A narrow CSS crop hides the captured scrollbar at the right edge.

The team1 featured card uses the unmodified `Team1_MAIN_WHITE.svg` wordmark from
`AvalancheTeam1/common`, `brand/assets/text/SVG/`, source commit
`9d1b3d1a9d9e3e254149885605504c6dfd84ec54`. Its image is the unmodified artwork
attached to [Giacomo's 16 October DevRel announcement](https://x.com/ijaack94/status/2111136683299054031/photo/1),
saved as `assets/images/work/team1-announcement.jpg` (1672 × 941). It replaces the
venue photograph. The full illustration stays visible without cropping its text.

Evalanche's cover is an unaltered screenshot of [its public homepage](https://evalanche.xyz/),
captured on 19 October 2026 (1247 × 663). Its logo is an unmodified copy of the
published [favicon](https://evalanche.xyz/favicon.svg), retrieved the same day.
The preview is a dated image of the product site. A CSS crop hides the source
screenshot's white left edge and the scrollbar at the bottom of its code panel.
