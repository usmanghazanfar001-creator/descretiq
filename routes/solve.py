from flask import Blueprint, jsonify, render_template, request

import database as db
from logic_engine import solver
from routes.auth import current_user

solve_bp = Blueprint("solve", __name__)


@solve_bp.route("/solve")
def solve_page():
    prefill = str(request.args.get("q") or "")[: solver.MAX_TEXT]            # /solve?q=... lets a problem be shared or linked
    return render_template("solve.html", examples=solver.SUPPORTED, prefill=prefill)


@solve_bp.route("/api/solve", methods=["POST"])
def api_solve():
    """Solve a problem written in text. Deterministic algorithms only, each cross-checked (see logic_engine/solver.py)."""
    data = request.get_json(silent=True) or {}
    text = str(data.get("text") or "")
    try:
        solution = solver.solve(text)
    except solver.NotRecognised as e:
        return jsonify({"ok": False, "error": str(e), "unrecognised": True, "examples": solver.SUPPORTED}), 400
    except solver.SolveError as e:
        return jsonify({"ok": False, "error": str(e), "examples": solver.SUPPORTED[:6]}), 400
    user = current_user()
    if user:                                                                  # signed-in students get it in their history
        try:
            db.log_history(user["username"], "Solver", solution["topic_label"], text[:300], solution["answer"][:300])
        except Exception:                                                     # history must never block an answer
            pass
    return jsonify({"ok": True, "solution": solution})
