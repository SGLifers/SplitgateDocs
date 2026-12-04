"""Check built documentation, base-path handling, files and anchor links (stdlib only)."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links, self.ids = [], set()
        self.feed(text)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if attrs.get('id'):
            self.ids.add(attrs['id'])
        for key in ('href', 'src'):
            if attrs.get(key):
                self.links.append(attrs[key])


def validate(root, baseurl):
    root = root.resolve()
    baseurl = '/' + baseurl.strip('/') if baseurl.strip('/') else ''
    origin = 'https://docs.invalid'
    pages = {path: Page(path.read_text(encoding='utf-8')) for path in root.rglob('*.html')}
    required = ['index.html', 'docs/native/statistics.html', 'docs/native/statistic-catalog.html',
                'docs/settings/advanced-settings.html', 'data/native/statistics.json',
                'assets/site/docs.css', 'assets/site/docs.js', 'assets/site/favicon.svg']
    failures = [f'Missing required output: {name}' for name in required if not (root / name).is_file()]
    checked = 0
    for path, page in pages.items():
        relative = path.relative_to(root).as_posix()
        page_url = origin + baseurl + '/' + relative
        for href in page.links:
            target = urlsplit(urljoin(page_url, href))
            if target.scheme not in ('http', 'https') or target.netloc != 'docs.invalid':
                continue
            decoded = unquote(target.path)
            if not decoded.startswith(baseurl + '/'):
                failures.append(f'{relative}: link escapes project base path: {href}')
                continue
            destination = (root / decoded[len(baseurl) + 1:]).resolve()
            if not destination.is_relative_to(root):
                failures.append(f'{relative}: link escapes output: {href}')
                continue
            if destination.is_dir():
                destination /= 'index.html'
            if not destination.is_file():
                failures.append(f'{relative}: missing target: {href}')
            elif target.fragment and destination in pages and unquote(target.fragment) not in pages[destination].ids:
                failures.append(f'{relative}: missing anchor: {href}')
            checked += 1
    for forbidden in ('tools', '.git', '.github', 'SITE.md'):
        if (root / forbidden).exists():
            failures.append(f'Build-only source published: {forbidden}')
    if failures:
        raise SystemExit('\n'.join(failures))
    print(f'Validated {len(pages)} HTML pages and {checked} internal links/assets, including project base paths and anchors.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--baseurl', default='/SplitgateDocs')
    args = parser.parse_args()
    validate(args.directory, args.baseurl)
