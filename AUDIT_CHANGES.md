# Audit changes (3 Nov 2026)

## Fixed
- **Calculator robustness:** 169/770 hostile requests used to fail (HTTP 500s, CPU hangs). Now 0. Input caps: counting n<=1000,
  sets <=100 elements (power set listed to 12), matrices <=8x8, truth tables <=10 variables / 500 chars / 40 nesting,
  number theory <=10^19 (Miller-Rabin + Pollard rho replace trial division).
- **Math bug:** gcd with a negative operand returned a negative number (gcd(410,-108) = -2). Now gcd(|a|,|b|).
- **Security:** no public fallback SECRET_KEY in production; login `next` redirect restricted to on-site paths; anonymous
  calculations no longer attributable to arbitrary usernames; username/password/email validation; 256 KB request cap;
  API errors are JSON, never HTML.
- **Homepage:** stat tiles render real numbers in the HTML (no "0" + count-up animation).
- **AI tutor:** wired up (blueprint registered, `anthropic` dependency, per-user daily limit AI_DAILY_LIMIT=20 with 429,
  20 s timeout, length limits). Nav link only shows when ANTHROPIC_API_KEY is set. Natural-language gcd/lcm questions now
  reach the verified calculator.
- **Assets:** favicon.ico 95 KB -> 7.8 KB; PNG icons ~80% smaller; minified CSS/JS rebuilt.
- **Articles:** per-article FAQs were silently dropped by app.py; fixed.

## PDF export rewrite (4 Nov 2026)
Before: the browser flattened the result to text lines, so tables lost their columns ("T T T T T"), the entered
expression was missing, and symbols relied on a font without them. Now:
- `logic_engine/pdf_report.py` renders a branded document: header/footer, "Page X of N", Input box, real tables
  (header row, zebra rows, repeating header across pages, result column highlighted, TRUE/FALSE and truth-table T/F
  coloured), verdict callouts, subheadings, numbered steps, code blocks. Landscape only when a table cannot fit portrait.
- Bundled DejaVu font subsets (static/fonts/pdf, licence included) so every logic/set/Greek symbol renders and stays
  copyable text. Regenerate with scripts/build_pdf_fonts.py.
- `static/js/main.js`: `serializeResult()` sends tables/headings/lists/code/badges; `collectPdfInputs()` sends what the
  visitor typed. The old {title, lines} payload is still accepted (tab-separated lines become a table).
- Bugs found and fixed while testing: blank trailing page when a table ended flush with the page (8-variable table),
  page 1 left blank by keep-with-next, a vertex named "F" coloured as "False", 5.5 s -> 1.3 s for the largest table.
- Limits: 1,100 rows, 30 columns, 30,000 cells; over-limit tables are refused with a message rather than cut silently.
- Tests: tests/test_pdf_export.py (38).

## SEO and performance pass (5 Nov 2026)
Measured first (41-URL crawl + Lighthouse mobile, 3-5 runs, medians). On-page SEO was already clean; local performance was
93-100. The live score of 25 comes from AdSense + gtag, not first-party code.
- **Visible breadcrumbs** (`templates/_breadcrumbs.html`): the pages already emitted BreadcrumbList JSON-LD with nothing
  on screen, which Google's guidelines call a mismatch. Trail now mirrors the markup exactly (tested on every page).
- **Honest sitemap lastmod** (`content/lastmod.py`, `content/lastmod.json`, `scripts/update_lastmod.py`): a page's date
  moves only when its content fingerprint changes. Before, one global date was stamped on all 41 URLs. A test fails if
  content changes without running the script. 26 pages keep 2026-10-21; 15 genuinely changed pages say 2026-11-05.
- **Per-page social cards** (`static/img/og/<slug>.png`, `scripts/build_og_images.py`): 40 cards (avg 16 KB), used for
  og:image, twitter:image and Article schema, with page-specific alt text. Re-run the script after changing an H1.
- **Deferred rendering** (`.defer-render`, CSS `content-visibility:auto`) on long below-the-fold blocks: home grids and
  prose, study guides, FAQs, related links. Home TBT 57 -> 19 ms (median of 5), FCP/LCP/CLS unchanged; CLS while
  scrolling the real pages <= 0.0006; #fragment links and TOC jumps land correctly. Content stays in the HTML.
- `/apple-touch-icon.png` at the site root (iOS/Safari requested it and got a 404).
- Article dates corrected to 2026-11-05 (they were written that day).
- Checked and left alone: redirects (one hop to https apex for slash/http/www), gzip, 1-year immutable asset caching,
  security headers, robots.txt, canonicals, Open Graph, heading order, alt text, orphan pages: all already correct.
- Tests: tests/test_seo_extras.py (115 incl. per-page parametrised checks).

## Content: all 14 requested tutorials now exist (5 Nov 2026)
Added boolean-algebra-laws-explained, graph-theory-for-beginners, relations-and-functions-explained and
set-theory-operations-explained (978-1,110 words each, FAQs, references, social cards, breadcrumbs). Every claim is
checked in tests/test_new_articles_math.py (exhaustive truth-table checks of each law, engine results, brute-force
counts, random-set identity checks). Each calculator page now links to its matching tutorial. Requested topics map to:
formulas, truth tables, propositional logic, induction, Euclidean algorithm, Boolean laws, graph theory, relations and
functions, permutations vs combinations, Dijkstra, Big O, set operations, recurrence relations (how-to-find-a-recurrence-relation)
and transitive closure (transitive-closure-calculator page, which carries its own guide).

## Still needs your decision / configuration
- **AdSense is the main performance cost** (about 6 s main-thread on your 21 Oct mobile run, plus gtag ~2.8 s). The site
  uses Auto ads (no ad slots in templates), so set `ADSENSE_DEFER=interaction` to load the ad script on first
  scroll/tap (8 s fallback) or `ADSENSE_DEFER=load` to load it after the page is idle. Trade-off: ads appear a moment
  later, and visitors who leave before interacting see none. It is off by default because the comment in the code
  warns against enabling it while AdSense is still reviewing the site. Not measurable offline; compare in PageSpeed
  Insights after setting it.
- **Three different brand names are visible**: the sidebar says "Discrete Math Calculator", the app icon says
  "DiscreteSolver", and the schema/social cards say "Discretiq". Search engines use the name to link your pages to one
  entity; picking one everywhere would help. Left unchanged because it is your branding decision.

## Added
- 6 guides: euclidean-algorithm-explained, permutations-vs-combinations, dijkstras-algorithm-explained,
  big-o-notation-explained, propositional-logic-explained, discrete-math-formulas (with FAQs + references).
- Calculator pages link to the matching guide; sitemap lastmod bumped.
- Tests: tests/test_engines_math.py (35 differential accuracy tests), tests/test_security_and_api.py (126),
  tests/test_new_articles_math.py (6). `pytest` now runs cleanly (standalone scripts excluded in conftest).

## Needs manual action
- Set SECRET_KEY (and ANTHROPIC_API_KEY / ANTHROPIC_MODEL for the tutor). Existing sessions are invalidated once.
- Consider ADSENSE_DEFER=load for mobile performance (Lighthouse 25/100, dominated by AdSense + gtag).
- New table ai_usage_daily has only been run on SQLite; verify on Postgres.
- XOR binds looser than OR in the logic parser (P ^ Q | R = P ^ (Q | R)); add brackets or document.
- Favicon/app icon art says "DiscreteSolver"; site brand is Discretiq.
