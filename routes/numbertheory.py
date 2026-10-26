from flask import Blueprint, render_template, request, jsonify
from logic_engine import number_theory as nt

numtheory_bp = Blueprint("numtheory", __name__)


@numtheory_bp.route("/number-theory")
def numtheory_page():
    return render_template("number_theory.html")


@numtheory_bp.route("/api/numtheory/prime", methods=["POST"])
def api_prime():
    data = request.get_json()
    n = int(data.get("n"))
    return jsonify({"ok": True, "result": {"n": n, "is_prime": nt.is_prime(n)}})


@numtheory_bp.route("/api/numtheory/factorize", methods=["POST"])
def api_factorize():
    data = request.get_json()
    try:
        result = nt.prime_factorization(int(data.get("n")))
        return jsonify({"ok": True, "result": result})
    except nt.NumberTheoryError as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@numtheory_bp.route("/api/numtheory/gcd", methods=["POST"])
def api_gcd():
    data = request.get_json()
    a, b = int(data.get("a")), int(data.get("b"))
    result = nt.gcd_steps(a, b)
    return jsonify({"ok": True, "result": result})


@numtheory_bp.route("/api/numtheory/lcm", methods=["POST"])
def api_lcm():
    data = request.get_json()
    a, b = int(data.get("a")), int(data.get("b"))
    return jsonify({"ok": True, "result": {"a": a, "b": b, "lcm": nt.lcm(a, b)}})


@numtheory_bp.route("/api/numtheory/extended-euclidean", methods=["POST"])
def api_extended_euclidean():
    data = request.get_json()
    a, b = int(data.get("a")), int(data.get("b"))
    result = nt.extended_gcd(a, b)
    return jsonify({"ok": True, "result": result})


@numtheory_bp.route("/api/numtheory/modular-inverse", methods=["POST"])
def api_modular_inverse():
    data = request.get_json()
    try:
        a, m = int(data.get("a")), int(data.get("m"))
        result = nt.modular_inverse(a, m)
        return jsonify({"ok": True, "result": result})
    except nt.NumberTheoryError as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@numtheory_bp.route("/api/numtheory/congruence", methods=["POST"])
def api_congruence():
    data = request.get_json()
    a, b, m = int(data.get("a")), int(data.get("b")), int(data.get("m"))
    return jsonify({"ok": True, "result": nt.congruence_check(a, b, m)})


@numtheory_bp.route("/api/numtheory/crt", methods=["POST"])
def api_crt():
    data = request.get_json()
    try:
        remainders = [int(x) for x in data.get("remainders", [])]
        moduli = [int(x) for x in data.get("moduli", [])]
        result = nt.chinese_remainder_theorem(remainders, moduli)
        return jsonify({"ok": True, "result": result})
    except nt.NumberTheoryError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
