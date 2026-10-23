"""Predicate logic translator: page + API. The page's pattern table and worked examples are generated from the
same engine that answers the API, so the text on the page can never drift from what the tool does."""
from flask import Blueprint, render_template, request, jsonify
import database as db
from logic_engine.predicate_translator import translate, public, TranslateError, PATTERNS
from routes.auth import enforce_daily_limit, resolve_history_username

translator_bp = Blueprint("translator", __name__)

EXAMPLE_SENTENCES = [
    "All dogs are mammals",
    "Some cats are black",
    "No student is lazy",
    "Not all birds can fly",
    "Exactly one prime is even",
    "There exists a student who is not lazy",
    "Every integer is even or odd",
    "Every student has a mentor",
    "Some student likes every course",
    "Every dog barks",
]


@translator_bp.route("/predicate-logic-translator")
def translator_page():
    examples = [(s, public(translate(s))) for s in EXAMPLE_SENTENCES]
    return render_template("predicate_translator.html", patterns=PATTERNS, examples=examples, chips=EXAMPLE_SENTENCES[:6])


@translator_bp.route("/api/predicate/translate", methods=["POST"])
@enforce_daily_limit
def api_translate():
    data = request.get_json(silent=True) or {}
    sentence = str(data.get("sentence", ""))
    try:
        result = public(translate(sentence))
    except TranslateError as e:
        return jsonify({"ok": False, "error": str(e),
                        "supported": [{"pattern": p, "example": ex, "form": f} for p, ex, f in PATTERNS]}), 400
    db.log_history(resolve_history_username(data), "Predicate Logic", "English Translator",
                   sentence[:300], result["formula"][:300])
    return jsonify({"ok": True, "result": result})
