# Phase 9 — Content upload and approval workflow

Source of scope: `instructions2.txt`. Phase 9 is not complete until Mom has supplied and approved real content and reviewed its presentation. The publishing mechanism is ready. The initial About and Founder copy has been received in both languages and is staged for owner review; other substantive content is still pending.

## Intake and review

| Material | English | Chinese | Where it goes |
| --- | --- | --- | --- |
| Academy description and mission (team details not supplied) | Received; review pending | Received; review pending | `src/pages/about/index.astro` and `src/pages/zh/about/index.astro` |
| Sharon's biography and credentials (photo not supplied) | Received; review pending | Received; review pending | `src/pages/about/sharon-deng.astro` and `src/pages/zh/about/sharon-deng.astro` |
| Educational articles with author, dates and sources | Await owner | Await owner | `src/content/insights/` |
| Workshop descriptions and confirmed scheduling details | Await owner | Await owner | `src/content/events/` |
| FAQs, guides, checklists, videos and workshop materials | Await owner | Await owner | `src/data/resourceEntries.ts` and approved linked pages/files |

For each item, record the owner approval, final wording, language, intended URL, publication date if relevant, verified sources, and permission to publish any third-party assets. Do not invent a translation, credential, event time or source. Request approval for each language separately. Do not infer pending information.

The About and Founder page copy lives in `src/data/aboutContent.ts`, with shared bilingual components and styles. Its prose comes from the provided website-copy emails, excluding the email signatures. Review both page versions before merge, including the founder's current registration titles and any required disclosures. The supplied Chinese brand name is 普林财富; the existing site's other labels still use 普林斯顿财富学院 pending owner confirmation. Do not invent team information or a photo.

## Publishing gate

Markdown articles and events now have a frontmatter field `draft` which defaults to `true`. Resource entries likewise must explicitly use `draft: false` to appear in production. Keep content draft or absent until it is approved. A local `npm run dev` preview displays drafts for review; the production build generates only explicitly approved article/event pages and resource listings. Draft articles and events preview with noindex and no structured data. The current demo entries are explicitly draft: their pages are not built in production, not linked in public lists, and not in the sitemap. Their existing slugs may be reused for real content only after replacing the demo text and obtaining approval. Approved items render at their existing URL conventions without editing SEO exclusion lists.

**Important:** the repository may be publicly readable and everything in `public/` is copied into a production build, regardless of the draft flag. Do not commit confidential, private or unapproved source documents, photographs, PDFs or other assets to a public repository. Keep them locally or in an authorized private review channel until they may be shared publicly. About pages are static; their text changes require review in a separate PR before merge.

## Article template

Use `src/content/insights/<category-slug>/<article-slug>.md` for English and `src/content/insights/zh/<category-slug>/<article-slug>.md` for Chinese. Match category slugs in `src/data/educationCategories.ts`, use stable lowercase URL slugs, and use the same slug path across translations. Each language is approved separately. The category page automatically lists approved articles based on this path and the article links back to it.

```yaml
---
draft: true
title: "REPLACE with reviewed title"
description: "REPLACE with reviewed summary"
category: "Retirement"
author: "Sharon R. Deng, MBA"
published: YYYY-MM-DD
updated: YYYY-MM-DD
references: []
relatedArticles: []
---
```

This is an illustrative template, not build-ready content. Replace date placeholders with actual approved dates, add real sources (`title`, `url`), then put the approved article body below the frontmatter. Start body headings at H2; the layout creates the H1. Related article IDs are collection IDs without .md, e.g. `retirement/article-slug` or `zh/retirement/article-slug`. Only visible entries resolve to links.

## Workshop template

Use `src/content/events/en/<event-slug>.md` and `src/content/events/zh/<event-slug>.md`. The folder and `lang` must agree. Use actual confirmed details only; omit unknown dates, locations and addresses. The current date field displays a calendar date in UTC, not a meeting time. If the owner supplies an exact event time, preserve its time zone in the event model/UI before publication.

```yaml
---
draft: true
lang: en
title: "REPLACE with reviewed title"
description: "REPLACE with reviewed summary"
presentedBy: "REPLACE with confirmed presenter"
hostedBy: "REPLACE with confirmed host"
whatYouWillLearn: []
relatedResources: []
---
```

For a genuine confirmed workshop add `date`, `location` and `venueAddress` for a physical event or `onlineEventUrl` for an online event. Add approved learning objectives, related links, body content and post-event resources using the existing collection fields. Do not turn a sample into a public workshop just to exercise the schema.

## Resources and FAQs

Use the typed examples in `src/data/resourceEntries.ts`. Confirm the locale, category, title, summary, destination, format and publication approval. Put public-ready PDFs in `public/resources/` only after approval, and verify their actual links. Publish longer FAQ answers as accessible reviewed HTML/Markdown pages and link them from the FAQ category; use descriptive titles and real destinations, not placeholder links.

## Review and release

1. Pull main; create a content-specific branch.
2. Insert approved text and public-ready assets; use draft mode for local preview (not a privacy control).
3. Run `npm run dev`; review desktop and mobile display and bilingual names, typography, links, dates, images, and layout with Mom.
4. Set `draft: false` only on each approved language/item. Keep unfinished translations unpublished.
5. Run `npm run build`, `python3 scripts/audit-seo.py`, `python3 scripts/audit-site.py`, `python3 scripts/audit-structured-data.py`, and `python3 scripts/test-structured-data-fixtures.py` (Windows: `py -3` if needed). Check that drafts are absent and approved lists, links and sitemap are correct.
6. Open a PR, review CI and the actual content with Mom, then merge only after approval.
7. Confirm deployment and IndexNow, visit the live approved pages, validate Article/Event markup using the Rich Results Test/Schema.org validator where applicable, and use Search Console URL Inspection for important public URLs. Check search indexing over time.

## Owner sign-off

- [ ] Academy description and mission reviewed in both languages
- [ ] Biography/credentials confirmed and approved
- [ ] Approved articles and translations uploaded; sources verified
- [ ] Approved workshops and resources uploaded or owner records that none are available yet
- [ ] FAQs reviewed and linked
- [ ] Mobile readability and all important internal links reviewed
- [ ] SEO, sitemap, structured data and deployment checked
- [ ] Mom approves Phase 9 before proceeding to Phase 10
