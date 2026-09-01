from flask import Blueprint, render_template, request, jsonify
import database as db
from logic_engine import logic_circuits as lc
from routes.auth import enforce_daily_limit, resolve_history_username

circuits_bp = Blueprint("circuits", __name__)


@circuits_bp.route("/logic-circuits")
def circuits_page():
    return render_template("logic_circuits.html")


@circuits_bp.route("/api/circuits/generate", methods=["POST"])
@enforce_daily_limit
def api_circuits_generate():
    data = request.get_json() or {}
    circuit = data.get("circuit", "half_adder")
    if circuit not in lc.CIRCUITS:
        return jsonify({"ok": False, "error": f"Unknown circuit '{circuit}'."}), 400
    result = lc.CIRCUITS[circuit]()
    db.log_history(resolve_history_username(data), "Logic Circuits", "Generate", circuit, result["name"])
    return jsonify({"ok": True, "result": result})
