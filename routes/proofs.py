from flask import Blueprint, render_template, request, jsonify
from logic_engine import proofs as proofs_engine
from routes.auth import enforce_daily_limit

proofs_bp = Blueprint("proofs", __name__)


@proofs_bp.route("/proofs")
def proofs_page():
    return render_template("proofs.html", examples=proofs_engine.EXAMPLES)


@proofs_bp.route("/api/proofs/check", methods=["POST"])
@enforce_daily_limit
def api_check_proof():
    data = request.get_json()
    technique = data.get("technique", "")
    steps = data.get("steps", "")
    result = proofs_engine.check_proof(technique, steps)
    return jsonify({"ok": True, "result": result})
