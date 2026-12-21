#!/usr/bin/env python3
"""Check this site's rendered JSON-LD and sample-content exclusion policy."""
import argparse
from collections import Counter
from datetime import date
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urlsplit

ORIGIN = 'https://princetonwealthacademy.com'
ORG = ORIGIN + '/#organization'
PERSON = ORIGIN + '/about/sharon-deng/#person'


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = ''
        self.canonical = ''
        self.noindex = False
        self.in_json = False
        self.blocks = []
        self.in_h1 = False
        self.h1 = ''

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'html':
            self.lang = attrs.get('lang', '')
        elif tag == 'link' and 'canonical' in (attrs.get('rel') or '').split():
            self.canonical = attrs.get('href', '')
        elif tag == 'meta' and (attrs.get('name') or '').lower() == 'robots':
            self.noindex |= 'noindex' in (attrs.get('content') or '').lower()
        elif tag == 'script' and (attrs.get('type') or '').lower() == 'application/ld+json':
            self.in_json = True
            self.blocks.append('')
        elif tag == 'h1':
            self.in_h1 = True

    def handle_data(self, data):
        if self.in_json:
            self.blocks[-1] += data
        elif self.in_h1:
            self.h1 += data

    def handle_endtag(self, tag):
        if tag == 'script':
            self.in_json = False
        elif tag == 'h1':
            self.in_h1 = False


def route_for(path, dist):
    relative = path.relative_to(dist)
    if relative.name == 'index.html':
        return '/' if relative.parent == Path('.') else '/' + relative.parent.as_posix() + '/'
    return '/' + relative.as_posix()


def absolute_url(value):
    return isinstance(value, str) and urlsplit(value).scheme in ('http', 'https') and bool(urlsplit(value).netloc)


def valid_date(value):
    try:
        return isinstance(value, str) and date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def audit(dist, fixture_mode=False):
    issues = []
    counts = Counter()
    present = {}

    def require(condition, route, message):
        if not condition:
            issues.append(f'{route}: {message}')

    for file in sorted(dist.rglob('*.html')):
        route = route_for(file, dist)
        page = Page()
        page.feed(file.read_text(encoding='utf-8'))
        counts['pages'] += 1
        if page.noindex:
            require(not page.blocks, route, 'Noindex page emitted structured data')
            counts['noindex'] += 1
        schemas = []
        for block in page.blocks:
            try:
                schema = json.loads(block)
            except ValueError as exc:
                issues.append(f'{route}: invalid JSON-LD: {exc}')
                continue
            if not isinstance(schema, dict):
                issues.append(f'{route}: expected a JSON-LD object')
                continue
            schemas.append(schema)
        types = [schema.get('@type') for schema in schemas]
        present[route] = types
        is_home = route in ('/', '/zh/')
        is_profile = route in ('/about/sharon-deng/', '/zh/about/sharon-deng/')
        base_route = route[3:] if route.startswith('/zh/') else route
        is_article = base_route.startswith('/insights/') and base_route != '/insights/'
        is_event = base_route.startswith('/events/') and base_route != '/events/'
        if not page.noindex:
            if is_home:
                require(types.count('Organization') == 1, route, 'Expected one Organization')
            if is_profile:
                require(types.count('ProfilePage') == 1, route, 'Expected one ProfilePage')
            if is_article:
                require(types.count('Article') == 1, route, 'Published article needs Article')

        for schema in schemas:
            kind = schema.get('@type')
            require(schema.get('@context') == 'https://schema.org', route, 'Expected schema.org context')
            require(isinstance(kind, str) and bool(kind), route, 'Missing @type')
            if not isinstance(kind, str):
                continue
            counts[kind] += 1
            if kind == 'Organization':
                require(is_home, route, 'Organization should be on a homepage')
                require(schema.get('@id') == ORG and schema.get('url') == ORIGIN + '/', route, 'Incorrect organization identity')
                require(schema.get('name') == 'Princeton Wealth Academy', route, 'Incorrect organization name')
            elif kind == 'ProfilePage':
                require(is_profile, route, 'ProfilePage should describe the founder')
                require(schema.get('url') == page.canonical and schema.get('inLanguage') == page.lang, route, 'Profile URL/language mismatch')
                person = schema.get('mainEntity')
                require(isinstance(person, dict) and person.get('@type') == 'Person' and person.get('@id') == PERSON and person.get('name') == 'Sharon R. Deng' and person.get('url') == ORIGIN + '/about/sharon-deng/', route, 'Missing or inconsistent founder Person')
            elif kind == 'Article':
                require(is_article, route, 'Article on unexpected route')
                require(schema.get('url') == page.canonical and schema.get('inLanguage') == page.lang, route, 'Article URL/language mismatch')
                require(schema.get('headline') == page.h1.strip() and bool(schema.get('description')), route, 'Article title/description mismatch')
                published = schema.get('datePublished')
                modified = schema.get('dateModified')
                require(valid_date(published) and valid_date(modified) and published <= modified, route, 'Invalid article publication/modification dates')
                author = schema.get('author')
                require(isinstance(author, dict) and author.get('@type') == 'Person' and author.get('@id') == PERSON and author.get('name') == 'Sharon R. Deng', route, 'Incorrect article author')
                publisher = schema.get('publisher')
                require(isinstance(publisher, dict) and publisher.get('@type') == 'Organization' and publisher.get('@id') == ORG, route, 'Incorrect article publisher')
            elif kind == 'Event':
                require(is_event, route, 'Event on unexpected route')
                require(schema.get('url') == page.canonical and schema.get('inLanguage') == page.lang, route, 'Event URL/language mismatch')
                require(schema.get('name') == page.h1.strip() and bool(schema.get('description')), route, 'Event title/description mismatch')
                require(valid_date(schema.get('startDate')), route, 'Event needs a valid date')
                location = schema.get('location')
                place = isinstance(location, dict) and location.get('@type') == 'Place'
                virtual = isinstance(location, dict) and location.get('@type') == 'VirtualLocation'
                if place:
                    address = location.get('address')
                    require(bool(location.get('name')) and isinstance(address, dict) and address.get('@type') == 'PostalAddress' and bool(address.get('name')), route, 'Physical event needs a named venue and PostalAddress')
                    require(schema.get('eventAttendanceMode') == 'https://schema.org/OfflineEventAttendanceMode', route, 'Incorrect offline attendance mode')
                elif virtual:
                    require(absolute_url(location.get('url')), route, 'Online event needs a valid meeting URL')
                    require(schema.get('eventAttendanceMode') == 'https://schema.org/OnlineEventAttendanceMode', route, 'Incorrect online attendance mode')
                else:
                    require(False, route, 'Event requires a Place or VirtualLocation')

    if not counts['pages']:
        issues.append(f'{dist}: no HTML pages found')
    for route in ('/', '/zh/', '/about/sharon-deng/', '/zh/about/sharon-deng/'):
        require(route in present, route, 'Expected route missing')
    if fixture_mode:
        expected = {
            '/insights/retirement/phase8-audit-fixture/': ['Article'],
            '/zh/insights/retirement/phase8-audit-fixture/': ['Article'],
            '/events/phase8-audit-fixture/': ['Event'],
            '/zh/events/phase8-audit-fixture/': ['Event'],
            '/events/phase8-online-fixture/': ['Event'],
            '/events/phase8-undated-fixture/': [],
        }
        for route, types in expected.items():
            require(present.get(route) == types, route, f'Fixture must render {types} (found {present.get(route)})')

    print(f"Checked {counts['pages']} pages; {counts['noindex']} noindex pages; " + ', '.join(f'{kind}: {counts[kind]}' for kind in ('Organization', 'ProfilePage', 'Article', 'Event')) + '.')
    for message in issues:
        print('ERROR:', message)
    print(f'{len(issues)} structured-data issue(s).')
    return 1 if issues else 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--dist', type=Path, default=Path('dist'))
    parser.add_argument('--fixtures', action='store_true')
    args = parser.parse_args()
    raise SystemExit(audit(args.dist, args.fixtures))
