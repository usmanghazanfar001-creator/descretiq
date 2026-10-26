python # Discrete Mathematics Calculator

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
  users, and review quiz results (login: `admin` / `admin123`).
- **Extras**: dark/light mode, global module search, calculation history log,
  PDF export, print, and copy-to-clipboard on results.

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

Navigate to `/admin/login`.

- **Username:** `admin`
- **Password:** `admin123`

> Change these credentials before any real deployment — they are seeded
> for demonstration purposes only.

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
| Database   | SQLite (built-in `sqlite3` module) |
| PDF Export | ReportLab                         |
