#!/usr/bin/env python3
"""Validate the CMS-to-Astro content contract and built admin page."""
import json
import re
from pathlib import Path
import urllib.parse
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
config_path = ROOT / 'public/admin/config.json'
config = json.loads(config_path.read_text(encoding='utf-8'))


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


check((DIST / 'admin/config.json').read_bytes() == config_path.read_bytes(), 'CMS configuration not copied by Astro')
html = (DIST / 'admin/index.html').read_text(encoding='utf-8')
check('name="robots" content="noindex, nofollow"' in html, 'CMS must stay out of search results')
check('href="/admin/config.json"' in html and 'rel="cms-config-url"' in html, 'CMS configuration is not linked')
check('https://unpkg.com/@sveltia/cms/dist/sveltia-cms.js' in html, 'Sveltia script is not linked')
backend = config['backend']
check(backend['name'] == 'github' and backend['repo'] == 'Toppatman/princeton-wealth-academy'
      and backend['branch'] == 'main', 'Unexpected publication repository/branch')
check(not any(re.search(r'token|secret|password|private.?key', key, re.I) for key in backend),
      'Authentication secrets must not be embedded in public configuration')
workflow = config['publish_mode']
check(workflow['type'] == 'editorial_workflow' and workflow['direct_publish'] is False
      and workflow['direct_asset_changes'] is False, 'Review workflow weakened')
locales = config['i18n']
check(locales['locales'] == ['en', 'zh'] and locales['default_locale'] == 'en'
      and locales['initial_locales'] == ['en'] and locales['omit_default_locale_from_file_path'] is True,
      'CMS locales must match the existing Astro paths')
categories = dict((slug, title) for title, slug in re.findall(
    r'title: "([^"]+)",\s*slug: "([^"]+)"', (ROOT / 'src/data/educationCategories.ts').read_text(encoding='utf-8')))
collections = config['collections']
check(len(collections) == len(categories) and {c['name'] for c in collections} == set(categories),
      'CMS collections must match the education taxonomy')
for c in collections:
    slug = c['name']
    check(c['folder'] == 'src/content/insights/{{locale}}/' + slug and c['i18n'] is True,
          f'{slug}: wrong CMS content path')
    check(c['extension'] == 'md' and c['format'] == 'yaml-frontmatter', f'{slug}: not portable Markdown')
    fields = {field['name']: field for field in c['fields']}
    check(set(fields) == {'draft', 'title', 'description', 'category', 'author', 'published',
                         'updated', 'body', 'references', 'relatedArticles'}, f'{slug}: article schema mismatch')
    check(fields['draft']['default'] is True and fields['draft']['i18n'] is True,
          f'{slug}: each language must default to unpublished')
    check(fields['category']['default'] == categories[slug] and fields['author']['default'] == 'Sharon R. Deng, MBA',
          f'{slug}: fixed metadata mismatch')
    check(fields['body']['widget'] == 'markdown', f'{slug}: must save Markdown article body')
    for date in ('published', 'updated'):
        check(fields[date]['widget'] == 'datetime' and fields[date]['type'] == 'date', f'{slug}: date format mismatch')
for sitemap in DIST.glob('sitemap-*.xml'):
    for loc in ET.parse(sitemap).getroot().findall('.//{*}loc'):
        check(not urllib.parse.urlsplit(loc.text or '').path.startswith('/admin'), 'CMS URL in sitemap')
print(f'CMS contract passed for {len(collections)} categories and two locales.')
