from flask import Blueprint, render_template, jsonify, request, Response, current_app, send_from_directory
import os
import time
import database as db
from routes.auth import login_required, current_user
from content.glossary import GLOSSARY
from content.seo import EXTRA_TOOLS
from content.lastmod import lastmod_for
from content.articles import ARTICLES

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
    {"slug": "quiz", "title": "Quiz", "icon": "bi-question-circle", "gated": True,
     "desc": "Timed quizzes with scoring and leaderboard.", "num": "21"},
    {"slug": "practice", "title": "Practice", "icon": "bi-pencil-square", "gated": True,
     "desc": "Random problems with hints and solutions.", "num": "22"},
]

# --- Home-page content counts ----------------------------------------------------------------------------------
# The two stat tiles (quiz questions / practice problems) used to be counted with a fresh database connection on
# every home-page request. The page now renders from the last known counts and never touches the database; the
# browser then asks /api/stats for the live numbers (cached here for 10 minutes).
SEED_COUNTS = {"quiz_questions": 18, "practice_problems": 7}      # what a fresh database is seeded with (tested)
_COUNTS = {"value": None, "at": 0.0}
_COUNTS_TTL = 600


def cached_counts():
    """Last known counts, or the seeded defaults. Never touches the database."""
    return dict(_COUNTS["value"] or SEED_COUNTS)


def refresh_counts():
    """Read the counts from the database, at most once per _COUNTS_TTL seconds."""
    now = time.time()
    if _COUNTS["value"] and now - _COUNTS["at"] < _COUNTS_TTL:
        return dict(_COUNTS["value"])
    conn = db.get_connection()
    try:
        q = conn.execute("SELECT COUNT(*) c FROM quiz_questions").fetchone()["c"]
        p = conn.execute("SELECT COUNT(*) c FROM practice_problems").fetchone()["c"]
    finally:
        conn.close()
    _COUNTS["value"] = {"quiz_questions": q, "practice_problems": p}
    _COUNTS["at"] = now
    return dict(_COUNTS["value"])


@main_bp.route("/api/stats")
def api_stats():
    try:
        counts = refresh_counts()
    except Exception:                      # database unavailable: show what we last knew rather than an error
        counts = cached_counts()
    resp = jsonify(counts)
    resp.headers["Cache-Control"] = "public, max-age=300, s-maxage=600"
    return resp


@main_bp.route("/")
def home():
    counts = cached_counts()
    # Only describe what the site offers. Usage counters (attempts, calculations
    # run) were removed: on a young site they show small or zero numbers, which
    # reads as "nobody uses this" to visitors and reviewers alike.
    calculators = [m for m in MODULES if not m.get("gated")]
    stats = {
        "modules": len(calculators),
        "quiz_questions": counts["quiz_questions"],
        "practice_problems": counts["practice_problems"],
        "glossary_terms": len(GLOSSARY),
    }
    return render_template("home.html", modules=MODULES, stats=stats, guides=list(ARTICLES.items()), tools=list(EXTRA_TOOLS.items()))


@main_bp.route("/history")
@login_required
def history():
    user = current_user()
    records = db.get_history(username=user["username"], limit=200)
    return render_template("history.html", records=records)


@main_bp.route("/api/search")
def search():
    query = request.args.get("q", "").strip().lower()
    if not query:
        return jsonify([])
    results = [m for m in MODULES if query in m["title"].lower() or query in m["desc"].lower()]
    return jsonify(results)


@main_bp.route("/privacy-policy")
def privacy_policy():
    return render_template("privacy_policy.html")


@main_bp.route("/terms-of-service")
def terms_of_service():
    return render_template("terms_of_service.html")


@main_bp.route("/apple-touch-icon.png")
@main_bp.route("/apple-touch-icon-precomposed.png")
def apple_touch_icon_root():
    """iOS and Safari request this exact root path on their own, whatever the <head> says; without it every visit
    from an iPhone logged a 404."""
    static_dir = os.path.join(current_app.root_path, "static", "img")
    return send_from_directory(static_dir, "favicon-180.png", mimetype="image/png")


@main_bp.route("/favicon.ico")
def favicon_root():
    """Serve /favicon.ico at the true site root. Browsers and crawlers
    (including Google's favicon fetcher) check this exact path as a
    fallback convention, independent of any <link rel="icon"> tag in
    <head> -- so relying on /static/favicon.ico alone leaves this path
    404ing, which is a real reason Google can fail to pick up the icon."""
    static_dir = os.path.join(current_app.root_path, "static")
    return send_from_directory(static_dir, "favicon.ico", mimetype="image/vnd.microsoft.icon")


@main_bp.route("/ads.txt")
def ads_txt():
    """Required by Google AdSense (and the wider ad ecosystem's Authorized
    Digital Sellers standard) to be served at the site root -- must be
    exactly https://YOUR-DOMAIN/ads.txt, not /static/ads.txt, which is why
    this needs its own route rather than a static file.

    Set ADSENSE_PUBLISHER_ID (e.g. pub-1234567890123456) once you've
    applied for and been approved for AdSense. Until then this returns an
    empty file rather than a fake/placeholder publisher line."""
    publisher_id = current_app.config.get("ADSENSE_ADS_TXT_ID", "")
    if publisher_id:
        line = f"google.com, {publisher_id}, DIRECT, f08c47fec0942fa0\n"
        return Response(line, mimetype="text/plain")
    # Fall back to the ads.txt file committed at the project root, so the
    # file is never silently empty just because an env var was not set.
    path = os.path.join(current_app.root_path, "ads.txt")
    try:
        with open(path, encoding="utf-8") as fh:
            return Response(fh.read().strip() + "\n", mimetype="text/plain")
    except OSError:
        return Response("", mimetype="text/plain")


@main_bp.route("/google0711ece6ac353e09.html")
def google_site_verification():
    """Google site-ownership verification (Search Console / AdSense).

    Google's HTML-file verification method requires this exact file to be
    reachable at the site root -- https://YOUR-DOMAIN/google0711ece6ac353e09.html,
    not /static/google0711ece6ac353e09.html -- which is why it needs its own
    route rather than living as a plain static file. The required content is
    always this single fixed line naming the file itself; Google checks for
    that line, nothing else.

    Do not remove this route after verification succeeds -- Google re-checks
    the file periodically to keep the site verified."""
    return Response(
        "google-site-verification: google0711ece6ac353e09.html",
        mimetype="text/html",
    )


@main_bp.route("/sitemap.xml")
def sitemap():
    """XML sitemap for search engines, built from the same MODULES list that
    drives navigation -- so every module is automatically included/excluded
    from the sitemap exactly as it is from the site itself, with no second
    list to keep in sync.

    Only public, indexable pages are listed. Login-gated personal pages
    (history, account) and the admin panel are deliberately left out --
    listing pages a crawler can't actually read as a logged-out visitor
    provides no SEO value and can look like cloaking."""
    # Always the canonical origin (https, non-www), never the host this
    # request happened to arrive on, so the sitemap cannot list duplicate URLs.
    base = current_app.config["CANONICAL_DOMAIN"]
    urls = [
        {"loc": base + "/", "changefreq": "weekly", "priority": "1.0"},
        {"loc": base + "/solve", "changefreq": "monthly", "priority": "0.9"},
        {"loc": base + "/learning-path", "changefreq": "monthly", "priority": "0.7"},
        {"loc": base + "/glossary", "changefreq": "monthly", "priority": "0.7"},
        {"loc": base + "/guides", "changefreq": "weekly", "priority": "0.8"},
        {"loc": base + "/about", "changefreq": "yearly", "priority": "0.4"},
        {"loc": base + "/contact", "changefreq": "yearly", "priority": "0.4"},
        {"loc": base + "/editorial-policy", "changefreq": "yearly", "priority": "0.4"},
        {"loc": base + "/privacy-policy", "changefreq": "yearly", "priority": "0.3"},
        {"loc": base + "/terms-of-service", "changefreq": "yearly", "priority": "0.3"},
    ]
    for key in EXTRA_TOOLS:
        urls.append({"loc": f"{base}/{key}", "changefreq": "monthly", "priority": "0.9"})
    for key in ARTICLES:
        urls.append({"loc": f"{base}/{key}", "changefreq": "monthly", "priority": "0.8"})
    # /login and /register are deliberately NOT listed: they are thin utility
    # screens with no publisher content. Quiz and practice are login-gated, so
    # a crawler cannot read them either.
    for m in MODULES:
        if m.get("gated"):
            continue
        urls.append({
            "loc": f"{base}/{m['slug']}",
            "changefreq": "monthly",
            "priority": "0.8",
        })

    xml_parts = ['<?xml version="1.0" encoding="UTF-8"?>',
                 '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        xml_parts.append(
            f"  <url><loc>{u['loc']}</loc>"
            f"<lastmod>{lastmod_for(u['loc'].replace(base, '').strip('/') or 'home')}</lastmod>"
            f"<changefreq>{u['changefreq']}</changefreq>"
            f"<priority>{u['priority']}</priority></url>"
        )
    xml_parts.append("</urlset>")

    return Response("\n".join(xml_parts), mimetype="application/xml")


@main_bp.route("/robots.txt")
def robots_txt():
    """Standard robots.txt -- allows crawling of every public page and
    points crawlers at /sitemap.xml, while disallowing the admin panel and
    personal, login-gated pages (history, account) that provide no SEO
    value and shouldn't be indexed."""
    base = current_app.config["CANONICAL_DOMAIN"]
    lines = [
        # The AdSense crawler must be able to read every page that shows ads.
        "User-agent: Mediapartners-Google",
        "Allow: /",
        "",
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
        "Disallow: /history",
        "Disallow: /account",
        "Disallow: /quiz",
        "Disallow: /practice",
        "Disallow: /login",
        "Disallow: /register",
        "Disallow: /logout",
        "Disallow: /tutor",
        "Disallow: /api/",
        "",
        f"Sitemap: {base}/sitemap.xml",
    ]
    return Response("\n".join(lines), mimetype="text/plain")
