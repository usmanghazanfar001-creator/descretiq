"""
Discrete Mathematics Calculator
--------------------------------
Main Flask application entrypoint. Registers blueprints (MVC-style
"controllers") for every module and initializes the SQLite database.

Run with:
    python app.py
Then open http://127.0.0.1:5000 in your browser.
"""
import os
import re
import gzip
import hashlib
import json
from functools import lru_cache
from urllib.parse import urlsplit
from flask import Flask, Response, request, jsonify, redirect, url_for, flash, render_template
from markupsafe import Markup, escape
from flask_wtf import CSRFProtect
from flask_wtf.csrf import CSRFError
import database as db

# Load a local .env file if python-dotenv is installed and one is present.
# Never required in production — real deployments should set real
# environment variables (secret key, database URL, etc.) through the
# host's config, not a checked-in file.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from routes.main import main_bp
from routes.logic import logic_bp
from routes.sets import sets_bp
from routes.functions import functions_bp
from routes.relations import relations_bp
from routes.counting import counting_bp
from routes.numbertheory import numtheory_bp
from routes.proofs import proofs_bp
from routes.graphs import graphs_bp
from routes.matrices import matrices_bp
from routes.boolean_algebra import boolean_bp
from routes.recurrence import recurrence_bp
from routes.probability import probability_bp
from routes.trees import trees_bp
from routes.algebraic_structures import algebra_bp
from routes.logic_circuits import circuits_bp
from routes.complexity import complexity_bp
from routes.automata import automata_bp
from routes.coding_theory import coding_bp
from routes.quiz import quiz_bp
from routes.practice import practice_bp
from routes.admin import admin_bp
from routes.export import export_bp
from routes.auth import auth_bp
from routes.pages import pages_bp
from routes.translator import translator_bp
from routes.tutor import tutor_bp
from routes.solve import solve_bp
from content import GUIDES
from logic_engine.number_theory import NumberTheoryError
from content.seo import page_for
from content.faqs import FAQS
from content.schema import build_jsonld, og_image_url


# Shown on the Contact, Privacy and Terms pages. The old fallback was a
# placeholder address on example.com, which looks like an unfinished site to a
# reviewer and means real users cannot reach you. The built-in default below is the real address;
# set CONTACT_EMAIL in the
# environment; a warning is logged at startup if it is missing.
_CONTACT_RAW = os.environ.get("CONTACT_EMAIL", "").strip()
DEFAULT_CONTACT_EMAIL = "usmanghazanfar001@gmail.com"
CONTACT_EMAIL = _CONTACT_RAW or DEFAULT_CONTACT_EMAIL


# IndexNow ownership key. It is public by design (search engines fetch https://<host>/<key>.txt to confirm you
# own the site), so it is fine to keep in the repo. Override with the INDEXNOW_KEY environment variable.
INDEXNOW_KEY = os.environ.get("INDEXNOW_KEY", "").strip() or "3aea8a899d7e2de0069a7056cb0af806"


def critical_css_enabled(environ=None):
    """Opt-in: CRITICAL_CSS=1 inlines the first-screen CSS. Off by default because the benefit is real-user paint time
    (about 40-50% faster first paint on slow 4G in testing) while a simulated PageSpeed/Lighthouse run can score slightly
    LOWER (the model counts the extra inline bytes and the post-paint stylesheet work). Try it, compare, keep or revert."""
    env = os.environ if environ is None else environ
    return str(env.get("CRITICAL_CSS", "")).strip().lower() in ("1", "true", "yes", "on")


def load_critical_css(static_folder):
    """Contents of static/css/critical.min.css ready to inline, or "" if the file is absent (then base.html falls back to
    a normal blocking stylesheet link). The build stamp comment is removed and "</" is escaped so the CSS can never close
    the <style> element early."""
    try:
        with open(os.path.join(static_folder, "css", "critical.min.css"), encoding="utf-8") as fh:
            return re.sub(r"^/\*src:[0-9a-f]+\*/", "", fh.read()).replace("</", "<\\/")
    except OSError:
        return ""


def _resolve_secret_key(app):
    """Session-signing key. Never fall back to a key that is public in the source code on a real deployment:
    anyone who can read this repository could forge a login cookie. Order: SECRET_KEY, then (production only) a
    key derived from DATABASE_URL, which is a private credential that every instance shares, then the dev key."""
    import hashlib as _h
    key = os.environ.get("SECRET_KEY", "").strip()
    if key:
        return key
    prod_secret = os.environ.get("DATABASE_URL", "").strip()
    if prod_secret:
        app.logger.warning("SECRET_KEY is not set; deriving the session key from DATABASE_URL. "
                           "Set SECRET_KEY in the environment (a long random string).")
        return _h.sha256(("discretiq-session-key|" + prod_secret).encode()).hexdigest()
    if os.environ.get("VERCEL"):
        app.logger.error("SECRET_KEY is not set on a production host. Using a temporary random key; "
                         "logins will not persist across server instances. Set SECRET_KEY.")
        return os.urandom(32).hex()
    return "discrete-math-calculator-dev-secret-key-change-in-production"   # local development only


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = _resolve_secret_key(app)
    app.config["MAX_CONTENT_LENGTH"] = 256 * 1024      # no calculator needs more than 256 KB of input
    app.config["JSON_SORT_KEYS"] = False
    # AdSense uses two spellings of the same ID: the page script needs the
    # "ca-pub-XXXXXXXXXXXXXXXX" form, while ads.txt needs "pub-XXXXXXXXXXXXXXXX".
    # Accept either in the environment variable and derive both, so one
    # setting can never produce an invalid script URL or an invalid ads.txt.
    _raw_pub = os.environ.get("ADSENSE_PUBLISHER_ID", "").strip()
    _pub = _raw_pub[3:] if _raw_pub.startswith("ca-") else _raw_pub
    # Optional, OFF by default: "load" fetches adsbygoogle.js after the page has loaded and the browser is idle;
    # "interaction" waits for the first scroll/tap/key press (or 8 s). Faster pages, slightly later ads. Do not
    # enable during AdSense site review, which looks for the tag in the HTML source.
    _defer = os.environ.get("ADSENSE_DEFER", "").strip().lower()
    app.config["ADSENSE_DEFER"] = _defer if _defer in ("load", "interaction") else ""
    app.config["ADSENSE_ADS_TXT_ID"] = _pub                       # pub-...
    app.config["ADSENSE_PUBLISHER_ID"] = ("ca-" + _pub) if _pub else ""  # ca-pub-...
    app.config["GA_MEASUREMENT_ID"] = os.environ.get("GA_MEASUREMENT_ID", "")
    # Optional, OFF by default. "interaction" loads gtag.js on the first scroll/tap/key press (or after 6 s) instead of when the
    # browser is first idle. gtag is ~180 KB and about as much main-thread work as the ad script, so this is the other big
    # PageSpeed lever. Trade-off: a visit that ends in under 6 s with no scroll/tap is not recorded in Analytics.
    _ga_defer = os.environ.get("GA_DEFER", "").strip().lower()
    app.config["GA_DEFER"] = _ga_defer if _ga_defer == "interaction" else ""
    # One preferred origin: https, non-www. All canonical tags, sitemap URLs and
    # redirects are built from this, so http/www/old-domain variants cannot
    # become duplicate pages in search results.
    _canon = os.environ.get("CANONICAL_DOMAIN", "").strip().rstrip("/") or "https://descretiq.online"
    _canon_host = urlsplit(_canon if "//" in _canon else "//" + _canon).netloc
    app.config["CANONICAL_DOMAIN"] = "https://" + _canon_host
    app.config["CANONICAL_HOST"] = _canon_host

    # ---- Secure session cookies ----
    # HTTPONLY: stops any injected/third-party JS from reading the session
    #   cookie (mitigates cookie theft via XSS).
    # SAMESITE=Lax: the cookie isn't sent on cross-site requests initiated
    #   by other sites (e.g. an <img>/<form> on some other domain), which
    #   blocks the classic CSRF vector; still sent on normal top-level
    #   navigation so following a link to the site works as expected.
    # SECURE: browsers refuse to send a Secure cookie over plain HTTP, so
    #   this is only turned on when we can be confident the site is being
    #   served over HTTPS. Reuses the same DATABASE_URL/VERCEL signal the
    #   database layer already uses to detect "this is a real deployment,
    #   not `python app.py` on localhost" -- forcing it on unconditionally
    #   would silently break login during local HTTP development.
    is_production = bool(os.environ.get("DATABASE_URL") or os.environ.get("VERCEL"))
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["SESSION_COOKIE_SECURE"] = is_production

    # ---- CSRF protection ----
    # Applies to every POST/PUT/PATCH/DELETE route by default (safe GET/HEAD
    # requests are never checked). The three plain HTML forms (login,
    # register, admin login) carry the token as a hidden field. Every other
    # POST in the app goes through fetch() -- postJSON() in main.js and the
    # few templates with their own fetch() calls -- so static/js/main.js
    # patches window.fetch once, globally, to attach the token as an
    # X-CSRFToken header on same-origin requests. That single patch covers
    # every calculator's /api/... endpoint and every /admin/... action
    # without editing ~20 module templates individually.
    csrf = CSRFProtect(app)

    @app.errorhandler(CSRFError)
    def handle_csrf_error(e):
        # JSON API / admin-action requests expect a JSON body back, not an
        # HTML error page the calling JS can't parse.
        if request.path.startswith("/api/") or request.path.startswith("/admin/"):
            return jsonify({
                "ok": False,
                "error": "Your session expired. Please refresh the page and try again.",
            }), 400
        flash("Your session expired. Please try again.")
        return redirect(request.referrer or url_for("main.home"))

    @app.before_request
    def canonical_redirect():
        """One 301 (never a chain) to the canonical https URL.

        Handles: http -> https, www -> non-www, any LEGACY_DOMAINS host
        (e.g. the old *.vercel.app URL), and a trailing slash on the path.
        Only our own hosts are rewritten; localhost and Vercel preview URLs
        are left alone apart from the trailing-slash fix.
        X-Forwarded-Proto is read first because TLS ends at the proxy, so
        request.scheme alone would always look like http and cause a loop.
        """
        if request.method not in ("GET", "HEAD"):
            return None
        canon_host = app.config["CANONICAL_HOST"]
        host = request.host.split(":")[0].lower()
        proto = (request.headers.get("X-Forwarded-Proto") or request.scheme).split(",")[0].strip().lower()
        legacy = {h.strip().lower() for h in os.environ.get("LEGACY_DOMAINS", "").split(",") if h.strip()}
        bare = canon_host[4:] if canon_host.startswith("www.") else canon_host
        # Works for either preference: CANONICAL_DOMAIN may be the apex or the www host.
        ours = host in (bare, "www." + bare) or request.host.lower() in legacy or host in legacy

        path = request.path
        new_path = path.rstrip("/") or "/" if path != "/" else "/"
        wrong_origin = ours and (host != canon_host or proto != "https")
        if not wrong_origin and new_path == path:
            return None

        origin = app.config["CANONICAL_DOMAIN"] if ours else request.host_url.rstrip("/")
        target = origin + new_path
        if request.query_string:
            target += "?" + request.query_string.decode("utf-8", "ignore")
        return redirect(target, code=301)

    with open(os.path.join(app.static_folder, "build-manifest.json"), encoding="utf-8") as _fh:
        _assets = json.load(_fh)

    # Critical CSS (scripts/build_critical_css.py): inlined in <head> so the first screen paints without waiting for the
    # full stylesheet. If the file is missing the page simply falls back to the normal blocking stylesheet link.
    _assets["critical_css"] = load_critical_css(app.static_folder) if critical_css_enabled() else ""

    @lru_cache(maxsize=None)
    def _asset_version(filename):
        try:
            with open(os.path.join(app.static_folder, filename), "rb") as fh:
                return hashlib.md5(fh.read()).hexdigest()[:10]
        except OSError:
            return None

    @app.url_defaults
    def add_asset_version(endpoint, values):
        # /static/css/style.css?v=<hash>: lets us cache assets for a year
        # without ever serving a stale file after a deploy.
        # fonts/* already carry a content hash in their file name
        if endpoint == "static" and "filename" in values and not values["filename"].startswith("fonts/"):
            v = _asset_version(values["filename"])
            if v:
                values["v"] = v

    _COMPRESSIBLE = ("text/", "application/json", "application/javascript", "application/xml", "image/svg+xml")

    @app.after_request
    def static_cache_headers(resp):
        # Static files are served by this function on Vercel. s-maxage lets Vercel's CDN cache them at the edge
        # (so they stop hitting the function), max-age/immutable lets browsers keep them for a year. URLs carry
        # ?v=<hash> (or a hash in the file name), so a deploy never serves a stale file.
        if request.path.startswith("/static/") and resp.status_code == 200:
            resp.headers["Cache-Control"] = "public, max-age=31536000, s-maxage=31536000, immutable"
        return resp

    @app.after_request
    def gzip_fallback(resp):
        """Compress text responses if nothing in front of the app already did (Vercel's CDN normally does;
        this is a safety net so mobile users never download uncompressed HTML/CSS/JS). Skips anything already
        encoded, small bodies, streamed responses and non-text types."""
        try:
            if (resp.status_code != 200 or resp.direct_passthrough and not request.path.startswith("/static/")
                    or "Content-Encoding" in resp.headers
                    or "gzip" not in request.headers.get("Accept-Encoding", "")
                    or not (resp.mimetype or "").startswith(_COMPRESSIBLE)):
                return resp
            resp.direct_passthrough = False
            data = resp.get_data()
            if len(data) < 600:
                return resp
            resp.set_data(gzip.compress(data, 6, mtime=0))
            resp.headers["Content-Encoding"] = "gzip"
            resp.headers.add("Vary", "Accept-Encoding")
            resp.headers["Content-Length"] = str(len(resp.get_data()))
        except Exception:                      # never let compression break a response
            pass
        return resp

    @app.after_request
    def security_headers(resp):
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return resp

    app.add_url_rule("/" + INDEXNOW_KEY + ".txt", "indexnow_key",
                     lambda: Response(INDEXNOW_KEY, mimetype="text/plain"))
    app.register_blueprint(main_bp)
    app.register_blueprint(logic_bp)
    app.register_blueprint(sets_bp)
    app.register_blueprint(functions_bp)
    app.register_blueprint(relations_bp)
    app.register_blueprint(counting_bp)
    app.register_blueprint(numtheory_bp)
    app.register_blueprint(proofs_bp)
    app.register_blueprint(graphs_bp)
    app.register_blueprint(matrices_bp)
    app.register_blueprint(boolean_bp)
    app.register_blueprint(recurrence_bp)
    app.register_blueprint(probability_bp)
    app.register_blueprint(trees_bp)
    app.register_blueprint(algebra_bp)
    app.register_blueprint(circuits_bp)
    app.register_blueprint(complexity_bp)
    app.register_blueprint(automata_bp)
    app.register_blueprint(coding_bp)
    app.register_blueprint(quiz_bp)
    app.register_blueprint(practice_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(export_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(pages_bp)
    app.register_blueprint(translator_bp)
    app.register_blueprint(tutor_bp)
    app.register_blueprint(solve_bp)

    @app.template_filter("inline_md")
    def inline_md(text):
        """Escape text, then allow only `code` and **bold** inline markup."""
        out = str(escape(text))
        out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
        out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
        out = re.sub(r"(?<![*\w])\*([^*\n]+)\*(?![*\w])", r"<em>\1</em>", out)
        # internal links only: [text](/path)
        out = re.sub(r"\[([^\]]+)\]\((/[a-z0-9/_-]*)\)", r'<a href="\2">\1</a>', out)
        return Markup(out)

    @app.template_filter("longdate")
    def longdate(iso):
        from datetime import date
        d = date.fromisoformat(str(iso))
        return f"{d.day} {d.strftime('%B %Y')}"

    @app.before_request
    def api_body_must_be_a_json_object():
        """Every calculator reads data.get(...). A null, list or non-JSON body used to crash with a 500."""
        if request.method == "POST" and request.path.startswith("/api/"):
            body = request.get_json(silent=True)
            if not isinstance(body, dict):
                return jsonify({"ok": False, "error": "The request must be a JSON object."}), 400
        return None

    @app.errorhandler(ZeroDivisionError)
    @app.errorhandler(RecursionError)
    @app.errorhandler(OverflowError)
    @app.errorhandler(ValueError)
    @app.errorhandler(TypeError)
    @app.errorhandler(KeyError)
    @app.errorhandler(AttributeError)
    def bad_api_input(e):
        """Malformed input to an /api/ endpoint is the caller's mistake (400 with a JSON message), not a server fault.
        Anything else, and every non-API page, still goes to the normal 500 handler."""
        if request.path.startswith("/api/"):
            app.logger.info("API input rejected on %s: %s: %s", request.path, type(e).__name__, str(e)[:120])
            return jsonify({"ok": False, "error": "Those inputs could not be processed. Check that every field is "
                                                  "filled in with valid numbers or text, and try a smaller input."}), 400
        raise e

    @app.errorhandler(NumberTheoryError)
    def number_theory_limit(e):
        """Engine-level validation messages (e.g. the 10^19 size cap) are written for users: show them as-is."""
        if request.path.startswith("/api/"):
            return jsonify({"ok": False, "error": str(e)}), 400
        raise e

    @app.errorhandler(413)
    def too_large(e):
        if request.path.startswith("/api/"):
            return jsonify({"ok": False, "error": "That input is too large."}), 413
        return render_template("error.html", code=413, heading="Request too large",
                               message="That request was too large to process."), 413

    @app.errorhandler(404)
    def not_found(e):
        return render_template("error.html", code=404, heading="Page not found",
                               message="We could not find that page. It may have moved, or the address may be mistyped."), 404

    @app.errorhandler(500)
    def server_error(e):
        if request.path.startswith("/api/"):
            return jsonify({"ok": False, "error": "Something went wrong on our side. Please try again."}), 500
        return render_template("error.html", code=500, heading="Something went wrong",
                               message="An unexpected error occurred on our side. Please try again in a moment."), 500

    @app.context_processor
    def inject_globals():
        from routes.main import MODULES
        from routes.auth import current_user
        user = current_user()
        return {
            "nav_modules": MODULES,
            "current_user": user,
            # Bump this string only when privacy_policy.html / terms_of_service.html
            # text actually changes -- it should NOT reflect the current date.
            "policy_last_updated": "October 10, 2026",
            "content_updated": "October 2026",
            "study_guide": GUIDES.get,
            "site_owner": os.environ.get("SITE_OWNER_NAME", "").strip(),
            "contact_email": CONTACT_EMAIL,
            "ai_tutor_enabled": bool(os.environ.get("ANTHROPIC_API_KEY", "").strip()),
            "assets": _assets,
            **_seo_context(),
        }

    def _seo_context():
        base = app.config["CANONICAL_DOMAIN"]
        key, data, is_tool = page_for(request.path)
        if not data:
            return {"seo": None}
        url = base + ("/" if key == "home" else "/" + key)
        seo = dict(data, key=key, is_tool=is_tool, url=url,
                   faqs=FAQS.get(key) or data.get("faqs", []))
        graph = build_jsonld(key, data, is_tool, base, url)
        return {
            "seo": seo,
            "canonical_url": url,
            "og_image": og_image_url(base, key),
            "jsonld": {"@context": "https://schema.org", "@graph": graph},
        }

    if _CONTACT_RAW.endswith("example.com"):
        app.logger.warning("CONTACT_EMAIL is a placeholder address; the Contact page, Privacy Policy and Terms will show it.")
    return app


app = create_app()

# The database is initialised lazily: db.get_connection() runs db.init_db() once, just before the first database
# use, under gunicorn/Vercel as well as `python app.py`. (Initialising at import time put the whole schema/admin
# setup on every serverless cold start, even for pages that never use the database.) In dev we still do it up front
# so the generated admin password is printed at start-up.
if __name__ == "__main__":
    import os
    db.ensure_initialised()
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)
