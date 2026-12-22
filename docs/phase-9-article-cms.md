# Phase 9 — Educational article CMS

## Architecture

Sveltia CMS is a separate browser-based editing application at `/admin/`. Astro and GitHub Pages remain unchanged as the public site framework and host. Article files remain Markdown with YAML frontmatter, in the existing `src/content/insights/<category>/<slug>.md` and `src/content/insights/zh/<category>/<slug>.md` paths. The seven education categories are collections. English is the default language; enable the Chinese locale in an entry's menu when a reviewed translation exists. Both languages share the same URL slug. Store only approved, non-sensitive material in the Git repository; drafts are excluded from the deployed website, but branches, PRs and images in a public repository are not private.

The site reads article data directly from the Markdown, not from a Sveltia service. The admin page loads Sveltia from unpkg, independently of the public articles. It is noindex and excluded from the sitemap. No authentication token or password belongs in this repository or configuration.

## Local verification before merge

1. From a clean working tree, run `git fetch origin`, then `git switch phase-9-article-cms` and `npm ci`.
2. Run `npm run dev`. Open `http://localhost:4321/admin/index.html` (use the actual port).
3. In a supported browser (e.g. Chrome or Edge), select local repository mode and select the repository root. No GitHub token is needed for local editing.
4. Confirm seven collections. Open the existing retirement draft, confirm its English and Chinese versions, and do not publish it.
5. Create a disposable article locally. Confirm its English file path and frontmatter, enable Chinese and verify its paired path and separate draft flag. Use Heading 2 within the body. Check local article and category pages, then delete only the disposable files. Inspect `git status` to make sure no real content changed.
6. Stop the dev server, run `npm run build`, then `python scripts/audit-cms.py`, `python scripts/audit-seo.py`, `python scripts/audit-site.py` and `python scripts/audit-structured-data.py`. Confirm the disposable draft never appears in a production build.

## Remote sign-in (owner setup still required)

For an initial owner-only test, Sveltia's Sign In with Token can use a GitHub fine-grained PAT scoped to this repository, with Contents and Pull requests read/write. Generate and enter it yourself in the CMS login; never send it to anyone, commit it, or share your account with another editor. Use a short expiry and revoke it after testing. The default OAuth sign-in is not configured for GitHub Pages.

For the founder's everyday use, prefer [Sveltia CMS Additions](https://sveltiacms.app/docs/additions/setup), which provides its own username/password accounts and roles using a Cloudflare Worker. Follow its deploy wizard in your Cloudflare account, then update only the backend section of `public/admin/config.json` to include `"auth_type": "additions"` and `"base_url": "https://YOUR-ACTUAL-WORKER-URL"`. Use the real deployed URL, not this example. Complete the wizard, connect only this GitHub repository, restrict allowed domains, assign the founder an editor account, and review the service's security checklist. Verify editor permissions and test sign-in on the live admin page. Keep passwords, GitHub App keys and tokens out of Git. Protect main with required pull-request review and passing checks where available. UI workflow settings alone are not access controls. Configure remote login in a follow-up PR after the owner supplies the non-secret Worker endpoint.

## Everyday publishing

- Founder opens the admin page and signs in, selects a category, and creates an article. Add title, summary, body and real sources; use H2/H3 rather than an extra H1. Supply alt text for images. The author and category value are assigned automatically.
- Keep **Keep unpublished** ON while drafting. The CMS editorial workflow saves changes to a review branch/PR, not directly to main. Send the entry for review. The website owner must review accuracy, wording, sources and translations. Use GitHub PR review and CI as the publication gate.
- Only after approval, turn **Keep unpublished** OFF for each approved locale. Verify the PR contains the intended content and the checks pass before merging. Merging with the flag still ON does not publish an article. Do not create a Chinese placeholder if a translation is unavailable.
- After merge, the GitHub Pages deployment builds the static site. Verify the article, education category, Insights page, sitemap and IndexNow deployment log. Do not change an existing article slug or category casually: doing so changes the public URL.
- Only the educational article collections are managed by this CMS. Events, resources, About, founder bio, site design and configuration remain under the technical workflow.

## Portability

A future Git-backed CMS (e.g. Decap CMS or Pages CMS) can be configured against the same Markdown files. Preserve paths, frontmatter names, language pairing, author value and approval flags. Translate the CMS settings and authentication/workflow, then test on a new branch. A hosted database/API CMS would require importing the Markdown and adapting Astro's content loader (or exporting compatible Markdown). Sveltia does not own or lock the content; Git history remains available. Never delete or rewrite Markdown merely to replace the admin UI.

## Sign-off

- [ ] Local editor reads and writes actual expected paths and valid frontmatter.
- [ ] CI build, CMS contract, SEO and publication-safety checks pass.
- [ ] Owner approves the editor and reviews PR before merge.
- [ ] Founder authentication and permissions configured and tested.
- [ ] Owner approves real article copy and translations before publishing.
