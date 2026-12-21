# Phase 7 — Search setup verification

Phase 7 is a technical readiness review, not a guarantee that search engines will index every page. Keep test articles and sample events out of search results until approved. Do not publish unapproved financial content.

## Local checks

From the repository root (Node 22+ and Python 3.10+):

```sh
npm ci
npm run build
python3 scripts/audit-seo.py
python3 scripts/audit-site.py
python3 -m unittest discover -s tests -p 'test_*.py'
node --test tests/indexnow.test.mjs
node scripts/indexnow.mjs --dry-run / /zh/
```

On Windows, use `py -3` instead of `python3` if necessary. The dry run prints URLs and never contacts IndexNow. The unit tests mock network requests.

The GitHub Actions SEO workflow performs the two static audits and the retry/change-detection tests on pull requests. Review the output before merging.

## Live checks after the approved merge

- [ ] [HTTPS homepage](https://princetonwealthacademy.com/) opens without a certificate error; HTTP and www redirect to the preferred HTTPS hostname.
- [ ] [robots.txt](https://princetonwealthacademy.com/robots.txt) allows Googlebot, bingbot and OAI-SearchBot for intended public pages and references the sitemap index.
- [ ] [Sitemap index](https://princetonwealthacademy.com/sitemap-index.xml) opens and each linked child sitemap loads. The four sample article/event URLs must be absent from the sitemap. Phase 9 excludes their pages from production entirely (rather than generating noindex pages).
- [ ] Confirm mobile and desktop navigation work, including the English/Chinese switcher; confirm live Lighthouse reports after any changes.
- [ ] Confirm the deployment workflow is green. The IndexNow job should either report HTTP 200/202 on affected URLs or be skipped because the detector logged **Total changed URLs: 0**.

If the change detector exhausts its retries, deployment can still complete but the separate IndexNow job fails explicitly. The already-deployed changes may not be detected on another deployment; after the underlying network problem is resolved, manually submit **only** the affected URLs (including deletions, as appropriate). For example, replace the example URLs with the affected published paths:

```sh
node scripts/indexnow.mjs --dry-run /about/ /zh/about/
node scripts/indexnow.mjs /about/ /zh/about/
```

A 202 response indicates receipt pending key validation, not guaranteed indexing. Do not repeatedly submit identical URLs or ignore a 429 rate-limit response.

## Google Search Console (owner must verify)

1. Sign in at https://search.google.com/search-console/ and select the verified `princetonwealthacademy.com` property. Do not recreate it if it exists. If property ownership is not verified, follow the DNS TXT verification instructions using Cloudflare; do not delete unrelated DNS records.
2. Open Sitemaps and submit `https://princetonwealthacademy.com/sitemap-index.xml` only if it is not already submitted. Confirm successful processing.
3. In URL Inspection, inspect the homepage, `/zh/`, `/about/sharon-deng/`, and `/education/`. Test Live URL if needed. Record the current indexing status; request indexing for approved pages only if appropriate.
4. In Pages, investigate unexpected exclusions, redirects, blocked pages and crawl failures. Exclusion of sample content is intentional.

## Bing Webmaster Tools (owner must verify)

1. Sign in at https://www.bing.com/webmasters/ and select the verified website (import the Search Console property if necessary).
2. Open Sitemaps and submit the same sitemap index if not already present; verify successful processing.
3. Inspect the same public pages in URL Inspection/Site Explorer and review any errors.
4. Check the IndexNow tab for received submissions and run Site Scan to identify crawl issues. Do not repeatedly resubmit unchanged URLs.

## Phase 7 review deliverables for Mom

- Live robots and sitemap URLs above.
- Google Search Console and Bing Webmaster Tools links, plus screenshots showing the verified property and submitted sitemap status.
- GitHub Actions results from the latest production deployment and SEO audit.
- A note that sample content is not intended for indexing and that indexing is ultimately decided by search engines.
- Obtain approval before advancing to Phase 8 sign-off or real content publishing.
