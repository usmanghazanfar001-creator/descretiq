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
from flask import Flask, request, jsonify, redirect, url_for, flash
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


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "discrete-math-calculator-dev-secret-key-change-in-production"
    )
    app.config["JSON_SORT_KEYS"] = False
    app.config["ADSENSE_PUBLISHER_ID"] = os.environ.get("ADSENSE_PUBLISHER_ID", "")
    app.config["GA_MEASUREMENT_ID"] = os.environ.get("GA_MEASUREMENT_ID", "")
    app.config["CANONICAL_DOMAIN"] = os.environ.get("CANONICAL_DOMAIN", "").rstrip("/")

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
    def redirect_legacy_domain_to_canonical():
        # SEO: if a canonical domain is configured and this request arrived
        # on the old domain (e.g. the original *.vercel.app URL from before
        # a custom domain was set up), 301-redirect to the same path on the
        # canonical domain. This consolidates ranking signals onto one URL
        # instead of letting both domains rank as duplicate content.
        canonical = app.config.get("CANONICAL_DOMAIN")
        legacy_hosts = {h.strip().lower() for h in os.environ.get("LEGACY_DOMAINS", "").split(",") if h.strip()}
        if not canonical or not legacy_hosts:
            return None
        if request.host.lower() in legacy_hosts:
            target = canonical.rstrip("/") + request.full_path.rstrip("?")
            return redirect(target, code=301)
        return None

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
            "policy_last_updated": "September 20, 2026",
            "contact_email": os.environ.get("CONTACT_EMAIL", "support@example.com"),
        }

    return app


app = create_app()

# Make sure the SQLite DB/tables exist whether we're started via
# `python app.py` (dev) or via gunicorn/another WSGI server (production).
# Doing this only inside `if __name__ == "__main__"` meant the DB was
# never created in production, so every calculator route that logs a
# result via db.log_history() failed with "no such table: history".
db.init_db()

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)
