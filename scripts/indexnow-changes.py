"""Compare a successful local build with the currently deployed sitemap and pages."""
import json
import os
import sys
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse, unquote
import xml.etree.ElementTree as ET

SITE = "https://princetonwealthacademy.com"
DIST = Path("dist")
RETRYABLE_STATUS = {408, 429, 500, 502, 503, 504}
MAX_ATTEMPTS = 3
MAX_RETRY_DELAY = 60


def retry_delay(attempt, retry_after=None):
    if retry_after:
        try:
            seconds = float(retry_after)
        except ValueError:
            try:
                when = parsedate_to_datetime(retry_after)
                if when.tzinfo is None:
                    when = when.replace(tzinfo=timezone.utc)
                seconds = (when - datetime.now(timezone.utc)).total_seconds()
            except (TypeError, ValueError, OverflowError):
                seconds = 2 ** attempt
        # Do not retry earlier than the server requested if the delay is too long.
        if seconds > MAX_RETRY_DELAY:
            return None
        return max(0, seconds)
    return 2 ** attempt


def fetch(url):
    request = Request(url, headers={
        "User-Agent": "PWA-IndexNow/1.0",
        "Cache-Control": "no-cache",
    })
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            with urlopen(request, timeout=20) as response:
                return response.read()
        except HTTPError as error:
            if error.code in (404, 410):
                return None
            if error.code not in RETRYABLE_STATUS or attempt == MAX_ATTEMPTS:
                raise
            delay = retry_delay(attempt, error.headers.get("Retry-After") if error.headers else None)
            if delay is None:
                raise
            reason = f"HTTP {error.code}"
        except (URLError, TimeoutError) as error:
            if attempt == MAX_ATTEMPTS:
                raise
            delay = retry_delay(attempt)
            reason = str(error)
        print(f"{reason} for {url}; retrying in {delay:g}s ({attempt + 1}/{MAX_ATTEMPTS})", file=sys.stderr)
        time.sleep(delay)


def sitemap_urls(data):
    root = ET.fromstring(data)
    if root.tag.split("}")[-1] != "urlset":
        raise ValueError("Expected a sitemap urlset.")
    return {loc.text for loc in root.findall("{*}url/{*}loc") if loc.text}


def local_urls():
    urls = set()
    for sitemap in DIST.glob("sitemap-*.xml"):
        if sitemap.name != "sitemap-index.xml":
            urls.update(sitemap_urls(sitemap.read_bytes()))
    if not urls:
        raise RuntimeError("No local sitemap URLs found.")
    return urls


def live_urls():
    data = fetch(f"{SITE}/sitemap-index.xml")
    if data is None:
        raise RuntimeError("Live sitemap unavailable.")
    root = ET.fromstring(data)
    if root.tag.split("}")[-1] != "sitemapindex":
        raise ValueError("Expected a sitemap index.")
    urls = set()
    for loc in root.findall("{*}sitemap/{*}loc"):
        if not loc.text or urlparse(loc.text).scheme != "https" or urlparse(loc.text).netloc != urlparse(SITE).netloc:
            raise ValueError(f"Unexpected sitemap URL: {loc.text}")
        data = fetch(loc.text)
        if data is None:
            raise RuntimeError("Live child sitemap unavailable.")
        urls.update(sitemap_urls(data))
    if not urls:
        raise RuntimeError("No live sitemap URLs found.")
    return urls


def local_file(url):
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.netloc != urlparse(SITE).netloc:
        raise ValueError(f"Unexpected page URL: {url}")
    path = unquote(parsed.path).strip("/")
    target = DIST / path
    if not target.resolve().is_relative_to(DIST.resolve()):
        raise ValueError(f"Unexpected local path: {url}")
    return target if target.is_file() else target / "index.html"


def changed_urls():
    current = local_urls()
    previous = live_urls()
    changed = set()
    # Compare actual rendered bytes, including shared layout changes.
    for url in sorted(current):
        file = local_file(url)
        if not file.is_file():
            raise RuntimeError(f"Missing build file: {url}")
        if url not in previous or fetch(url) != file.read_bytes():
            changed.add(url)
            print(f"Added or updated: {url}")
    # Notify removed published pages, but do not submit existing noindex pages.
    for url in sorted(previous - current):
        if not local_file(url).is_file():
            changed.add(url)
            print(f"Deleted: {url}")
    return changed


def main():
    changed = sorted(changed_urls())
    print(f"Total changed URLs: {len(changed)}")
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            output.write(f"urls={json.dumps(changed)}\n")


if __name__ == "__main__":
    main()
