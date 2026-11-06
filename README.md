 # Discrete Mathematics Calculator

A full-stack, modular web application implementing an interactive discrete
mathematics course toolkit: 10 topic modules, a quiz engine, a random
practice-problem generator, and an admin panel — built with **Flask**,
**SQLite**, **Bootstrap 5**, and vanilla JavaScript.

## Features

- **Module 01 — Propositional Logic**: truth tables, tautology/contradiction/
  contingency classification, equivalence checking, rule-based simplification.
- **Module 02 — Predicate Logic**: quantifier evaluation (∀, ∃, ∃!) over
  finite domains, nested quantifiers, quantifier negation, translation examples.
- **Module 03 — Set Theory**: union, intersection, difference, symmetric
  difference, complement, Cartesian product, power set, subset checks, and
  an inline Venn diagram.
- **Module 04 — Functions**: validity checking, injective/surjective/bijective
  classification, inverse functions, composition, and a mapping diagram.
- **Module 05 — Relations**: reflexive/symmetric/transitive property checks,
  equivalence classes, partial orders, closures, composition, matrix and
  directed-graph views.
- **Module 06 — Counting**: factorial, permutations, combinations, addition
  and product rules, pigeonhole principle.
- **Module 07 — Number Theory**: primality, factorization, GCD/LCM with the
  Euclidean algorithm trace, extended Euclidean algorithm, modular inverse,
  congruence checking, Chinese Remainder Theorem.
- **Module 08 — Proofs**: worked examples (direct, contrapositive,
  contradiction, induction) plus a structural checker for user-submitted proofs.
- **Module 09 — Quiz**: randomized, timed quizzes by topic with a persistent
  leaderboard.
- **Module 10 — Practice**: randomized practice problems with hints and
  full solutions, filterable by topic and difficulty.
- **Admin Panel**: add/remove quiz questions and practice problems, manage
  users, and review quiz results. Access is restricted to a single admin
  account you control via `ADMIN_USERNAME`/`ADMIN_PASSWORD` (see "Admin
  Access" below) — no default credentials are shipped.
- **Extras**: dark/light mode, global module search, calculation history log,
  PDF export, print, and copy-to-clipboard on results.

Every module — including Quiz, Practice, and PDF export — is free for any
logged-in user. There are no paid plans; the app is monetized through
Google AdSense instead.

## Project Structure

```
discrete_math_calculator/
├── app.py                  # Flask application entrypoint & blueprint registration
├── database.py              # SQLite schema, connection helper, seeding, history log
├── requirements.txt
├── logic_engine/            # Pure-Python computation modules (the "Model")
│   ├── propositional.py
│   ├── predicate.py
│   ├── sets_ops.py
│   ├── functions_ops.py
│   ├── relations_ops.py
│   ├── counting_ops.py
│   ├── number_theory.py
│   └── proofs.py
├── routes/                  # Flask blueprints (the "Controller")
│   ├── main.py               # home, history, search
│   ├── logic.py               # propositional + predicate logic APIs
│   ├── sets.py
│   ├── functions.py
│   ├── relations.py
│   ├── counting.py
│   ├── numbertheory.py
│   ├── proofs.py
│   ├── quiz.py
│   ├── practice.py
│   ├── admin.py
│   └── export.py             # PDF export endpoint
├── templates/                # Jinja2 templates (the "View")
│   ├── base.html              # sidebar + topbar shell, dark mode, search
│   ├── home.html
│   ├── <module>.html          # one page per module
│   ├── admin_login.html / admin_dashboard.html
│   └── history.html
├── static/
│   ├── css/style.css          # theme (light + dark), responsive layout
│   └── js/main.js             # theme toggle, search, shared result helpers
└── instance/app.db            # SQLite database (created on first run)
```

## Setup & Run

```bash
cd discrete_math_calculator
python -m venv venv
source venv/bin/activate        # on Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in your browser. The SQLite database
and seed data (sample quiz questions, practice problems, and the default
admin account) are created automatically on first run.

## Admin Access

Navigate to `/admin/login`. No default admin account is seeded — you
control exactly who that is:

- **Recommended:** set `ADMIN_USERNAME` and `ADMIN_PASSWORD` in your
  environment (see `.env.example`) before starting the app. That exact
  account is created/updated as the sole admin on every startup, so only
  someone with your server's environment variables can log in as admin.
- **If left unset:** on first run only, a random strong password is
  generated for a user named `admin` and printed **once** to the server
  console/log — it is never shown in the browser or stored anywhere in
  plaintext. Log in with it, then change it immediately from `/account`.
- You can also promote an existing normal account to admin by setting
  `PROMOTE_TO_ADMIN=<your-username>` in the environment and restarting.

## Deploying to Vercel (or another serverless host)

Vercel's Python runtime has no persistent filesystem — a local SQLite
file gets wiped on every cold start, which would silently discard all
users and history. So on Vercel specifically, this app **requires**
a real hosted Postgres database. `database.py` auto-detects which
backend to use: set a `DATABASE_URL` environment variable and it uses
Postgres (via `psycopg2`); leave it unset and it falls back to the local
SQLite file, which is what `python app.py` and any host with a
persistent disk (Render, Railway, Fly.io, a VPS) should keep using.

Steps:
1. Create a free Postgres database — Neon, Supabase, and Vercel Postgres
   (Vercel Storage tab) all work — and copy its connection string.
2. In your Vercel project settings, set `DATABASE_URL` to that connection
   string, plus every other env var from the list above (`SECRET_KEY`,
   `ADSENSE_PUBLISHER_ID`, etc.).
3. Deploy. `vercel.json` and `api/index.py` are already in this repo —
   they route every request to the existing Flask app in `app.py`
   unchanged. The database schema is created automatically on first
   request (`db.init_db()` runs at import time and is safe to re-run on
   every cold start).

**Before relying on this in production:** the Postgres code path in
`database.py` was written carefully but has not been tested against a
live Postgres server in the environment that built it (no outbound
network access there). Run through account creation and login against
your real Postgres instance before sending real traffic to it. The
SQLite path remains the well-tested default for non-serverless hosts.

## Monetization — Google AdSense

This app is free for every user; it's monetized entirely through Google
AdSense rather than paid plans. To enable it:

1. Apply for AdSense with your deployed site's URL.
2. Once approved, set `ADSENSE_PUBLISHER_ID` (e.g. `pub-1234567890123456`)
   as an environment variable. This automatically:
   - serves the required `/ads.txt` file at the site root, and
   - loads the AdSense script tag in `base.html` on every page.
3. Place actual `<ins class="adsbygoogle">` ad units in whichever
   templates you want ads to appear (e.g. in `home.html` or the sidebar in
   `base.html`) once AdSense gives you ad unit codes from your dashboard.

## Notes on Scope

This project favors genuine, working computation over decorative filler:
every calculator performs real server-side logic (parsing and evaluating
propositional formulas, running the Euclidean algorithm, building truth
tables, etc.) rather than returning canned results. The proof-checker in
Module 08 is a lightweight structural/keyword checker intended as a
pedagogical aid, not a formal proof verifier — a genuinely automated proof
checker is a research-scale undertaking outside the scope of a course
capstone.

## Tech Stack

| Layer      | Technology                       |
|------------|-----------------------------------|
| Frontend   | HTML5, CSS3, JavaScript, Bootstrap 5, Chart.js, Bootstrap Icons |
| Backend    | Python, Flask (Blueprints, MVC-style) |
| Database   | SQLite by default; PostgreSQL automatically when `DATABASE_URL` is set (required on serverless hosts like Vercel) |
| PDF Export | ReportLab                         |

## SEO maintenance scripts
After editing page content (calculator pages, guides, FAQs, glossary):

    python scripts/update_lastmod.py        # keeps sitemap <lastmod> honest; tests fail if you forget
    python scripts/build_og_images.py       # regenerates the per-page social cards (needs only Pillow)
    python scripts/build_assets.py          # rebuilds minified CSS/JS (needs `cd tools && npm ci` once)

