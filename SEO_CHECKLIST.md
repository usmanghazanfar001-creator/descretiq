# SEO changes for descretiq.online

Stack: **Flask + Jinja2 on Vercel** (server-rendered; not a JavaScript SPA, so no SSR work was needed).

## How it is organised
| What | Where |
|---|---|
| Title, meta description, H1, breadcrumb label, related-tool links, keyword guide sections | `content/seo.py` |
| FAQ text (used for BOTH the visible FAQ and the FAQPage schema) | `content/faqs.py` |
| JSON-LD (WebSite, Organization, WebApplication, FAQPage, BreadcrumbList) | `content/schema.py` |
| Head tags (canonical, Open Graph, Twitter, JSON-LD) | `templates/base.html` |
| Redirects, asset versioning, cache headers | `app.py` |
| Sitemap, robots | `routes/main.py` |

To change a title/description/FAQ, edit the data file; the page and its schema update together.

## What changed
- Unique title (50–60 chars, keyword first) and description (140–160) on all 28 indexable pages.
- Exactly one H1 per page (the sidebar brand was a second H1 on every page); no skipped heading levels.
- Canonical tags: always `https://descretiq.online/<path>` (built from config, not the request host).
- One-hop 301s for http→https, www→apex, old `*.vercel.app` (LEGACY_DOMAINS) and trailing slash (`/trees/` → `/trees`).
- Sitemap/robots use the canonical origin; sitemap has `lastmod` on every URL; robots points to it.
- Schema: WebSite+Organization (home); WebApplication+FAQPage+BreadcrumbList (tools); FAQ schema is generated from the visible FAQ.
  The old hand-written FAQ JSON-LD had HTML entities like `&middot;` inside the text; that is fixed.
- Keyword content: how to find a recurrence relation (guide), boolean calculator / boolean logic calculator / boolean expression calculator,
  predicate-logic translation guide, transitive-closure how-to, logic vs predicate-logic distinction.
- "Related discrete math tools" with descriptive anchors on every tool page; footer lists every calculator.
- Open Graph/Twitter large-image cards with a new 1200×630 `og-default.png`.
- Performance: removed unused Chart.js (~200 KB, loaded on every page); self-hosted/purged CSS+JS (see PERFORMANCE_A11Y.md); assets get `?v=<hash>` and
  `Cache-Control: max-age=31536000, immutable`; added preconnects; mobile CSS (44px tap targets, no horizontal overflow, 16px inputs).
- Tests: `pytest -q` (67 tests).

## You must do (manual)
1. **Vercel → Domains: make `descretiq.online` the primary domain and set `www.descretiq.online` to redirect to it.**
   The code prefers the apex. If you want `www` instead, set `CANONICAL_DOMAIN=https://www.descretiq.online`.
   Do not leave Vercel redirecting one way and the code the other, or the two will loop.
2. Deploy, then run `pytest -q` locally first (`pip install -r requirements-dev.txt`).
3. Search Console: **submit** `https://descretiq.online/sitemap.xml`; use **URL Inspection → Request indexing** for
   `/boolean-algebra`, `/recurrence-relations`, `/predicate-logic`, `/relations`, `/propositional-logic`, `/`.
4. Search Console: confirm the `http://` and `www` properties show as redirected; they should drop out within weeks.
5. After deploy, check with `curl -sI http://descretiq.online/` (expect one 301 to `https://descretiq.online/`),
   `curl -sI -H "Accept-Encoding: br" https://descretiq.online/` (expect `content-encoding`) and PageSpeed Insights for Core Web Vitals.
6. Backlinks: the biggest lever for average position 31. Submit to course pages, GitHub awesome-lists, Reddit/Stack Exchange answers where genuinely helpful.
7. After editing `static/css/style.css`, `static/js/main.js`, or adding Bootstrap classes/icons, rebuild the assets: `cd tools && npm ci && cd ..` (once), then `python scripts/build_assets.py`. A test fails if you forget. See `PERFORMANCE_A11Y.md`.

## Honest limits
- I could not measure Core Web Vitals or view the site on a phone from here; the changes target them but verify with PageSpeed Insights.
- Google restricts FAQ rich results to a few site types, so FAQPage schema is unlikely to show rich snippets. It is harmless and requested.
- The predicate page offers a translation *guide and examples*, not an automatic English→logic translator, and its copy says so.
- Compression is handled by Vercel's CDN; I did not add Flask-Compress. Verify with the curl command above.
- Rankings cannot be guaranteed; page-3 positions usually also need links and time.

## Update: growth work
See `GROWTH_PLAN.md` (diagnosing the traffic drop, off-site plan, outreach drafts). New pages: `/predicate-logic-translator`, `/guides` and four guides.
Run `python scripts/indexnow.py` after each deploy to notify Bing.
