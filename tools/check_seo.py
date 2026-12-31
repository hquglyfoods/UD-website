"""After node build-index.js run python3 tools/check_seo.py [built-directory].
Add --rendered http://localhost:8080 for JS checks (pip install playwright,
playwright install chromium). Serve the same build with extensionless URLs.
"""
import argparse
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


class Outline(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ''
        self.in_title = False
        self.levels = []

    def handle_starttag(self, tag, attrs):
        self.in_title = tag == 'title'
        if tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
            self.levels.append(int(tag[1]))

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def problems(title, levels):
    if not title.strip().endswith(" | Ugly Donuts"):
        yield "missing brand suffix"
    if not 0 < len(title.strip()) <= 60:
        yield f'title length {len(title)}'
    if not levels or levels[0] != 1:
        yield 'missing initial h1'
    for prev, level in zip(levels, levels[1:]):
        if level > prev + 1:
            yield f'h{prev} to h{level}'


def pages(root):
    for file in sorted(root.rglob('*.html')):
        rel = file.relative_to(root)
        if rel.parts[0] in ('admin', 'node_modules', 'shots') or rel.name == 'cookie-banner-snippet.html':
            continue
        path = '/' + rel.with_suffix('').as_posix()
        if path.endswith('/index'):
            path = path[:-5]
        outline = Outline()
        outline.feed(file.read_text(encoding='utf-8'))
        yield path, outline


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path, nargs='?', default=Path('.'))
    parser.add_argument('--rendered', metavar='BASE_URL')
    args = parser.parse_args()
    built = dict(pages(args.root))
    failed = []

    def check(path, title, levels):
        errors = list(problems(title, levels))
        if errors:
            failed.append((path, errors))

    for path, doc in built.items():
        check(path, doc.title, doc.levels)
    count = len(built)
    if args.rendered:
        from playwright.sync_api import sync_playwright
        base = args.rendered.rstrip('/')
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page()
            page.route('**/*', lambda r: r.continue_() if r.request.method == 'GET'
                       and urlsplit(r.request.url).netloc == urlsplit(base).netloc
                       and r.request.resource_type not in ('image', 'media') else r.abort())
            routes = {path: path for path in built}
            routes.update({'/article?slug=' + p.split('/')[-1]: p
                           for p in built if p.startswith('/journal/')})
            for path, expected in routes.items():
                response = page.goto(base + path, wait_until='networkidle')
                if not response.ok or page.title() != built[expected].title.strip():
                    failed.append((path, ['HTTP error or title differs after JS']))
                else:
                    check(path, page.title(), page.eval_on_selector_all(
                        'h1,h2,h3,h4,h5,h6', 'els => els.map(e => +e.tagName[1])'))
            count += len(routes)
            browser.close()
    for path, errors in failed:
        print(path, ', '.join(errors))
    print(f'Checked {count}, passed {count-len(failed)}, failed {len(failed)}')
    return int(not count or bool(failed))


if __name__ == '__main__':
    raise SystemExit(main())
