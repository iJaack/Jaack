"""Check static declarations and timings in each complete publication tree."""
from html.parser import HTMLParser
from pathlib import Path
import re
import sys

import tinycss2 as css
import tree_sitter_javascript
from tree_sitter import Language, Parser, Query, QueryCursor
from tinycss2.color4 import parse_color

from check_motion import CAP_MS, MOTION, milliseconds, split_top

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tests/forma-v2'))
from wcag import ratio


PAINT = {'color', 'fill', 'stroke', 'stop-color', 'flood-color', 'lighting-color', 'solid-color'}
ANIMATIONS = {'animate', 'animatemotion', 'animatetransform', 'animatecolor', 'set'}


def svg_duration(value):
    """SMIL timecounts default to seconds and also allow clock notation."""
    clock = re.fullmatch(r'(?:(\d+):)?(\d{2}):(\d{2}(?:\.\d+)?)', value)
    if clock:
        hours, minutes, seconds = clock.groups()
        return f'{3600 * int(hours or 0) + 60 * int(minutes) + float(seconds)}s'
    count = re.fullmatch(r'(\d*\.?\d+)(h|min|s|ms)?', value)
    if count:
        number, unit = count.groups()
        if unit in ('s', 'ms'):
            return value
        seconds = float(number) * {'min': 60, 'h': 3600}.get(unit, 1)
        return f'{seconds}s'
    return value


class Inline(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.tag = None

    def handle_starttag(self, tag, attrs):
        self.tag = tag
        if tag == 'script' and (dict(attrs).get('type') or '').lower() in (
                'application/json', 'application/ld+json', 'importmap', 'speculationrules'):
            self.tag = None
        for key, value in attrs:
            if key in PAINT and value:
                self.parts.append(('css', self.getpos()[0], f'x{{{key}:{value}}}'))
            if tag in ANIMATIONS and key == 'dur' and value:
                self.parts.append(('svg-duration', self.getpos()[0], value.strip()))
            if key == 'style' and value:
                self.parts.append(('css', self.getpos()[0], 'x{' + value + '}'))
            if key.startswith('on') and value:
                self.parts.append(('js', self.getpos()[0], value))

    def handle_endtag(self, tag):
        self.tag = None

    def handle_data(self, data):
        if self.tag in ('style', 'script'):
            if data.strip().startswith('<![CDATA[') and data.strip().endswith(']]>'):
                data = data.replace('<![CDATA[', '', 1).rsplit(']]>', 1)[0]
            self.parts.append(('css' if self.tag == 'style' else 'js', self.getpos()[0], data))


def sources(root):
    found = False
    for path in sorted(root.rglob('*')):
        ext = path.suffix.lower()
        if ext not in ('.html', '.htm', '.svg', '.css', '.js', '.mjs', '.cjs') or not path.is_file():
            continue
        if path.relative_to(root).as_posix() == 'assets/beeline/beeline-button.min.js':
            continue  # Third-party code.
        found = True
        text = path.read_text(encoding='utf-8')
        if ext in ('.html', '.htm', '.svg'):
            parser = Inline()
            parser.feed(text)
            parser.close()
            for kind, line, part in parser.parts:
                yield path, line, kind, part
        else:
            yield path, 1, 'css' if ext == '.css' else 'js', text
    if not found:
        raise SystemExit(f'FAIL: {root}: no published HTML, SVG, CSS or JavaScript files')


def blocks(nodes):
    declarations = []
    for node in nodes:
        if node.type == 'declaration':
            declarations.append(node)
        elif node.type in ('at-rule', 'qualified-rule') and node.content is not None:
            yield from blocks(css.parse_blocks_contents(node.content))
    if declarations:
        yield declarations


def color(token):
    parsed = parse_color(token)
    if not parsed or parsed == 'currentcolor':
        return None
    if parsed.space not in ('srgb', 'hsl', 'hwb'):
        # Neutral black has zero lightness and chroma regardless of hue.
        # Other modern spaces have black at the origin. No gamut conversion.
        coords = parsed.coordinates[:2] if parsed.space in ('lch', 'oklch') else parsed.coordinates
        return (0, 0, 0, parsed.alpha) if all(c == 0 for c in coords) else None
    r, g, b, alpha = parsed.to('srgb')
    if None not in (r, g, b, alpha):
        return r * 255, g * 255, b * 255, alpha


def black(tokens):
    for token in tokens:
        if token.type == 'function' and black(token.arguments):
            return True
        value = color(token)
        if value and value[:3] == (0, 0, 0) and token.serialize().lower() != 'transparent':
            return True
    return False


def colors(group):
    fg = bg = None
    for decl in group:
        if black(decl.value):
            yield decl.source_line, f'{decl.name}: pure black'
        if decl.lower_name in ('color', 'background', 'background-color'):
            values = [color(t) for t in decl.value if t.type != 'whitespace']
            value = values[0] if len(values) == 1 else None
            if decl.lower_name == 'color':
                fg = value
                line = decl.source_line
            else:
                bg = value
    if fg and bg and bg[3] == 1:
        contrast = ratio(fg, bg)
        if contrast < 4.5:
            yield line, f'text contrast {contrast:.2f}:1 (< 4.5:1)'


def timing(value, tokens):
    durations = milliseconds(value, tokens, strict=True)
    if not durations:
        yield f'unresolved duration: {value}'
    elif max(durations) > CAP_MS:
        yield f'{value} resolves to {max(durations):g}ms (> {CAP_MS}ms)'


def motion(prop, value, tokens):
    if MOTION.fullmatch(prop):
        yield from timing(value, tokens)
    elif re.fullmatch(r'(?:-webkit-)?(?:animation|transition)(?:-?duration)?', prop, re.I):
        for item in split_top(value):
            if item.strip().lower() in ('none', 'initial', 'unset', 'inherit', 'revert', 'revert-layer'):
                continue
            # The first time is the duration. A second time is a delay.
            for token in css.parse_component_value_list(item):
                if (token.type == 'dimension' and token.lower_unit in ('s', 'ms')
                        or token.type == 'function' and token.lower_name not in
                        ('steps', 'cubic-bezier', 'linear')):
                    yield from timing(token.serialize(), tokens)
                    break
            else:
                yield f'unresolved duration: {item.strip()}'


JS = Language(tree_sitter_javascript.language())
JS_NODES = Query(JS, """[
    (call_expression) (new_expression) (pair) (assignment_expression)
    (string) (template_string)
] @node""")


def javascript(text, tokens):
    """Read expressions from syntax nodes without executing page code."""
    tree = Parser(JS).parse(text.encode())
    nodes = QueryCursor(JS_NODES).captures(tree.root_node).get('node', [])

    def source(node):
        return node.text.decode().strip('"\'`') if node else ''

    def field(node, key):
        return source(node.child_by_field_name(key))

    def assignment(prop, value):
        if prop.lower() == 'duration':
            yield from timing(value, {})
        else:
            yield from motion(prop, value, tokens)

    for node in sorted(nodes, key=lambda n: n.start_byte):
        line = node.start_point.row + 1
        if node.type in ('string', 'template_string'):
            value = source(node)
            # Parse literal declarations and stylesheets, never arbitrary prose as CSS values.
            if ':' in value and ('{' in value or re.search(
                    r'(?:^|;)\s*(?:--[\w-]+|(?:[\w-]*-)?(?:color|fill|stroke|shadow|background|border|'
                    r'outline|animation|transition)(?:-[\w-]+)?)\s*:', value, re.I)):
                for group in blocks(css.parse_blocks_contents(value, skip_comments=True)):
                    for offset, error in check_group(group, tokens):
                        yield line + offset - 1, error
            if re.search(r'#000|\bblack\b|\b(?:rgba?|hsla?|hwb|oklch|oklab|lch|lab|color)\(', value, re.I):
                if black([css.parse_one_component_value(value)]):
                    yield line, 'pure black'
            continue
        if node.type == 'pair':
            prop, value = field(node, 'key'), field(node, 'value')
        elif node.type == 'assignment_expression':
            prop, value = field(node, 'left').split('.')[-1], field(node, 'right')
        else:
            name = (field(node, 'function') or field(node, 'constructor')).split('.')[-1]
            args = node.child_by_field_name('arguments')
            if not args:
                continue
            args = [n for n in args.named_children if n.type != 'comment']
            if name == 'setProperty' and len(args) >= 2:
                prop, value = source(args[0]), source(args[1])
            elif name in ('animate', 'KeyframeEffect'):
                index = 2 if name == 'KeyframeEffect' else 1
                if len(args) <= index:
                    continue
                options = args[index]
                if options.type == 'object':
                    # Explicit duration keys are checked as pairs above.
                    if any(n.type == 'spread_element'
                           or n.type == 'pair' and n.child_by_field_name('key').type == 'computed_property_name'
                           or n.type == 'shorthand_property_identifier' and source(n) == 'duration'
                           for n in options.named_children):
                        yield line, 'unresolved animation duration'
                    continue
                prop, value = 'duration', source(options)
            else:
                continue
        if re.fullmatch(r'(?:[\w-]*(?:color|shadow)|(?:background|border|outline|fill|stroke)(?:-?image)?)',
                        prop, re.I):
            if black(css.parse_component_value_list(value)):
                yield line, 'pure black'
        for error in assignment(prop, value):
            yield line, error


def check_group(group, tokens):
    yield from colors(group)
    for decl in group:
        for error in motion(decl.name, css.serialize(decl.value).strip(), tokens):
            yield decl.source_line, f'{decl.name}: {error}'


def scan(root):
    tokens, groups, scripts = {}, [], []
    for path, line, kind, text in sources(root):
        if kind == 'svg-duration':
            for error in timing(svg_duration(text), {}):
                yield f'{path}:{line}: SVG dur: {error}'
        elif kind == 'js':
            scripts.append((path, line, text))
        else:
            for group in blocks(css.parse_stylesheet(text, skip_comments=True)):
                groups.append((path, line, group))
                for decl in group:
                    if decl.name.startswith('--'):
                        tokens.setdefault(decl.name, set()).add(css.serialize(decl.value).strip())
    for path, start, group in groups:
        for line, error in check_group(group, tokens):
            yield f'{path}:{start + line - 1}: {error}'
    for path, start, text in scripts:
        for line, error in javascript(text, tokens):
            yield f'{path}:{start + line - 1}: {error}'


if __name__ == '__main__':
    failed = False
    for root in sys.argv[1:] or ['_site', 'moxie/dist']:
        for failure in dict.fromkeys(scan(Path(root))):
            print('FAIL:', failure, file=sys.stderr)
            failed = True
    sys.exit(int(failed))
