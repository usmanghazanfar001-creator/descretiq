from flask import Blueprint, render_template, request, jsonify
import database as db
from logic_engine import relations_ops as rops
from routes.auth import enforce_daily_limit, resolve_history_username

relations_bp = Blueprint("relations", __name__)


@relations_bp.route("/relations")
def relations_page():
    return render_template("relations.html")


@relations_bp.route("/api/relations/analyze", methods=["POST"])
@enforce_daily_limit
def api_relations_analyze():
    data = request.get_json()
    try:
        result = rops.analyze_relation(data.get("set", ""), data.get("pairs", ""))
        db.log_history(resolve_history_username(data), "Relations", "Analyze",
                        data.get("pairs", ""), str(result["properties"]))
        return jsonify({"ok": True, "result": result})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@relations_bp.route("/api/relations/closure", methods=["POST"])
@enforce_daily_limit
def api_relations_closure():
    data = request.get_json()
    try:
        result = rops.relation_closure(data.get("set", ""), data.get("pairs", ""), data.get("closure_type", "reflexive"))
        return jsonify({"ok": True, "result": result})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@relations_bp.route("/api/relations/compose", methods=["POST"])
@enforce_daily_limit
def api_relations_compose():
    data = request.get_json()
    try:
        result = rops.compose_relations(data.get("pairs1", ""), data.get("pairs2", ""))
        return jsonify({"ok": True, "result": result})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 400
