"""Validate approved colour roles, portable links, tokens and production SVGs."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json, re, xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
tokens = json.loads((ROOT / 'tokens/tokens.json').read_text(encoding='utf-8'))

def luminance(value):
    channels = [int(value[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in channels]
    return sum(a * b for a, b in zip(linear, [.2126, .7152, .0722]))

def contrast(a, b):
    low, high = sorted([luminance(a), luminance(b)])
    return (high + .05) / (low + .05)

pairs = [
    ('ink', 'surface', 4.5), ('ink', 'bg', 4.5), ('ink', 'raised', 4.5),
    ('muted', 'surface', 4.5), ('muted', 'bg', 4.5), ('muted', 'raised', 4.5),
    ('brand', 'surface', 4.5), ('brand', 'bg', 4.5), ('brand', 'raised', 4.5),
    ('on-brand', 'brand', 4.5), ('on-brand', 'brand-hover', 4.5), ('on-brand', 'brand-active', 4.5),
    ('source', 'source-bg', 4.5), ('success', 'success-bg', 4.5), ('danger', 'danger-bg', 4.5),
    ('danger', 'surface', 4.5), ('danger', 'bg', 4.5),
    ('control', 'surface', 3), ('control', 'bg', 3), ('control', 'raised', 3), ('control', 'source-bg', 3),
    ('focus', 'surface', 3), ('focus', 'bg', 3), ('focus', 'raised', 3), ('focus', 'source-bg', 3),
    ('chart-teal', 'raised', 3), ('chart-ochre', 'raised', 3),
]
checks = []
errors = []
for theme, values in tokens['themes'].items():
    for fg, bg, minimum in pairs:
        ratio = contrast(values[fg], values[bg])
        checks.append(dict(theme=theme, foreground=fg, background=bg, ratio=round(ratio, 3), minimum=minimum, passed=ratio >= minimum))
errors += [f'Contrast failed: {row}' for row in checks if not row['passed']]
(ROOT / 'docs/contrast.json').write_text(json.dumps(checks, indent=2) + '\n', encoding='utf-8')

class Document(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids = set(); self.links = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            if attrs['id'] in self.ids: errors.append(f'Duplicate HTML ID: {attrs["id"]}')
            self.ids.add(attrs['id'])
        self.links += [value for key, value in attrs.items() if key in ('href', 'src') and value]

documents = {}
for file in [ROOT / 'index.html', ROOT / 'prototype.html', ROOT / 'comparisons/index.html']:
    parser = Document(); parser.feed(file.read_text(encoding='utf-8')); documents[file.resolve()] = parser
for file, doc in documents.items():
    for value in doc.links:
        url = urlsplit(value)
        if url.scheme or url.netloc: continue
        target = (file.parent / unquote(url.path)).resolve() if url.path else file
        if not target.is_relative_to(ROOT): errors.append(f'Nonportable link: {value}')
        elif not target.exists(): errors.append(f'Missing link: {value}')
        elif url.fragment and target in documents and url.fragment not in documents[target].ids: errors.append(f'Missing anchor: {value}')

defined = set(re.findall(r'(--[\w-]+)\s*:', (ROOT / 'styles/tokens.css').read_text(encoding='utf-8')))
for file in (ROOT / 'styles').glob('*.css'):
    css = file.read_text(encoding='utf-8')
    errors += [f'Undefined token: {name} in {file.name}' for name in re.findall(r'var\((--[\w-]+)', css) if name not in defined]
    for path in re.findall(r'url\(["\']?([^\)"\']+)', css):
        if not (file.parent / path).exists(): errors.append('Missing CSS asset: ' + path)
for file in [*ROOT.glob('*.html'), *(ROOT / 'scripts').glob('*.js'), *(ROOT / 'docs').rglob('*.md')]:
    text = file.read_text(encoding='utf-8')
    if '\u00c2' in text or '\u00e2\u20ac' in text: errors.append(f'Suspected text encoding damage: {file}')
vectors = list((ROOT / 'assets').rglob('*.svg'))
for file in vectors:
    node = ET.fromstring(file.read_text(encoding='utf-8'))
    if node.tag.rsplit('}', 1)[-1] != 'svg': errors.append('Invalid SVG root: ' + str(file))
    for element in node.iter():
        if element.tag.rsplit('}', 1)[-1] in ('script', 'foreignObject', 'filter'): errors.append('Unexpected active/filter SVG element: ' + str(file))
print(f'{len(checks)} contrast pairs, {len(documents)} HTML documents, CSS references, UTF-8 and {len(vectors)} SVGs checked.')
if errors:
    print('\n'.join(errors)); raise SystemExit(1)
print('All checks passed. Logotypes are excluded from UI/text contrast assertions.')
