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

## Update (Dec 29, 2026): response to the "Low value content" decision
**Added in code**
- Five new in-depth guides (`content/articles_extra.py`, 790-930 words each, with worked examples, FAQs, references and common
  mistakes): pigeonhole principle, inclusion-exclusion, modular arithmetic, BFS vs DFS, Kruskal vs Prim. Every number in them is
  recomputed by `tests/test_extra_articles_math.py` (brute force or the calculators' own engines). The site then had 19 guides.
- Calculator pages link to the matching new guides; each guide links back to its calculator and to related guides.
- Sitemap entries, per-page social cards (`static/img/og/`) and lastmod records for the new pages.
- About page: guide count, how content is verified, and a disclosure of the optional AI tutor (shown only when it is enabled).

**What this message really measures (and what code cannot fix)**
Google's text asks for "substantial unique value", "a consistent presence on the web" and "a level of user interest". The first
is content, which is now much stronger. The other two are about time and audience: a site that is only weeks old with little
organic traffic often gets this message even when the pages are good.

**Suggested plan before clicking "Request review" (once)**
1. Deploy, then in Search Console submit `/sitemap.xml` and use URL Inspection -> Request indexing on the 5 new guides.
2. Wait until most pages show as "Indexed" (Pages report), and keep publishing roughly 1-2 guides a week. Candidates:
   proof by contradiction, Bayes' theorem, Karnaugh maps, finite automata (DFA) examples, topological sort, binary search trees.
3. Get real visitors: share individual guides in relevant communities (e.g. r/learnmath, course forums, university pages) and
   ask for links from course resources. Search impressions and clicks in Search Console are the "user interest" signal.
4. Read About and Editorial Policy once more and make sure every sentence is true for you; add your name via `SITE_OWNER_NAME`.
5. Request review after a few weeks of indexed pages and some organic traffic, not immediately.
Do not add ad units, change content wholesale, or spam review requests while waiting.

## Update 2 (Jan 2027): five more guides and better calculation methods
- Five more guides (`register_more` in `content/articles_extra.py`): Bayes' theorem, Karnaugh maps, DFA examples, topological
  sort, proof by contradiction. The site now has 24 guides. Their numbers are verified in `tests/test_extra_articles_math.py`.
- **Probability calculator:** exact fraction arithmetic (no more 0.33333333333333337), fractions such as `1/6` accepted,
  validation of impossible inputs, and a plain-counts ("out of 10,000 cases") explanation of Bayes' theorem.
- **Boolean calculator:** the minimal SOP is now an exact minimum (fewest terms, then fewest literals) instead of a greedy
  choice, and a colour-coded Karnaugh map is drawn for 2-4 variables. Verified against brute force in `tests/test_calculation_methods.py`.
- **GCD calculator:** "Show Step-by-Step Solution" toggle with numbered `a = b x q + r` steps, swap/negative/zero handling,
  a dynamic explanation of why the last non-zero remainder is the GCD, and clearer validation messages (`tests/test_gcd_step_mode.py`).
- Next guide ideas: binary search trees and traversals, finite-state machine minimisation, relations and equivalence classes,
  Hamming codes, recurrence relations by characteristic equation.

## Update 3: GCD panel links to Bezout / extended Euclid, and a memory-exhaustion bug fixed
- The step-by-step GCD panel now ends with Bezout's identity (`6 = (-1)(48) + (3)(18)`), the modular inverse when gcd = 1, and a
  button that sends the same numbers to the existing Extended Euclidean Algorithm card (no duplicate calculator).
- **Security/stability fix (existing bug):** `extended_gcd()` built its worked back-substitution text in a way that grows ~1.6x per
  division step: 15-digit inputs took 16 s and 123 MB, 17-digit inputs were killed for memory. Anyone could hang a serverless
  function with one request to `/api/numtheory/extended-euclidean`. The worked display is now limited to `MAX_BACKSUB_STEPS = 20`
  division steps (covers every textbook-sized pair) with a clear message; `extended_gcd(..., worked=False)` skips the text and the limit
  and is used by the modular-inverse solver. Regression tests: `tests/test_gcd_step_mode.py`.
