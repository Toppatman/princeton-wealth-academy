#!/usr/bin/env python3
"""Render synthetic Markdown in an isolated output directory; never deploy it."""
import json
from html.parser import HTMLParser
import xml.etree.ElementTree as ET
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / 'src/content'


def article(lang):
    return {
        'draft': False,
        'title': 'Phase 8 test article' if lang == 'en' else '第八阶段测试文章',
        'description': f'Synthetic CI-only Article fixture ({lang}); never publish.',
        'category': 'Retirement',
        'author': 'Sharon R. Deng, MBA',
        'published': '2030-01-01',
        'updated': '2030-01-02',
    }


def event(lang, title, **details):
    return {
        'draft': False,
        'lang': lang,
        'title': title,
        'description': f'Synthetic CI-only Event fixture: {title}; never publish.',
        'presentedBy': 'Test presenter',
        'hostedBy': 'Princeton Wealth Academy',
        **details,
    }


fixtures = {
    'insights/retirement/phase8-audit-fixture.md': {**article('en'), 'relatedArticles': ['retirement/phase9-default-draft-fixture', 'retirement/phase9-approved-fixture']},
    'insights/zh/retirement/phase8-audit-fixture.md': article('zh'),
    'events/en/phase8-audit-fixture.md': event('en', 'Phase 8 physical event', date='2030-02-10', location='Fictional test venue', venueAddress='Fictional test address, not a real event'),
    'events/zh/phase8-audit-fixture.md': event('zh', '第八阶段实体活动测试', date='2030-02-10', location='测试地点', venueAddress='虚构测试地址'),
    'events/en/phase8-online-fixture.md': event('en', 'Phase 8 online event', date='2030-02-11', location='Online', onlineEventUrl='https://example.com/fixture'),
    'events/en/phase8-undated-fixture.md': event('en', 'Phase 8 undated event'),
    'insights/retirement/phase9-approved-fixture.md': {**article('en'), 'title': 'Phase 9 single-language fixture', 'description': 'Approved English-only test fixture.'},
    'insights/zh/retirement/phase9-approved-fixture.md': {**article('zh'), 'draft': True, 'title': 'Phase 9 hidden article'},
    'insights/retirement/phase9-default-draft-fixture.md': {k: v for k, v in article('en').items() if k != 'draft'},
    'events/zh/phase8-online-fixture.md': event('zh', 'Phase 9 hidden event', draft=True),
    'events/en/phase9-default-draft-fixture.md': {k: v for k, v in event('en', 'Phase 9 default draft event').items() if k != 'draft'},
}


class Links(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.hrefs = set()
        self.alternates = set()
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'a':
            self.hrefs.add(attrs.get('href'))
        if tag == 'link' and 'alternate' in (attrs.get('rel') or '').split():
            self.alternates.add(attrs.get('href'))


def audit_publication(out):
    def check(condition, description):
        if not condition:
            raise RuntimeError(description)

    def page(route):
        return (out / route.strip('/') / 'index.html').read_text(encoding='utf-8')

    blocked = [
        '/zh/insights/retirement/phase9-approved-fixture/',
        '/insights/retirement/phase9-default-draft-fixture/',
        '/zh/events/phase8-online-fixture/',
        '/events/phase9-default-draft-fixture/',
    ]
    approved = [
        '/insights/retirement/phase8-audit-fixture/',
        '/zh/insights/retirement/phase8-audit-fixture/',
        '/insights/retirement/phase9-approved-fixture/',
        '/events/phase8-audit-fixture/',
        '/zh/events/phase8-audit-fixture/',
        '/events/phase8-online-fixture/',
        '/events/phase8-undated-fixture/',
    ]
    sitemap_urls = {
        loc.text for path in out.glob('sitemap-*.xml')
        if path.name != 'sitemap-index.xml'
        for loc in ET.parse(path).getroot().findall('.//{*}loc')
    }
    origin = 'https://princetonwealthacademy.com'
    for route in blocked:
        check(not (out / route.strip('/') / 'index.html').exists(), f'Draft page exists: {route}')
        check(origin + route not in sitemap_urls, f'Draft appears in sitemap: {route}')
    for route in approved:
        check((out / route.strip('/') / 'index.html').is_file(), f'Approved page missing: {route}')
        check(origin + route in sitemap_urls, f'Approved page missing in sitemap: {route}')
    for file in out.rglob('*.html'):
        links = Links(file.read_text(encoding='utf-8'))
        for route in blocked:
            check(route not in links.hrefs and origin + route not in links.hrefs
                  and origin + route not in links.alternates, f'Draft linked from {file}: {route}')
    for prefix in ('', '/zh'):
        article_route = prefix + '/insights/retirement/phase8-audit-fixture/'
        category_route = prefix + '/education/retirement/'
        check(article_route in Links(page(category_route)).hrefs, 'Approved article absent from category')
        check(article_route in Links(page(prefix + '/insights/')).hrefs, 'Approved article absent from insights')
        check(category_route in Links(page(article_route)).hrefs, 'Article missing education breadcrumb')
        check(prefix + '/events/phase8-audit-fixture/' in Links(page(prefix + '/events/')).hrefs,
              'Approved event absent from listing')
        check({origin + '/insights/retirement/phase8-audit-fixture/',
               origin + '/zh/insights/retirement/phase8-audit-fixture/'}
              == Links(page(article_route)).alternates, 'Approved bilingual article must have both alternates')
    for route, fallback in [('/insights/retirement/phase9-approved-fixture/', '/zh/insights/'),
                            ('/events/phase8-online-fixture/', '/zh/events/')]:
        links = Links(page(route))
        check(not links.alternates, f'Unpublished translation exposed: {route}')
        check(fallback in links.hrefs, f'Missing language landing fallback: {route}')
    related = Links(page('/insights/retirement/phase8-audit-fixture/')).hrefs
    check('/insights/retirement/phase9-approved-fixture/' in related, 'Approved related article missing')
    resources = page('/resources/guides/')
    check('Phase 9 approved resource fixture' in resources, 'Approved resource missing')
    check('Phase 9 hidden resource fixture' not in resources, 'Explicit draft resource exposed')
    check('Phase 9 default draft resource fixture' not in resources, 'Default draft resource exposed')
    print('Publication checks passed: only approved pages/resources, sitemap and links; bilingual fallback and category links.')


def main():
    for name in fixtures:
        if (CONTENT / name).exists():
            raise RuntimeError(f'Fixture path already exists: {name}; refusing to overwrite')
    resource_file = ROOT / 'src/data/resourceEntries.ts'
    original_resources = resource_file.read_bytes()
    created = []
    try:
        for name, value in fixtures.items():
            path = CONTENT / name
            with path.open('x', encoding='utf-8') as handle:
                created.append(path)
                handle.write('---\n' + json.dumps(value, ensure_ascii=False) + '\n---\n\nCI-only fixture, never publish.\n')
        # Exercise resource visibility as well, using an existing public URL.
        resource_fixtures = [
            {'id': 'phase9-resource-approved', 'title': 'Phase 9 approved resource fixture', 'draft': False},
            {'id': 'phase9-resource-hidden', 'title': 'Phase 9 hidden resource fixture', 'draft': True},
            {'id': 'phase9-resource-default', 'title': 'Phase 9 default draft resource fixture'},
        ]
        entries = [
            {**item, 'category': 'guides', 'locale': 'en', 'description': 'CI-only resource',
             'href': '/education/', 'format': 'Webpage'}
            for item in resource_fixtures
        ]
        with resource_file.open('a', encoding='utf-8') as handle:
            handle.write('\nresourceEntries.push(...' + json.dumps(entries) + ' as ResourceEntry[]);\n')
        # Do not overwrite the normal dist/ directory or leave fixture HTML behind.
        with tempfile.TemporaryDirectory(prefix='.phase8-fixture-', dir=ROOT) as tmp:
            out = Path(tmp) / 'site'
            npm = 'npm.cmd' if os.name == 'nt' else 'npm'
            subprocess.run([npm, 'run', 'build', '--', '--outDir', str(out)], cwd=ROOT, check=True)
            subprocess.run([sys.executable, str(ROOT / 'scripts/audit-structured-data.py'), '--dist', str(out), '--fixtures'], cwd=ROOT, check=True)
            audit_publication(out)
    finally:
        resource_file.write_bytes(original_resources)
        for path in created:
            path.unlink(missing_ok=True)
        print('Removed temporary fixture content and isolated output.')


if __name__ == '__main__':
    main()
