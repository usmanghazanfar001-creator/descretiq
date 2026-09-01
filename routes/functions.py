from flask import Blueprint, render_template, request, jsonify
import database as db
from logic_engine import functions_ops as fops
from routes.auth import enforce_daily_limit, resolve_history_username

functions_bp = Blueprint("functions", __name__)


@functions_bp.route("/functions")
def functions_page():
    return render_template("functions.html")


@functions_bp.route("/api/functions/analyze", methods=["POST"])
@enforce_daily_limit
def api_functions_analyze():
    data = request.get_json()
    try:
        result = fops.analyze_function(
            data.get("domain", ""), data.get("codomain", ""), data.get("mapping", "")
        )
        db.log_history(resolve_history_username(data), "Functions", "Analyze",
                        data.get("mapping", ""), "valid" if result["is_valid_function"] else "invalid")
        return jsonify({"ok": True, "result": result})
    except fops.FunctionError as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@functions_bp.route("/api/functions/compose", methods=["POST"])
@enforce_daily_limit
def api_functions_compose():
    data = request.get_json()
    try:
        result = fops.compose_functions(data.get("f", ""), data.get("g", ""))
        return jsonify({"ok": True, "result": result})
    except fops.FunctionError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
