import random
from datetime import datetime
from flask import Blueprint, render_template, request, jsonify, session
import database as db
from routes.auth import premium_required, resolve_history_username

quiz_bp = Blueprint("quiz", __name__)

TOPICS = ["Logic", "Sets", "Relations", "Functions", "Counting", "Number Theory", "Proofs"]


@quiz_bp.route("/quiz")
@premium_required
def quiz_page():
    return render_template("quiz.html", topics=TOPICS)


@quiz_bp.route("/api/quiz/start", methods=["POST"])
@premium_required
def api_quiz_start():
    data = request.get_json()
    topic = data.get("topic", "All")
    count = int(data.get("count", 5))
    conn = db.get_connection()
    if topic and topic != "All":
        rows = conn.execute("SELECT * FROM quiz_questions WHERE topic=?", (topic,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM quiz_questions").fetchall()
    conn.close()
    rows = [dict(r) for r in rows]
    random.shuffle(rows)
    chosen = rows[:count]
    # Do not send correct_option to client
    quiz_payload = []
    answer_key = {}
    for q in chosen:
        answer_key[q["id"]] = q["correct_option"]
        quiz_payload.append({
            "id": q["id"], "topic": q["topic"], "difficulty": q["difficulty"],
            "question": q["question"],
            "options": {"A": q["option_a"], "B": q["option_b"], "C": q["option_c"], "D": q["option_d"]}
        })
    session["quiz_answer_key"] = answer_key
    return jsonify({"ok": True, "questions": quiz_payload})


@quiz_bp.route("/api/quiz/submit", methods=["POST"])
@premium_required
def api_quiz_submit():
    data = request.get_json()
    username = resolve_history_username(data) or "guest"
    answers = data.get("answers", {})  # {question_id: "A"}
    time_taken = int(data.get("time_taken_seconds", 0))
    topic = data.get("topic", "Mixed")

    answer_key = session.get("quiz_answer_key", {})
    conn = db.get_connection()
    score = 0
    details = []
    for qid_str, chosen in answers.items():
        qid = int(qid_str)
        correct = answer_key.get(qid) or answer_key.get(str(qid))
        row = conn.execute("SELECT * FROM quiz_questions WHERE id=?", (qid,)).fetchone()
        is_correct = (chosen == correct)
        if is_correct:
            score += 1
        details.append({
            "question": row["question"] if row else "",
            "chosen": chosen, "correct": correct, "is_correct": is_correct,
            "explanation": row["explanation"] if row else ""
        })
    total = len(answers)
    saved_at = datetime.utcnow().isoformat()
    conn.execute(
        "INSERT INTO scores (username, topic, score, total, time_taken_seconds, taken_at) VALUES (?,?,?,?,?,?)",
        (username, topic, score, total, time_taken, saved_at)
    )
    conn.commit()
    conn.close()
    return jsonify({"ok": True, "score": score, "total": total, "details": details})


@quiz_bp.route("/api/quiz/leaderboard")
@premium_required
def api_leaderboard():
    conn = db.get_connection()
    rows = conn.execute(
        "SELECT username, topic, score, total, time_taken_seconds, taken_at "
        "FROM scores"
    ).fetchall()
    conn.close()
    results = []
    for r in rows:
        row = dict(r)
        row["percentage"] = round(100.0 * row["score"] / row["total"], 1) if row["total"] else 0.0
        results.append(row)
    results.sort(key=lambda r: (-r["percentage"], r["time_taken_seconds"]))
    return jsonify(results[:20])
