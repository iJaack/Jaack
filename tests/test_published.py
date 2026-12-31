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
