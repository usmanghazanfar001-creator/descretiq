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
