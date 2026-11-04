"""
AI Discrete Math Tutor — free for every logged-in user.

Flow for every question:
  1. Try to match it against a known deterministic pattern (tutor_router).
  2a. If matched: the numeric result is already verified by an existing,
      tested calculator module. The AI is used ONLY to explain it in
      plain language — it is given the verified result and told not to
      recompute anything.
  2b. If not matched: no calculator recognizes this question. The AI
      answers from reasoning alone, and the response is explicitly
      labeled unverified both in the API payload (`verified: false`) and
      in the text itself, per the product requirement to never present
      an AI guess as a checked answer.

Access control mirrors the rest of the app: @login_required is the only
gate (server-side, never trusted from the frontend), and @enforce_ai_limit
caps daily AI requests per user to bound API cost — not tied to any plan.
"""
from flask import Blueprint, render_template, request, jsonify
import database as db
from routes.auth import login_required, enforce_ai_limit, current_user
from logic_engine import tutor_router
from logic_engine import ai_tutor

tutor_bp = Blueprint("tutor", __name__)


@tutor_bp.route("/tutor")
@login_required
def tutor_page():
    return render_template("tutor.html")


@tutor_bp.route("/api/tutor/ask", methods=["POST"])
@login_required
@enforce_ai_limit
def api_tutor_ask():
    data = request.get_json(silent=True) or {}
    question = str(data.get("question") or "").strip()
    if not question:
        return jsonify({"ok": False, "error": "Please enter a question."}), 400
    if len(question) > 500:
        return jsonify({"ok": False, "error": "Please keep questions under 500 characters."}), 400

    routed = tutor_router.route_question(question)

    try:
        if routed is not None and "error" not in routed.result:
            explanation = ai_tutor.explain_verified_result(question, routed)
            payload = {
                "ok": True,
                "verified": True,
                "topic": routed.topic,
                "module_slug": routed.module_slug,
                "question_restated": routed.question_restated,
                "formula": routed.formula,
                "result": routed.result,
                "explanation": explanation,
            }
        elif routed is not None and "error" in routed.result:
            # Matched a pattern but the deterministic engine rejected the
            # input (e.g. r > n for C(n,r)) — surface that directly, no AI call needed.
            return jsonify({"ok": False, "error": routed.result["error"]}), 400
        else:
            explanation = ai_tutor.explain_unverified(question)
            payload = {
                "ok": True,
                "verified": False,
                "topic": None,
                "explanation": explanation,
            }
    except ai_tutor.TutorAIError as e:
        return jsonify({"ok": False, "error": str(e)}), 502

    user = current_user()
    db.log_history(user["username"], "AI Tutor", "Ask",
                    question, payload.get("topic") or "Unverified AI answer")
    return jsonify(payload)


@tutor_bp.route("/api/tutor/hint", methods=["POST"])
@login_required
@enforce_ai_limit
def api_tutor_hint():
    data = request.get_json(silent=True) or {}
    question = str(data.get("question") or "").strip()
    if not question:
        return jsonify({"ok": False, "error": "Please enter a question."}), 400
    if len(question) > 500:
        return jsonify({"ok": False, "error": "Please keep questions under 500 characters."}), 400
    try:
        hint = ai_tutor.give_hint(question)
    except ai_tutor.TutorAIError as e:
        return jsonify({"ok": False, "error": str(e)}), 502
    return jsonify({"ok": True, "hint": hint})


@tutor_bp.route("/api/tutor/practice", methods=["POST"])
@login_required
@enforce_ai_limit
def api_tutor_practice():
    data = request.get_json(silent=True) or {}
    question = str(data.get("question") or "").strip()
    if not question:
        return jsonify({"ok": False, "error": "Ask a question first, then request a similar one."}), 400
    if len(question) > 500:
        return jsonify({"ok": False, "error": "Please keep questions under 500 characters."}), 400

    routed = tutor_router.route_question(question)
    topic = routed.topic if routed else "Discrete Mathematics"
    try:
        practice = ai_tutor.generate_practice(topic, question)
    except ai_tutor.TutorAIError as e:
        return jsonify({"ok": False, "error": str(e)}), 502
    return jsonify({"ok": True, "practice": practice})
