from flask import Blueprint, render_template, jsonify, request, Response
import os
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
    {"slug": "graph-theory", "title": "Graph Theory", "icon": "bi-diagram-2",
     "desc": "Degree, handshaking, bipartite, Euler & Hamiltonian paths.", "num": "09"},
    {"slug": "graph-algorithms", "title": "Graph Algorithms", "icon": "bi-signpost-split",
     "desc": "BFS, DFS, Dijkstra, Prim's & Kruskal's MST.", "num": "10"},
    {"slug": "trees", "title": "Trees", "icon": "bi-diagram-3-fill",
     "desc": "Tree property checks and binary tree traversals.", "num": "11"},
    {"slug": "matrices", "title": "Matrices", "icon": "bi-grid-3x3",
     "desc": "Add, multiply, transpose, determinant, inverse.", "num": "12"},
    {"slug": "boolean-algebra", "title": "Boolean Algebra", "icon": "bi-toggle2-on",
     "desc": "Truth tables, SOP/POS, Quine-McCluskey minimization.", "num": "13"},
    {"slug": "logic-circuits", "title": "Logic Circuits", "icon": "bi-cpu",
     "desc": "Half/full adders & subtractors, mux/demux.", "num": "14"},
    {"slug": "recurrence-relations", "title": "Recurrence Relations", "icon": "bi-arrow-repeat",
     "desc": "Closed forms via characteristic equations.", "num": "15"},
    {"slug": "probability", "title": "Probability", "icon": "bi-dice-5",
     "desc": "Conditional probability, Bayes' theorem, expectation.", "num": "16"},
    {"slug": "algebraic-structures", "title": "Algebraic Structures", "icon": "bi-diagram-2-fill",
     "desc": "Groups, monoids, semigroups from a Cayley table.", "num": "17"},
    {"slug": "algorithms-complexity", "title": "Algorithms & Complexity", "icon": "bi-speedometer2",
     "desc": "Big-O growth comparison, sorting & searching traces.", "num": "18"},
    {"slug": "automata", "title": "Automata", "icon": "bi-cpu-fill",
     "desc": "DFA / NFA simulation over an input string.", "num": "19"},
    {"slug": "coding-theory", "title": "Coding Theory", "icon": "bi-shield-check",
     "desc": "Hamming distance, parity, Hamming(7,4) codes.", "num": "20"},
    {"slug": "quiz", "title": "Quiz", "icon": "bi-question-circle",
     "desc": "Timed quizzes with scoring and leaderboard.", "num": "21"},
    {"slug": "practice", "title": "Practice", "icon": "bi-pencil-square",
     "desc": "Random problems with hints and solutions.", "num": "22"},
    {"slug": "tutor", "title": "AI Tutor", "icon": "bi-robot",
     "desc": "Ask any discrete math question; verified answers where possible, AI explanations always.", "num": "23"},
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
    q_count = conn.execute("SELECT COUNT(*) c FROM quiz_questions").fetchone()["c"]
    p_count = conn.execute("SELECT COUNT(*) c FROM practice_problems").fetchone()["c"]
    scores_count = conn.execute("SELECT COUNT(*) c FROM scores").fetchone()["c"]
    history_count = conn.execute("SELECT COUNT(*) c FROM history").fetchone()["c"]
    conn.close()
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


@main_bp.route("/ads.txt")
def ads_txt():
    """Required by Google AdSense (and the wider ad ecosystem's Authorized
    Digital Sellers standard) to be served at the site root -- must be
    exactly https://YOUR-DOMAIN/ads.txt, not /static/ads.txt, which is why
    this needs its own route rather than a static file.

    Set ADSENSE_PUBLISHER_ID (e.g. pub-1234567890123456) once you've
    applied for and been approved for AdSense. Until then this returns an
    empty file rather than a fake/placeholder publisher line."""
    publisher_id = os.environ.get("ADSENSE_PUBLISHER_ID", "")
    if not publisher_id:
        return Response("", mimetype="text/plain")
    return Response(
        f"google.com, {publisher_id}, DIRECT, f08c47fec0942fa0\n",
        mimetype="text/plain",
    )
