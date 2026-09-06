from flask import Blueprint, render_template, request, jsonify
import database as db
from logic_engine import probability_ops as prob
from routes.auth import enforce_daily_limit, resolve_history_username

probability_bp = Blueprint("probability", __name__)


@probability_bp.route("/probability")
def probability_page():
    return render_template("probability.html")


@probability_bp.route("/api/probability/compute", methods=["POST"])
@enforce_daily_limit
def api_probability_compute():
    data = request.get_json() or {}
    op = data.get("operation")
    try:
        if op == "event":
            r = prob.event_probability(float(data["favorable"]), float(data["total"]))
        elif op == "conditional":
            r = prob.conditional_probability(float(data["p_a_and_b"]), float(data["p_b"]))
        elif op == "independence":
            r = prob.check_independence(float(data["p_a"]), float(data["p_b"]), float(data["p_a_and_b"]))
        elif op == "bayes":
            r = prob.bayes_theorem_partition(float(data["p_b_given_a"]), float(data["p_a"]),
                                              float(data["p_b_given_not_a"]))
        elif op == "expectation":
            values = [float(x) for x in str(data.get("values", "")).split(",") if x.strip() != ""]
            probs = [float(x) for x in str(data.get("probabilities", "")).split(",") if x.strip() != ""]
            r = prob.expected_value_variance(values, probs)
        else:
            return jsonify({"ok": False, "error": f"Unknown operation '{op}'."}), 400

        db.log_history(resolve_history_username(data), "Probability", op, str(data), str(r.get("probability", r)))
        return jsonify({"ok": True, "result": r})
    except prob.ProbabilityError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except (KeyError, ValueError) as e:
        return jsonify({"ok": False, "error": f"Missing or invalid input: {e}"}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not compute: {e}"}), 400
