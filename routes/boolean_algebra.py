from flask import Blueprint, render_template, request, jsonify
import database as db
from logic_engine import boolean_algebra as bo
from routes.auth import enforce_daily_limit, resolve_history_username

boolean_bp = Blueprint("boolean", __name__)


@boolean_bp.route("/boolean-algebra")
def boolean_algebra_page():
    return render_template("boolean_algebra.html")


@boolean_bp.route("/api/boolean/truth-table", methods=["POST"])
@enforce_daily_limit
def api_boolean_truth_table():
    data = request.get_json() or {}
    expr = data.get("expression", "")
    try:
        tt = bo.truth_table(expr)
        num_vars = len(tt["variables"])
        result = {
            "expression": expr,
            "variables": tt["variables"],
            "rows": tt["rows"],
            "minterms": tt["minterms"],
            "maxterms": tt["maxterms"],
            "canonical_sop": bo.canonical_sop(tt["minterms"], num_vars, tt["variables"]),
            "canonical_pos": bo.canonical_pos(tt["maxterms"], num_vars, tt["variables"]),
        }
        minimal_sop, terms, steps = bo.quine_mccluskey(tt["minterms"], num_vars, tt["variables"])
        result["minimal_sop"] = minimal_sop
        result["minimization_steps"] = steps
        result["kmap"] = bo.karnaugh_map(tt["minterms"], num_vars, tt["variables"])    # None unless 2-4 variables

        db.log_history(resolve_history_username(data), "Boolean Algebra", "Truth Table",
                        expr, minimal_sop)
        return jsonify({"ok": True, "result": result})
    except bo.BooleanError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not evaluate: {e}"}), 400
