import json
import os
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from urllib.parse import urlparse, unquote
import xml.etree.ElementTree as ET

SITE = "https://princetonwealthacademy.com"
DIST = Path("dist")


def fetch(url):
    request = Request(url, headers={
        "User-Agent": "PWA-IndexNow/1.0",
        "Cache-Control": "no-cache"
    })

    try:
        with urlopen(request, timeout=20) as response:
            return response.read()
    except HTTPError as error:
        if error.code in (404, 410):
            return None
        raise


def sitemap_urls(data):
    root = ET.fromstring(data)
    return {
        loc.text
        for loc in root.findall("{*}url/{*}loc")
        if loc.text
    }


def local_urls():
    urls = set()
    for sitemap in DIST.glob("sitemap-*.xml"):
        urls.update(sitemap_urls(sitemap.read_bytes()))
    if not urls:
        raise RuntimeError("No local sitemap URLs found.")
    return urls


def live_urls():
    data = fetch(f"{SITE}/sitemap-index.xml")

    if data is None:
        raise RuntimeError("Live sitemap unavailable.")

    root = ET.fromstring(data)
    urls = set()

    for loc in root.findall("{*}sitemap/{*}loc"):
        data = fetch(loc.text)
        if data is None:
            raise RuntimeError("Live child sitemap unavailable.")
        urls.update(sitemap_urls(data))

    return urls


def local_file(url):
    path = unquote(urlparse(url).path).strip("/")
    target = DIST / path

    if target.is_file():
        return target

    return target / "index.html"


current = local_urls()
previous = live_urls()
changed = set()

# Find new and updated pages.
for url in sorted(current):
    file = local_file(url)

    if not file.is_file():
        raise RuntimeError(f"Missing build file: {url}")

    if fetch(url) != file.read_bytes():
        changed.add(url)
        print(f"Added or updated: {url}")

# Find deleted pages.
for url in sorted(previous - current):
    if not local_file(url).is_file():
        changed.add(url)
        print(f"Deleted: {url}")

print(f"Total changed URLs: {len(changed)}")

# Pass the URLs to GitHub Actions.
if "GITHUB_OUTPUT" in os.environ:
    with open(os.environ["GITHUB_OUTPUT"], "a") as output:
        output.write(
            f"urls={json.dumps(sorted(changed))}\n"
        )