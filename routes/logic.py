from flask import Blueprint, render_template, request, jsonify
import database as db
from logic_engine import propositional as pl
from logic_engine import predicate as pred
from logic_engine.propositional import LogicSyntaxError
from logic_engine.predicate import PredicateError
from routes.auth import enforce_daily_limit, resolve_history_username

logic_bp = Blueprint("logic", __name__)


@logic_bp.route("/propositional-logic")
def propositional_page():
    return render_template("propositional_logic.html")


@logic_bp.route("/predicate-logic")
def predicate_page():
    return render_template("predicate_logic.html")


@logic_bp.route("/api/propositional/truth-table", methods=["POST"])
@enforce_daily_limit
def api_truth_table():
    data = request.get_json()
    expr = data.get("expression", "")
    try:
        result = pl.truth_table(expr)
        db.log_history(resolve_history_username(data), "Propositional Logic", "Truth Table", expr, result["normalized"])
        return jsonify({"ok": True, "result": result})
    except LogicSyntaxError as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@logic_bp.route("/api/propositional/classify", methods=["POST"])
@enforce_daily_limit
def api_classify():
    data = request.get_json()
    expr = data.get("expression", "")
    try:
        result = pl.classify(expr)
        db.log_history(resolve_history_username(data), "Propositional Logic", "Classify", expr, result["classification"])
        return jsonify({"ok": True, "result": result})
    except LogicSyntaxError as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@logic_bp.route("/api/propositional/equivalence", methods=["POST"])
@enforce_daily_limit
def api_equivalence():
    data = request.get_json()
    expr1, expr2 = data.get("expression1", ""), data.get("expression2", "")
    try:
        equivalent, counter, steps = pl.are_equivalent(expr1, expr2)
        db.log_history(resolve_history_username(data), "Propositional Logic", "Equivalence",
                        f"{expr1} vs {expr2}", str(equivalent))
        return jsonify({"ok": True, "equivalent": equivalent, "counterexample": counter, "steps": steps})
    except LogicSyntaxError as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@logic_bp.route("/api/propositional/simplify", methods=["POST"])
@enforce_daily_limit
def api_simplify():
    data = request.get_json()
    expr = data.get("expression", "")
    try:
        result = pl.simplify_expression(expr)
        db.log_history(resolve_history_username(data), "Propositional Logic", "Simplify", expr, result["rule_simplified"])
        return jsonify({"ok": True, "result": result})
    except LogicSyntaxError as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@logic_bp.route("/api/predicate/quantifier", methods=["POST"])
@enforce_daily_limit
def api_quantifier():
    data = request.get_json()
    try:
        result = pred.quantifier_eval(
            data.get("quantifier"), data.get("variable", "x"),
            data.get("domain", ""), data.get("predicate", "")
        )
        db.log_history(resolve_history_username(data), "Predicate Logic", "Quantifier Eval",
                        f"{data.get('quantifier')} {data.get('variable')} in {data.get('domain')}: {data.get('predicate')}",
                        str(result["truth_value"]))
        return jsonify({"ok": True, "result": result})
    except PredicateError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Evaluation error: {e}"}), 400


@logic_bp.route("/api/predicate/negate", methods=["POST"])
@enforce_daily_limit
def api_negate():
    data = request.get_json()
    try:
        result = pred.negate_quantifier_statement(
            data.get("quantifier"), data.get("variable", "x"), data.get("predicate", "")
        )
        return jsonify({"ok": True, "negation": result})
    except PredicateError as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@logic_bp.route("/api/predicate/nested", methods=["POST"])
@enforce_daily_limit
def api_nested():
    data = request.get_json()
    try:
        result = pred.nested_quantifier_eval(
            data.get("outer_q"), data.get("outer_var", "x"), data.get("outer_domain", ""),
            data.get("inner_q"), data.get("inner_var", "y"), data.get("inner_domain", ""),
            data.get("predicate", "")
        )
        return jsonify({"ok": True, "result": result})
    except PredicateError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Evaluation error: {e}"}), 400


@logic_bp.route("/api/predicate/translations")
def api_translations():
    return jsonify(pred.TRANSLATION_EXAMPLES)
