"""
Discrete Mathematics Calculator
--------------------------------
Main Flask application entrypoint. Registers blueprints (MVC-style
"controllers") for every module and initializes the SQLite database.

Run with:
    python app.py
Then open http://127.0.0.1:5000 in your browser.
"""
import gzip
import os
from flask import Flask, request, url_for
import database as db

from routes.main import main_bp
from routes.logic import logic_bp
from routes.sets import sets_bp
from routes.functions import functions_bp
from routes.relations import relations_bp
from routes.counting import counting_bp
from routes.numbertheory import numtheory_bp
from routes.proofs import proofs_bp
from routes.quiz import quiz_bp
from routes.practice import practice_bp
from routes.admin import admin_bp
from routes.export import export_bp


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "discrete-math-calculator-dev-secret-key-change-in-production"
    app.config["JSON_SORT_KEYS"] = False
    app.config["TEMPLATES_AUTO_RELOAD"] = False

    app.register_blueprint(main_bp)
    app.register_blueprint(logic_bp)
    app.register_blueprint(sets_bp)
    app.register_blueprint(functions_bp)
    app.register_blueprint(relations_bp)
    app.register_blueprint(counting_bp)
    app.register_blueprint(numtheory_bp)
    app.register_blueprint(proofs_bp)
    app.register_blueprint(quiz_bp)
    app.register_blueprint(practice_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(export_bp)

    @app.context_processor
    def inject_globals():
        from routes.main import MODULES
        return {"nav_modules": MODULES, "static_url": static_url}

    def static_url(filename):
        """url_for('static') with a ?v=<mtime> cache-buster so assets can be cached for a year."""
        try:
            v = int(os.path.getmtime(os.path.join(app.static_folder, filename)))
        except OSError:
            v = 0
        return url_for("static", filename=filename, v=v)

    COMPRESSIBLE = ("text/", "application/json", "application/javascript", "image/svg+xml")

    @app.after_request
    def optimize_response(resp):
        # --- Caching: fingerprinted static files are immutable; HTML always revalidates
        if request.endpoint == "static":
            if request.args.get("v"):
                resp.headers["Cache-Control"] = "public, max-age=31536000, immutable"
            else:
                resp.headers["Cache-Control"] = "public, max-age=3600"

        # --- Security / best-practice headers
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        resp.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")

        # --- gzip compression (HTML, CSS, JS, JSON): 70-80% smaller transfers
        if (
            resp.status_code == 200
            and not resp.direct_passthrough
            and "gzip" in request.headers.get("Accept-Encoding", "")
            and "Content-Encoding" not in resp.headers
            and (resp.mimetype or "").startswith(COMPRESSIBLE)
        ):
            data = resp.get_data()
            if len(data) > 500:
                resp.set_data(gzip.compress(data, compresslevel=6))
                resp.headers["Content-Encoding"] = "gzip"
                resp.headers["Content-Length"] = str(len(resp.get_data()))
                resp.headers.add("Vary", "Accept-Encoding")
        return resp

    return app


app = create_app()

if __name__ == "__main__":
    db.init_db()
    app.run(debug=True, host="127.0.0.1", port=5000)
