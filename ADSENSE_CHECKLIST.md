# AdSense "Low value content" – what was changed and what only you can do

## Changed in code
- **Study guide on every calculator page** (`content/*.py`, `templates/_study_guide.html`): overview, key ideas,
  2 worked examples, common mistakes, applications, self-test questions. Pages went from ~500 to ~1,000–1,770 words.
  All numeric examples are recomputed by `python tests/verify_guides.py`.
- **New content/trust pages:** About, Contact, Editorial & Accuracy Policy, Glossary (60 terms), Learning Path.
- **Per-page meta descriptions** (a template bug made every page share one description).
- **Ads/indexing hygiene:** no ads and `noindex` on login, register, account, history, quiz, practice and 404/500 pages;
  sitemap no longer lists login/register/gated pages; `Mediapartners-Google` allowed in robots.txt.
- **AdSense ID bug:** the script needs `ca-pub-…`, ads.txt needs `pub-…`; both are now derived from one env var, and
  ads.txt falls back to the committed file instead of being empty.
- **Privacy policy:** explicit third-party ad-cookie disclosure, accurate data/retention/localStorage details, EEA/UK note.
- **Home page:** removed usage counters that show 0 on a new site; the "Take a quiz" button no longer sends visitors to a login wall.
- Removed the unused hard-coded `TEAM` list. Do not publish invented people (AdSense "misleading representation" policy).

## Only you can do these
1. **Set env vars on Vercel:** `CONTACT_EMAIL` (a real inbox), `ADSENSE_PUBLISHER_ID`, optionally `SITE_OWNER_NAME`.
   Without CONTACT_EMAIL the site shows a visible placeholder and logs a warning.
2. **Read and edit About / Editorial Policy in your own voice.** They are drafts; make sure every statement is true for you
   (e.g. add your name and background if you want to).
3. **EEA/UK consent:** AdSense requires a Google-certified consent management platform for visitors in the EEA/UK.
   Enable Google's free message under AdSense → Privacy & messaging, rather than relying only on the custom banner.
4. **Search Console:** add the site, submit `/sitemap.xml`, and confirm key pages are indexed.
5. **Wait, then request review.** Google's message mentions "consistent presence" and "user interest". Deploy, let pages get
   crawled (typically a couple of weeks), keep publishing, then click *Request review* once. Repeated early requests don't help.
6. **Keep adding substance.** Next best steps: one standalone article per topic for common questions
   (e.g. "How to build a truth table"), and real traffic from search, communities, or course pages.
7. Optional cleanup: legacy unregistered templates (`pricing.html`, `refund_policy.html`, `privacy.html`, `terms.html`,
   `billing_success.html`) mention payments that no longer exist; delete them.

## Run the checks
    python tests/verify_guides.py   # math in worked examples
    python tests/test_site.py       # meta tags, ads exclusions, sitemap, ads.txt, privacy text
