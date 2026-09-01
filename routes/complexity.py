from flask import Blueprint, render_template, request, jsonify
import database as db
from logic_engine import complexity_ops as comp
from routes.auth import enforce_daily_limit, resolve_history_username

complexity_bp = Blueprint("complexity", __name__)


@complexity_bp.route("/algorithms-complexity")
def complexity_page():
    return render_template("algorithms_complexity.html")


@complexity_bp.route("/api/complexity/compare", methods=["POST"])
@enforce_daily_limit
def api_complexity_compare():
    data = request.get_json() or {}
    try:
        n = int(data.get("n", 10))
        result = comp.compare_growth(n)
        db.log_history(resolve_history_username(data), "Algorithms & Complexity", "Compare Growth",
                        f"n={n}", str(result["ranked_smallest_to_largest"]))
        return jsonify({"ok": True, "result": result})
    except comp.ComplexityError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except (ValueError, TypeError) as e:
        return jsonify({"ok": False, "error": f"Invalid input: {e}"}), 400


@complexity_bp.route("/api/complexity/sort", methods=["POST"])
@enforce_daily_limit
def api_complexity_sort():
    data = request.get_json() or {}
    try:
        arr = [float(x) for x in str(data.get("array", "")).split(",") if x.strip() != ""]
        if not arr:
            return jsonify({"ok": False, "error": "Provide at least one number."}), 400
        if len(arr) > 30:
            return jsonify({"ok": False, "error": "Limit to 30 numbers for a readable step trace."}), 400
        arr = [int(x) if x == int(x) else x for x in arr]
        result = comp.bubble_sort_steps(arr)
        db.log_history(resolve_history_username(data), "Algorithms & Complexity", "Bubble Sort",
                        str(arr), str(result["sorted"]))
        return jsonify({"ok": True, "result": result})
    except ValueError:
        return jsonify({"ok": False, "error": "Array must be comma-separated numbers."}), 400


@complexity_bp.route("/api/complexity/search", methods=["POST"])
@enforce_daily_limit
def api_complexity_search():
    data = request.get_json() or {}
    try:
        arr = [float(x) for x in str(data.get("array", "")).split(",") if x.strip() != ""]
        arr = [int(x) if x == int(x) else x for x in arr]
        target_raw = float(data.get("target", 0))
        target = int(target_raw) if target_raw == int(target_raw) else target_raw
        if not arr:
            return jsonify({"ok": False, "error": "Provide at least one number."}), 400
        result = comp.binary_search_steps(arr, target)
        db.log_history(resolve_history_username(data), "Algorithms & Complexity", "Binary Search",
                        f"{arr}, target={target}", str(result["found_index"]))
        return jsonify({"ok": True, "result": result})
    except ValueError:
        return jsonify({"ok": False, "error": "Array and target must be numbers."}), 400
