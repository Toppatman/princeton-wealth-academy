#!/usr/bin/env python3
"""Render synthetic Markdown in an isolated output directory; never deploy it."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / 'src/content'


def article(lang):
    return {
        'title': 'Phase 8 test article' if lang == 'en' else '第八阶段测试文章',
        'description': f'Synthetic CI-only Article fixture ({lang}); never publish.',
        'category': 'Retirement',
        'author': 'Sharon R. Deng, MBA',
        'published': '2030-01-01',
        'updated': '2030-01-02',
    }


def event(lang, title, **details):
    return {
        'lang': lang,
        'title': title,
        'description': f'Synthetic CI-only Event fixture: {title}; never publish.',
        'presentedBy': 'Test presenter',
        'hostedBy': 'Princeton Wealth Academy',
        **details,
    }


fixtures = {
    'insights/retirement/phase8-audit-fixture.md': article('en'),
    'insights/zh/retirement/phase8-audit-fixture.md': article('zh'),
    'events/en/phase8-audit-fixture.md': event('en', 'Phase 8 physical event', date='2030-02-10', location='Fictional test venue', venueAddress='Fictional test address, not a real event'),
    'events/zh/phase8-audit-fixture.md': event('zh', '第八阶段实体活动测试', date='2030-02-10', location='测试地点', venueAddress='虚构测试地址'),
    'events/en/phase8-online-fixture.md': event('en', 'Phase 8 online event', date='2030-02-11', location='Online', onlineEventUrl='https://example.com/fixture'),
    'events/en/phase8-undated-fixture.md': event('en', 'Phase 8 undated event'),
}


def main():
    for name in fixtures:
        if (CONTENT / name).exists():
            raise RuntimeError(f'Fixture path already exists: {name}; refusing to overwrite')
    created = []
    try:
        for name, value in fixtures.items():
            path = CONTENT / name
            with path.open('x', encoding='utf-8') as handle:
                created.append(path)
                handle.write('---\n' + json.dumps(value, ensure_ascii=False) + '\n---\n\nCI-only fixture, never publish.\n')
        # Do not overwrite the normal dist/ directory or leave fixture HTML behind.
        with tempfile.TemporaryDirectory(prefix='.phase8-fixture-', dir=ROOT) as tmp:
            out = Path(tmp) / 'site'
            npm = 'npm.cmd' if os.name == 'nt' else 'npm'
            subprocess.run([npm, 'run', 'build', '--', '--outDir', str(out)], cwd=ROOT, check=True)
            subprocess.run([sys.executable, str(ROOT / 'scripts/audit-structured-data.py'), '--dist', str(out), '--fixtures'], cwd=ROOT, check=True)
    finally:
        for path in created:
            path.unlink(missing_ok=True)
        print('Removed temporary fixture content and isolated output.')


if __name__ == '__main__':
    main()
