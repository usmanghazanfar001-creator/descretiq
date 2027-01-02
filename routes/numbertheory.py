from flask import Blueprint, render_template, request, jsonify
from logic_engine import number_theory as nt
from routes.auth import enforce_daily_limit

numtheory_bp = Blueprint("numtheory", __name__)


@numtheory_bp.route("/number-theory")
def numtheory_page():
    return render_template("number_theory.html")


@numtheory_bp.route("/api/numtheory/prime", methods=["POST"])
@enforce_daily_limit
def api_prime():
    data = request.get_json()
    n = int(data.get("n"))
    return jsonify({"ok": True, "result": {"n": n, "is_prime": nt.is_prime(n)}})


@numtheory_bp.route("/api/numtheory/factorize", methods=["POST"])
@enforce_daily_limit
def api_factorize():
    data = request.get_json()
    try:
        result = nt.prime_factorization(int(data.get("n")))
        return jsonify({"ok": True, "result": result})
    except nt.NumberTheoryError as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@numtheory_bp.route("/api/numtheory/gcd", methods=["POST"])
@enforce_daily_limit
def api_gcd():
    data = request.get_json(silent=True) or {}
    parsed = []
    for key, label in (("a", "first"), ("b", "second")):
        raw = data.get(key)
        text = "" if raw is None else str(raw).strip()
        if text == "":
            return jsonify({"ok": False, "error": f"Enter the {label} number."}), 400
        try:
            if isinstance(raw, float) and not raw.is_integer():
                raise ValueError
            parsed.append(int(raw) if isinstance(raw, (int, float)) and not isinstance(raw, bool) else int(text))
        except (TypeError, ValueError):
            return jsonify({"ok": False, "error": f"The {label} number must be a whole number such as 48, -18 or 0 "
                                                  f"(no decimals, fractions or letters)."}), 400
    a, b = parsed
    result = nt.gcd_steps(a, b)
    try:                      # additive: the keys above are unchanged; the page shows this only when asked
        result["explained"] = nt.gcd_explained(a, b)
    except nt.NumberTheoryError as e:
        result["explained"] = {"error": str(e)}
    if "error" not in result["explained"]:
        result["explained"]["bezout"] = nt.gcd_bezout_summary(a, b)
    return jsonify({"ok": True, "result": result})


@numtheory_bp.route("/api/numtheory/lcm", methods=["POST"])
@enforce_daily_limit
def api_lcm():
    data = request.get_json()
    a, b = int(data.get("a")), int(data.get("b"))
    return jsonify({"ok": True, "result": {"a": a, "b": b, "lcm": nt.lcm(a, b)}})


@numtheory_bp.route("/api/numtheory/extended-euclidean", methods=["POST"])
@enforce_daily_limit
def api_extended_euclidean():
    data = request.get_json()
    try:
        a, b = int(data.get("a")), int(data.get("b"))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "a and b must be integers"}), 400
    try:
        result = nt.extended_gcd(a, b)
    except nt.NumberTheoryError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    return jsonify({"ok": True, "result": result})


@numtheory_bp.route("/api/numtheory/modular-inverse", methods=["POST"])
@enforce_daily_limit
def api_modular_inverse():
    data = request.get_json()
    try:
        a, m = int(data.get("a")), int(data.get("m"))
        result = nt.modular_inverse(a, m)
        return jsonify({"ok": True, "result": result})
    except nt.NumberTheoryError as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@numtheory_bp.route("/api/numtheory/congruence", methods=["POST"])
@enforce_daily_limit
def api_congruence():
    data = request.get_json()
    a, b, m = int(data.get("a")), int(data.get("b")), int(data.get("m"))
    return jsonify({"ok": True, "result": nt.congruence_check(a, b, m)})


@numtheory_bp.route("/api/numtheory/crt", methods=["POST"])
@enforce_daily_limit
def api_crt():
    data = request.get_json()
    try:
        remainders = [int(x) for x in data.get("remainders", [])]
        moduli = [int(x) for x in data.get("moduli", [])]
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Remainders and moduli must be integers"}), 400
    try:
        result = nt.chinese_remainder_theorem(remainders, moduli)
    except nt.NumberTheoryError as e:
        # Bad input (mismatched lengths, non-positive modulus, etc.)
        return jsonify({"ok": False, "error": str(e)}), 400
    # A domain "no solution exists" is a valid, well-explained result, not an
    # input error, so it is still returned as ok:True with solvable:False.
    return jsonify({"ok": True, "result": result})


@numtheory_bp.route("/api/numtheory/totient", methods=["POST"])
@enforce_daily_limit
def api_totient():
    data = request.get_json()
    try:
        n = int(data.get("n"))
        result = nt.euler_totient(n)
        return jsonify({"ok": True, "result": result})
    except nt.NumberTheoryError as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@numtheory_bp.route("/api/numtheory/fermat", methods=["POST"])
@enforce_daily_limit
def api_fermat():
    data = request.get_json()
    try:
        a, p = int(data.get("a")), int(data.get("p"))
        result = nt.fermats_little_theorem_check(a, p)
        return jsonify({"ok": True, "result": result})
    except nt.NumberTheoryError as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@numtheory_bp.route("/api/numtheory/euler-theorem", methods=["POST"])
@enforce_daily_limit
def api_euler_theorem():
    data = request.get_json()
    try:
        a, n = int(data.get("a")), int(data.get("n"))
        result = nt.eulers_theorem_check(a, n)
        return jsonify({"ok": True, "result": result})
    except nt.NumberTheoryError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
