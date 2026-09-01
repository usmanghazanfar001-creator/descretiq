from flask import Blueprint, render_template, request, jsonify
import database as db
from logic_engine import sets_ops
from routes.auth import enforce_daily_limit, resolve_history_username

sets_bp = Blueprint("sets", __name__)


@sets_bp.route("/set-theory")
def sets_page():
    return render_template("set_theory.html")


@sets_bp.route("/api/sets/compute", methods=["POST"])
@enforce_daily_limit
def api_sets_compute():
    data = request.get_json()
    a_text = data.get("set_a", "")
    b_text = data.get("set_b", "")
    universal_text = data.get("universal", "").strip() or None
    try:
        result = sets_ops.all_operations(a_text, b_text, universal_text)
        db.log_history(resolve_history_username(data), "Set Theory", "All Operations",
                        f"A={a_text}, B={b_text}", result["union_str"])
        return jsonify({"ok": True, "result": result})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 400
