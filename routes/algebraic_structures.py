from flask import Blueprint, render_template, request, jsonify
import database as db
from logic_engine import algebraic_structures as alg
from routes.auth import enforce_daily_limit, resolve_history_username

algebra_bp = Blueprint("algebra", __name__)


@algebra_bp.route("/algebraic-structures")
def algebra_page():
    return render_template("algebraic_structures.html")


@algebra_bp.route("/api/algebra/analyze", methods=["POST"])
@enforce_daily_limit
def api_algebra_analyze():
    data = request.get_json() or {}
    try:
        result = alg.analyze_structure(data.get("elements", ""), data.get("table", ""))
        db.log_history(resolve_history_username(data), "Algebraic Structures", "Analyze",
                        data.get("elements", ""), result["classification"])
        return jsonify({"ok": True, "result": result})
    except alg.AlgebraError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not analyze structure: {e}"}), 400
