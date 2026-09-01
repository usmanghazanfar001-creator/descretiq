from flask import Blueprint, render_template, request, jsonify
import database as db
from logic_engine import matrix_ops as mops
from routes.auth import enforce_daily_limit, resolve_history_username

matrices_bp = Blueprint("matrices", __name__)


@matrices_bp.route("/matrices")
def matrices_page():
    return render_template("matrices.html")


@matrices_bp.route("/api/matrices/compute", methods=["POST"])
@enforce_daily_limit
def api_matrices_compute():
    data = request.get_json() or {}
    op = data.get("operation")
    try:
        a = mops.parse_matrix(data.get("matrix_a", ""))
        result = {"operation": op, "matrix_a": a}

        if op in ("add", "subtract", "multiply"):
            b = mops.parse_matrix(data.get("matrix_b", ""))
            result["matrix_b"] = b
            if op == "add":
                result["result"] = mops.add(a, b)
            elif op == "subtract":
                result["result"] = mops.subtract(a, b)
            else:
                result["result"], result["steps"] = mops.multiply(a, b)
        elif op == "transpose":
            result["result"] = mops.transpose(a)
        elif op == "determinant":
            val, steps = mops.determinant(a)
            result["result"] = val
            result["steps"] = steps
        elif op == "inverse":
            inv, det, det_steps = mops.inverse(a)
            result["result"] = inv
            result["determinant"] = det
            result["steps"] = det_steps
        else:
            return jsonify({"ok": False, "error": f"Unknown operation '{op}'."}), 400

        db.log_history(resolve_history_username(data), "Matrices", op.capitalize(),
                        mops.fmt(a), str(result.get("result")))
        return jsonify({"ok": True, "result": result})
    except mops.MatrixError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not compute: {e}"}), 400
