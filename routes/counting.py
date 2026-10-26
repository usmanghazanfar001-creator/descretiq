from flask import Blueprint, render_template, request, jsonify
import database as db
from logic_engine import counting_ops as cops

counting_bp = Blueprint("counting", __name__)


@counting_bp.route("/counting")
def counting_page():
    return render_template("counting.html")


@counting_bp.route("/api/counting/factorial", methods=["POST"])
def api_factorial():
    data = request.get_json()
    try:
        n = int(data.get("n"))
        result = cops.factorial(n)
        return jsonify({"ok": True, "result": result})
    except (cops.CountingError, ValueError) as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@counting_bp.route("/api/counting/permutation", methods=["POST"])
def api_permutation():
    data = request.get_json()
    try:
        n, r = int(data.get("n")), int(data.get("r"))
        result = cops.permutation(n, r)
        return jsonify({"ok": True, "result": result, "formula": f"P({n},{r}) = {n}!/({n}-{r})! = {result}"})
    except (cops.CountingError, ValueError) as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@counting_bp.route("/api/counting/combination", methods=["POST"])
def api_combination():
    data = request.get_json()
    try:
        n, r = int(data.get("n")), int(data.get("r"))
        result = cops.combination(n, r)
        return jsonify({"ok": True, "result": result, "formula": f"C({n},{r}) = {n}!/({r}!({n}-{r})!) = {result}"})
    except (cops.CountingError, ValueError) as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@counting_bp.route("/api/counting/addition-rule", methods=["POST"])
def api_addition_rule():
    data = request.get_json()
    try:
        tasks = [int(x) for x in data.get("tasks", [])]
        result = cops.addition_rule(tasks)
        return jsonify({"ok": True, "result": result})
    except (cops.CountingError, ValueError) as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@counting_bp.route("/api/counting/product-rule", methods=["POST"])
def api_product_rule():
    data = request.get_json()
    try:
        tasks = [int(x) for x in data.get("tasks", [])]
        result = cops.product_rule(tasks)
        return jsonify({"ok": True, "result": result})
    except (cops.CountingError, ValueError) as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@counting_bp.route("/api/counting/pigeonhole", methods=["POST"])
def api_pigeonhole():
    data = request.get_json()
    try:
        pigeons, holes = int(data.get("pigeons")), int(data.get("holes"))
        result = cops.pigeonhole(pigeons, holes)
        return jsonify({"ok": True, "result": result})
    except (cops.CountingError, ValueError) as e:
        return jsonify({"ok": False, "error": str(e)}), 400
