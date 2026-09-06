from flask import Blueprint, render_template, request, jsonify
import database as db
from logic_engine import coding_theory as ct
from routes.auth import enforce_daily_limit, resolve_history_username

coding_bp = Blueprint("coding", __name__)


@coding_bp.route("/coding-theory")
def coding_page():
    return render_template("coding_theory.html")


@coding_bp.route("/api/coding/compute", methods=["POST"])
@enforce_daily_limit
def api_coding_compute():
    data = request.get_json() or {}
    op = data.get("operation")
    try:
        if op == "hamming_distance":
            r = ct.hamming_distance(data.get("a", ""), data.get("b", ""))
        elif op == "parity_encode":
            r = ct.even_parity_bit(data.get("bits", ""))
        elif op == "parity_check":
            r = ct.check_parity(data.get("codeword", ""))
        elif op == "hamming74_encode":
            r = ct.hamming_encode(data.get("data", ""))
        elif op == "hamming74_decode":
            r = ct.hamming_decode(data.get("codeword", ""))
        else:
            return jsonify({"ok": False, "error": f"Unknown operation '{op}'."}), 400

        db.log_history(resolve_history_username(data), "Coding Theory", op, str(data), str(r))
        return jsonify({"ok": True, "result": r})
    except ct.CodingError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not compute: {e}"}), 400
