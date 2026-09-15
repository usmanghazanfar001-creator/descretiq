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
from flask import Flask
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
    app.config["GOOGLE_SITE_VERIFICATION"] = os.environ.get("GOOGLE_SITE_VERIFICATION", "")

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
