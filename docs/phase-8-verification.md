# Phase 8 — Structured data sign-off

The project uses JSON-LD with schema.org. Organization and Person/ProfilePage describe the approved website identity and founder. Article and Event are generated from their content collections. The existing demonstration articles and sample workshops were noindex in Phase 8; in Phase 9 they are excluded from production builds entirely; do not publish fictional event details to satisfy a search test.

## Automated validation

```sh
npm ci
npm run build
python3 scripts/audit-structured-data.py
```

The SEO workflow audits the regular production build. It also runs a separate test build with ephemeral fixtures to verify both article languages, physical and online event markup, and suppression of incomplete Event markup. Phase 9 adds approval, internal-link, sitemap, and translation regression checks. The fixtures are created only in the audit job, removed in a `finally` block, and built to a temporary output directory, not `dist/`. They must never be committed/published. The audit is a project-specific JSON-LD regression check, not Google's official Rich Results Test.

## Official manual validation (after approved merge)

Open https://search.google.com/test/rich-results and test each live URL:

- [ ] https://princetonwealthacademy.com/
- [ ] https://princetonwealthacademy.com/zh/
- [ ] https://princetonwealthacademy.com/about/sharon-deng/
- [ ] https://princetonwealthacademy.com/zh/about/sharon-deng/

Verify Organization on both homepages, and ProfilePage with Person on both founder profiles. Keep screenshots of results; recommended-field warnings are not automatically errors, and fields must represent real reviewed content. Use https://validator.schema.org/ for schema.org validation beyond Google's supported rich results.

Article and Event templates are verified by CI fixtures, not by a live rich-results test on sample content. Once the first real English and Chinese articles and a confirmed public workshop are approved and published, run the official tests on their URLs. Google requires a physical venue for its Event rich-result experience; online events can still use schema.org VirtualLocation. When actual event times become available, preserve and display the actual date, time and time zone; the current date-only format is intended for unknown hours. Add representative images, full founder biography and organization details when approved. Do not invent them.

## Review deliverable

Share Google test results, the GitHub Actions audit results, and the known outstanding content-dependent validations with Mom. Correct critical validation errors; distinguish optional warnings from real problems. Google ultimately decides whether search enhancements appear. Obtain approval before Phase 9 content upload.

References:
- https://developers.google.com/search/docs/appearance/structured-data/organization
- https://developers.google.com/search/docs/appearance/structured-data/profile-page
- https://developers.google.com/search/docs/appearance/structured-data/article
- https://developers.google.com/search/docs/appearance/structured-data/event
- https://developers.google.com/search/docs/appearance/structured-data/sd-policies
