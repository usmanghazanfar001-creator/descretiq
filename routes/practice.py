import random
from flask import Blueprint, render_template, request, jsonify
import database as db
from routes.auth import premium_required

practice_bp = Blueprint("practice", __name__)

TOPICS = ["Logic", "Sets", "Relations", "Functions", "Counting", "Number Theory", "Proofs"]


@practice_bp.route("/practice")
@premium_required
def practice_page():
    return render_template("practice.html", topics=TOPICS)


@practice_bp.route("/api/practice/random", methods=["POST"])
@premium_required
def api_practice_random():
    data = request.get_json()
    topic = data.get("topic", "All")
    difficulty = data.get("difficulty", "All")
    conn = db.get_connection()
    query = "SELECT * FROM practice_problems WHERE 1=1"
    params = []
    if topic and topic != "All":
        query += " AND topic=?"
        params.append(topic)
    if difficulty and difficulty != "All":
        query += " AND difficulty=?"
        params.append(difficulty)
    rows = conn.execute(query, params).fetchall()
    conn.close()
    if not rows:
        return jsonify({"ok": False, "error": "No problems found for that filter."}), 404
    chosen = dict(random.choice(rows))
    return jsonify({"ok": True, "problem": chosen})
