import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError, URLError

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/indexnow-changes.py'
spec = importlib.util.spec_from_file_location('indexnow_changes', SCRIPT)
changes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(changes)


def error(status, headers=None):
    return HTTPError(changes.SITE, status, 'test', headers or {}, None)


def reply(body):
    response = Mock()
    response.__enter__ = Mock(return_value=response)
    response.__exit__ = Mock(return_value=False)
    response.read.return_value = body
    return response


class IndexNowChangeTests(unittest.TestCase):
    @patch.object(changes.time, 'sleep')
    @patch.object(changes, 'urlopen')
    def test_transient_503_recovers(self, open_url, sleep):
        open_url.side_effect = [error(503), reply(b'ok')]
        self.assertEqual(changes.fetch(changes.SITE), b'ok')
        self.assertEqual(open_url.call_count, 2)
        sleep.assert_called_once_with(2)

    @patch.object(changes.time, 'sleep')
    @patch.object(changes, 'urlopen')
    def test_retry_after(self, open_url, sleep):
        open_url.side_effect = [error(429, {'Retry-After': '7'}), reply(b'ok')]
        self.assertEqual(changes.fetch(changes.SITE), b'ok')
        sleep.assert_called_once_with(7)

    @patch.object(changes.time, 'sleep')
    @patch.object(changes, 'urlopen')
    def test_retry_limit(self, open_url, sleep):
        open_url.side_effect = URLError('offline')
        with self.assertRaises(URLError):
            changes.fetch(changes.SITE)
        self.assertEqual(open_url.call_count, 3)
        self.assertEqual(sleep.call_count, 2)

    @patch.object(changes.time, 'sleep')
    @patch.object(changes, 'urlopen')
    def test_not_found_is_not_retried(self, open_url, sleep):
        open_url.side_effect = error(404)
        self.assertIsNone(changes.fetch(changes.SITE))
        sleep.assert_not_called()

    @patch.object(changes.time, 'sleep')
    @patch.object(changes, 'urlopen')
    def test_permanent_error_is_not_retried(self, open_url, sleep):
        open_url.side_effect = error(403)
        with self.assertRaises(HTTPError):
            changes.fetch(changes.SITE)
        sleep.assert_not_called()

    def test_changed_new_deleted_and_unchanged_urls(self):
        base = changes.SITE
        unchanged, updated, added, deleted, draft = [base + '/' + name + '/' for name in ('same', 'updated', 'added', 'deleted', 'draft')]
        with tempfile.TemporaryDirectory() as tmp, patch.object(changes, 'DIST', Path(tmp)):
            for slug in ('same', 'updated', 'added', 'draft'):
                directory = Path(tmp) / slug
                directory.mkdir()
                (directory / 'index.html').write_bytes(b'new')
            with patch.object(changes, 'local_urls', return_value={unchanged, updated, added}), patch.object(changes, 'live_urls', return_value={unchanged, updated, deleted, draft}), patch.object(changes, 'fetch', side_effect=lambda url: b'new' if url == unchanged else b'old') as fetch:
                self.assertEqual(changes.changed_urls(), {updated, added, deleted})
                self.assertEqual(fetch.call_count, 2)

    def test_sitemap_index_not_mistaken_for_urlset(self):
        self.assertEqual(changes.sitemap_urls(b'<urlset><url><loc>https://example.com/</loc></url></urlset>'), {'https://example.com/'})
        with self.assertRaises(ValueError):
            changes.sitemap_urls(b'<sitemapindex/>')
