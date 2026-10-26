from flask import Blueprint, render_template, jsonify, request
import database as db

main_bp = Blueprint("main", __name__)

MODULES = [
    {"slug": "propositional-logic", "title": "Propositional Logic", "icon": "bi-diagram-3",
     "desc": "Truth tables, tautologies, equivalence and simplification.", "num": "01"},
    {"slug": "predicate-logic", "title": "Predicate Logic", "icon": "bi-braces",
     "desc": "Quantifiers, variable binding, and translation.", "num": "02"},
    {"slug": "set-theory", "title": "Set Theory", "icon": "bi-intersect",
     "desc": "Union, intersection, power sets, Venn diagrams.", "num": "03"},
    {"slug": "functions", "title": "Functions", "icon": "bi-arrow-left-right",
     "desc": "Injections, surjections, bijections, composition.", "num": "04"},
    {"slug": "relations", "title": "Relations", "icon": "bi-share",
     "desc": "Properties, closures, equivalence classes.", "num": "05"},
    {"slug": "counting", "title": "Counting", "icon": "bi-calculator",
     "desc": "Permutations, combinations, pigeonhole principle.", "num": "06"},
    {"slug": "number-theory", "title": "Number Theory", "icon": "bi-hash",
     "desc": "Primes, GCD/LCM, modular arithmetic, CRT.", "num": "07"},
    {"slug": "proofs", "title": "Proofs", "icon": "bi-patch-check",
     "desc": "Direct, contrapositive, contradiction, induction.", "num": "08"},
    {"slug": "quiz", "title": "Quiz", "icon": "bi-question-circle",
     "desc": "Timed quizzes with scoring and leaderboard.", "num": "09"},
    {"slug": "practice", "title": "Practice", "icon": "bi-pencil-square",
     "desc": "Random problems with hints and solutions.", "num": "10"},
]

TEAM = [
    {"name": "Ayesha Khan", "role": "Lead Developer & Architecture"},
    {"name": "Bilal Ahmed", "role": "Logic & Number Theory Modules"},
    {"name": "Hina Raza", "role": "UI/UX & Frontend"},
    {"name": "Usman Tariq", "role": "Quiz System & Database"},
]


@main_bp.route("/")
def home():
    conn = db.get_connection()
    row = conn.execute(
        "SELECT (SELECT COUNT(*) FROM quiz_questions) q, (SELECT COUNT(*) FROM practice_problems) p,"
        " (SELECT COUNT(*) FROM scores) s, (SELECT COUNT(*) FROM history) h"
    ).fetchone()
    conn.close()
    q_count, p_count, scores_count, history_count = row["q"], row["p"], row["s"], row["h"]
    stats = {
        "modules": len(MODULES),
        "quiz_questions": q_count,
        "practice_problems": p_count,
        "quiz_attempts": scores_count,
        "calculations_run": history_count,
    }
    return render_template("home.html", modules=MODULES, team=TEAM, stats=stats)


@main_bp.route("/history")
def history():
    records = db.get_history(limit=200)
    return render_template("history.html", records=records)


@main_bp.route("/api/search")
def search():
    query = request.args.get("q", "").strip().lower()
    if not query:
        return jsonify([])
    results = [m for m in MODULES if query in m["title"].lower() or query in m["desc"].lower()]
    return jsonify(results)
