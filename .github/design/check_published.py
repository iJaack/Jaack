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
            if key == 'style' and value:
                self.parts.append(('css', self.getpos()[0], 'x{' + value + '}'))
            if key.startswith('on') and value:
                self.parts.append(('js', self.getpos()[0], value))

    def handle_endtag(self, tag):
        self.tag = None

    def handle_data(self, data):
        if self.tag in ('style', 'script'):
            self.parts.append(('css' if self.tag == 'style' else 'js', self.getpos()[0], data))


def sources(root):
    found = False
    for path in sorted(root.rglob('*')):
        ext = path.suffix.lower()
        if ext not in ('.html', '.htm', '.css', '.js', '.mjs', '.cjs') or not path.is_file():
            continue
        found = True
        text = path.read_text(encoding='utf-8')
        if ext in ('.html', '.htm'):
            parser = Inline()
            parser.feed(text)
            parser.close()
            for kind, line, part in parser.parts:
                yield path, line, kind, part
        else:
            yield path, 1, 'css' if ext == '.css' else 'js', text
    if not found:
        raise SystemExit(f'FAIL: {root}: no published HTML, CSS or JavaScript files')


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
    if not parsed or parsed == 'currentcolor' or parsed.space not in ('srgb', 'hsl', 'hwb'):
        return None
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
            if item.strip().lower() in ('none', 'initial', 'unset'):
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
            if re.search(r'#000|\bblack\b|\b(?:rgba?|hsla?|hwb)\(', value, re.I):
                if black(css.parse_component_value_list(value)):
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
        for error in assignment(prop, value):
            yield line, error


def scan(root):
    tokens, groups, scripts = {}, [], []
    for path, line, kind, text in sources(root):
        if kind == 'js':
            scripts.append((path, line, text))
        else:
            for group in blocks(css.parse_stylesheet(text, skip_comments=True)):
                groups.append((path, line, group))
                for decl in group:
                    if decl.name.startswith('--'):
                        tokens.setdefault(decl.name, set()).add(css.serialize(decl.value).strip())
    for path, start, group in groups:
        for line, error in colors(group):
            yield f'{path}:{start + line - 1}: {error}'
        for decl in group:
            for error in motion(decl.name, css.serialize(decl.value).strip(), tokens):
                yield f'{path}:{start + decl.source_line - 1}: {decl.name}: {error}'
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
