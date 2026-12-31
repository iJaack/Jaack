"""Regression cases for the published design gate. Run from the repository root."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CHECK = '.github/design/check_published.py'
TOKENS = ':root { --jk-dur-1: 120ms; --jk-dur-3: 280ms; }'
CASES = [
    ('page.html', '<style>.x { animation: appear 1s }</style>', '1000ms'),
    ('assets/open_source_code/probe.js', 'element.animate([{opacity: 1}], 600)', '600ms'),
    ('nested/x.css', '.x { transition: opacity max(var(--jk-dur-1), calc(var(--jk-dur-3) * 2)) }', '560ms'),
    ('nested/x.css', '.x { TRANSITION: opacity 1s }', '1000ms'),
    ('nested/x.js', 'element.animate([], {duration: 200 * 3})', '600ms'),
    ('page.html', '<style>.x{color:rgb(0 0 0)}</style>', 'pure black'),
    ('page.html', '<style>.x{color:hsl(0 0% 0%)}</style>', 'pure black'),
    ('page.html', '<style>.x{color:#000f}</style>', 'pure black'),
    ('page.html', '<p style="color:#000">Text</p>', 'pure black'),
    ('assets/research/helicon/probe.css', '.x { color:#000 }', 'pure black'),
    ('page.html', '<style>.probe { color: #eee; background: #fff; }</style>', '1.16:1'),
]


class PublishedDesign(unittest.TestCase):
    def check(self, root, *errors):
        result = subprocess.run([sys.executable, CHECK, root], capture_output=True, text=True)
        self.assertEqual(result.returncode, int(bool(errors)), result.stderr)
        for error in errors:
            self.assertIn(error, result.stderr)

    def test_only_exact_beeline_path_is_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'index.html').write_text('<p>Text</p>')
            vendor = root / 'assets/beeline/beeline-button.min.js'
            vendor.parent.mkdir(parents=True)
            script = 'element.animate([], 600)'
            vendor.write_text(script)
            self.check(root)
            for name in ('other/beeline-button.min.js', 'assets/beeline/other.js',
                         'nested/assets/beeline/beeline-button.min.js'):
                with self.subTest(name=name):
                    path = root / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(script)
                    self.check(root, f'{name}:1:', '600ms')
                    path.unlink()

    def test_individual(self):
        for name, body, error in CASES + [
            ('x.css', '.x { transition: opacity var(--unknown) }', 'unresolved'),
            ('x.css', '.x { transition: opacity var(--jk-dur-1, 2s) }', '2000ms'),
            ('x.css', '.x { --speed: 10ms; animation: a var(--speed) } .y { --speed: env(timer) }', 'unresolved'),
            ('x.js', 'el.animate([], options)', 'unresolved'),
            ('x.js', 'el.animate([], {duration})', 'unresolved'),
            ('x.js', 'el.style.animationDuration = speed', 'unresolved'),
            ('x.js', 'new KeyframeEffect(el, [], 300)', '300ms'),
            ('x.js', 'el.animate([], {duration: getDuration()})', 'unresolved'),
            ('x.html', '<script>el.animate([], 2 * 300)</script>', '600ms'),
            ('x.js', 'el.style.color="rgb(0 0 0)"', 'pure black'),
            ('x.html', '<p style="background-color:white;color:#eee">x</p>', '1.16:1'),
        ]:
            with self.subTest(body=body), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / 'tokens.css').write_text(TOKENS)
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(body)
                self.check(root, f'{name}:1:', error)

    def test_svg_and_script_styles(self):
        cases = [
            ('x.html', f'<svg><path {attr}="#000"/></svg>', 'pure black')
            for attr in ('fill', 'stroke', 'stop-color', 'flood-color', 'lighting-color', 'color')
        ] + [
            ('x.css', f'.x {{ color: {value} }}', 'pure black')
            for value in ('oklch(0 0 0)', 'oklab(0 0 0)', 'lch(0 0 90)', 'lab(0 0 0)',
                          'color(display-p3 0 0 0)', 'color(xyz 0 0 0)')
        ] + [
            ('img/x.svg', '<svg><path fill="#000"/></svg>', 'pure black'),
            ('x.svg', '<svg><style><![CDATA[path{stroke:black}]]></style></svg>', 'pure black'),
            ('x.svg', '<svg><style>.a{animation:x 900ms}</style></svg>', '900ms'),
            ('x.svg', '<svg><animate dur=".9s"/></svg>', '900ms'),
            ('x.svg', '<svg><animateTransform dur="0.9"/></svg>', '900ms'),
            ('x.html', '<svg><animateMotion dur="00:00:01"/></svg>', '1000ms'),
            ('x.svg', '<svg><animate dur="indefinite"/></svg>', 'unresolved'),
            ('x.js', 'el.style.cssText = "transition: opacity 900ms"', '900ms'),
            ('x.js', 'style.textContent = ".a{animation:x 900ms}"', '900ms'),
            ('x.js', 'el.style.cssText = "color:#000"', 'pure black'),
            ('x.js', 'el.style.cssText = "color:#eee;background:white"', '1.16:1'),
            ('x.js', 'style.textContent = ".a{color:#fff;background:#1c7df9}"', '3.92:1'),
            ('x.js', 'el.style.border = "1px solid black"', 'pure black'),
            ('x.js', 'const ink = "oklch(0 0 0)"', 'pure black'),
            ('x.js', 'const ink = "black"', 'pure black'),
        ]
        for name, body, error in cases:
            with self.subTest(body=body), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(body)
                self.check(root, f'{name}:1:', error)

    def test_resets_prose_and_short_svg_motion(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'x.css').write_text(''.join(
                f'.x {{transition: {keyword}}}' for keyword in ('inherit', 'revert', 'revert-layer')))
            (root / 'x.js').write_text('const label = "black coffee"; el.textContent = "Drink: black coffee"')
            (root / 'x.svg').write_text('<svg><path/><animate dur="0.28s"/></svg>')
            self.check(root)

    def test_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'x.css').write_text(TOKENS + '''
                .x { color: #222; background: white; transition: opacity var(--jk-dur-3) ease 1s }
                .y { animation: none; transition-duration: min(280ms, 1s) }
            ''')
            (root / 'x.js').write_text('el.animate([], {duration: 140 * 2, delay: 600})')
            self.check(root)

    def test_jekyll_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / '_config.yml').write_text('title: Published')
            (root / 'probe.html').write_text('''---
---
<style>
.probe { color: #eee; background: #fff; animation: appear 1s }
</style>
<p class="probe">{{ site.title }}</p>
<p style="color:#000">Text</p>
''')
            subprocess.run(['bundle', 'exec', 'jekyll', 'build'], check=True, cwd=root,
                           env={**os.environ, 'BUNDLE_GEMFILE': str(Path('Gemfile').resolve())})
            self.assertIn('Published', (root / '_site/probe.html').read_text())
            self.check(root / '_site', 'probe.html:2:', '1000ms', 'pure black', '1.16:1')


if __name__ == '__main__':
    unittest.main()
