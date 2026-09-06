from flask import Blueprint, render_template, request, jsonify
import database as db
from logic_engine import recurrence_ops as rops
from routes.auth import enforce_daily_limit, resolve_history_username

recurrence_bp = Blueprint("recurrence", __name__)


@recurrence_bp.route("/recurrence-relations")
def recurrence_page():
    return render_template("recurrence_relations.html")


@recurrence_bp.route("/api/recurrence/solve", methods=["POST"])
@enforce_daily_limit
def api_recurrence_solve():
    data = request.get_json() or {}
    order = data.get("order", "first")
    try:
        n_terms = int(data.get("n_terms", 10))
        if n_terms < 1 or n_terms > 100:
            return jsonify({"ok": False, "error": "Number of terms must be between 1 and 100."}), 400

        if order == "first":
            a0 = float(data.get("a0", 0))
            r = float(data.get("r", 1))
            d = float(data.get("d", 0))
            terms = rops.first_order_terms(a0, r, d, n_terms)
            sol = rops.solve_first_order(a0, r, d)
            result = {"order": "first", "terms": terms, **sol}
        else:
            a0 = float(data.get("a0", 0))
            a1 = float(data.get("a1", 1))
            c1 = float(data.get("c1", 1))
            c2 = float(data.get("c2", 1))
            terms = rops.second_order_terms(c1, c2, a0, a1, n_terms)
            sol = rops.solve_second_order_homogeneous(c1, c2, a0, a1)
            result = {"order": "second", "terms": terms, **sol}

        db.log_history(resolve_history_username(data), "Recurrence Relations", f"{order}-order",
                        str(data), result.get("closed_form", ""))
        return jsonify({"ok": True, "result": result})
    except rops.RecurrenceError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except (ValueError, TypeError) as e:
        return jsonify({"ok": False, "error": f"Invalid input: {e}"}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not solve recurrence: {e}"}), 400
