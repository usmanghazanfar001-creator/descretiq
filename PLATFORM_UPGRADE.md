# Discretiq platform upgrade: audit, gap analysis and plan

Written 8 Nov 2026 against the "Master Development Prompt". Status is stated as measured, not as intended.

## 1. Existing architecture (audited, all preserved)
- **Stack:** Flask app factory (`app.py`), blueprints in `routes/`, pure-Python engines in `logic_engine/` (no Flask imports,
  unit-testable), content in `content/`, Jinja templates, vanilla JS (`static/js/main.js`, minified by `scripts/build_assets.py`),
  SQLite locally and Postgres in production (`database.py`, additive `CREATE TABLE IF NOT EXISTS`).
- **Modules:** 20 calculators + Quiz + Practice (22 in `MODULES`), each with an engine, API endpoints, study guide, FAQ and SEO page.
- **Existing tables:** users, calculation history, usage counters, AI usage, quiz questions (18), practice problems (7), plus admin.
- **Cross-cutting already present:** accounts and sessions, CSRF, JSON error handling, PDF export (`logic_engine/pdf_report.py`),
  AI tutor (opt-in, verified-result-first), sitemap/OG cards/structured data, 780 automated tests.

## 2. Gap analysis against the specification
| Spec section | Status | Notes |
|---|---|---|
| 2 Universal solver | **Built (first slice)** | `/solve`, `/api/solve`, `logic_engine/solver.py`. 16 problem types, see section 3. Image upload and LaTeX/expression editor **not built** |
| 3 Upgrade all calculators | Not started | Audit shows engines are correct (35+ differential tests); missing: CNF/DNF on the Logic page (now in the solver), Venn diagram, Karnaugh map, circuit simulator, DFA minimisation, Master Theorem, etc. |
| 4 Interactive visualisation | Not started | No KaTeX/Cytoscape/Plotly yet; five pages have hand-written SVG |
| 5 AI tutor | Partly | Exists (opt-in, rate-limited, verified-result-first). Missing: Urdu, hints-only mode, error-finding in working, conversation storage |
| 6 Question bank / exams | **Not started, large content gap** | 18 MCQs and 7 practice problems against targets of 500 / 200 / 100 / 20 / 10. See section 5 |
| 7 Student dashboard | Not started | Needs the tables in section 4 |
| 8 PDF / study resources | Partly | Result PDFs done and verified; worksheets, formula sheets, notes, bookmarks not built |
| 9 UI/UX | Partly | Home hero now has the problem input; "Solve" is in the nav under Home. Full redesign not started |
| 10 Database | Proposal only (section 4) | Nothing applied |
| 11 SEO | Done for existing pages; `/solve` added with SEO entry, sitemap, OG card, breadcrumb | Content list from the brief: 4 of 9 articles exist |
| 12 Performance / accessibility | Audited earlier | `/solve` form has labels, live region, keyboard shortcut; full WCAG 2.2 audit not done |

## 3. Phase 2 slice delivered: the universal solver
Supported: transitive closure (adjacency matrix + Warshall, the brief's example), relation properties, gcd, lcm, extended
Euclid, modular inverse, primality, prime factorization, Euler's totient, factorial / P(n,r) / C(n,r), truth tables with
DNF and CNF, tautology/contradiction, logical equivalence, set operations, matrix determinant / inverse / product / transpose.
Not supported (reported as such, never guessed): free-form word problems, graphs, automata, recurrences, proofs, images.
- **Correctness rule:** each result is checked by a second independent method before display; disagreement raises an error.
  Examples: Warshall vs path search vs union of Boolean powers; inverse multiplied back to the identity in exact fractions;
  printed DNF/CNF re-evaluated against the table.
- **Tests (79):** random inputs vs independent implementations, 3 deliberate bugs injected to prove the tests detect them,
  hostile-input and 600-string fuzz, API, history, page, escaping of `?q=`.
- **Browser-verified:** solve via keyboard, 6 matrices rendered, PDF export (title, answer, matrix labels present), error
  state with examples, deep link `/solve?q=`, history entry, no horizontal overflow at 390 px.

## 4. Proposed database changes (NOT applied: please approve first)
All additive `CREATE TABLE IF NOT EXISTS`, same pattern as today, valid on SQLite and Postgres. No existing table or row is
altered, so there is no data-loss risk and rollback is simply not using them. Each table is indexed on `(user_id, created_at)`.
| Table | Purpose |
|---|---|
| `user_profiles` (user_id PK, display_name, language, created_at) | Profile and optional Urdu preference |
| `saved_problems` (id, user_id, text, topic, answer, created_at; UNIQUE(user_id, text)) | "Save problem" (history already logs every solve) |
| `bookmarks` (id, user_id, kind, ref, created_at; UNIQUE(user_id, kind, ref)) | Formulas, solutions, guides |
| `module_progress` (user_id, module_slug, completed_at, best_score; PK(user_id, module_slug)) | Per-module progress |
| `quiz_attempts` (id, user_id, quiz_key, question_id, answer, correct, score, started_at, finished_at) | Attempts and partial scoring |
| `exam_results` (id, user_id, exam_key, score, max_score, seconds, finished_at) | Mock exams, retakes |
| `study_notes` (id, user_id, ref, body, updated_at) | Notes |
| `ai_conversations` (id, user_id, problem_text, messages_json, created_at) | Tutor follow-ups with problem context |
Streaks need no table: they are computed from activity dates in history and attempts. Dashboard numbers will be queries over
these tables, never constants.

## 5. The question bank: an honest constraint
500 MCQs, 200 problems, 100 worked examples, 20 quizzes and 10 mock exams that are "real, validated, not filler" is weeks of
careful authoring plus review. The sound approach is to build the schema and authoring/validation pipeline first (every
numeric question answer computed by the engines, every MCQ distractor generated from common errors and checked to be wrong),
then grow the bank in reviewed batches per topic, rather than bulk-generating text of unknown quality.

## 6. Dependencies
This phase added **none** (no new Python or JS packages). Planned: KaTeX (self-hosted, lazy-loaded) and Cytoscape.js only on
pages that need them. Image-to-problem input requires an OCR service or library and is a separate decision.

## 7. Recommended order
Phase 2 remainder (calculator upgrades one topic at a time, expression editor, KaTeX) then Phase 4 tables (after your approval)
and dashboard, then the question bank pipeline, then visualisations.
